#!/usr/bin/env python3
"""
rasa.module.sightlines — the engine (orchestration over the validated primitives).

Answers the four capabilities:
  (1) great_year_position(year)     — where we are in the ~25,772-yr precession cycle
  (2) star_at_epoch(name, year)     — a star's (RA, Dec) at an epoch (PM then precession)
  (3) solve_alignment_epoch(...)    — the epoch a built axis matched a sky target
  (4) alignment_window(...)         — how long that match holds (epoch-LOCAL derivative)

v0.1 uses the IAU 2006 / P03 precession, validated arcminute-accurate over the full
range of human structures (Thuban @ −2790 BCE, 48 centuries, lands exactly). Beyond
±P03_RELIABLE_CENTURIES the long-term (Vondrák 2011) model is required and is
DEFERRED to v0.2 — star_at_epoch flags such epochs `reliable=False` rather than
returning a confidently-wrong deep-time position. Standard library only.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obliquity as _ob        # noqa: E402
import precession as _pr       # noqa: E402
import propermotion as _pm     # noqa: E402
import frames as _fr           # noqa: E402
import stars as _st            # noqa: E402

P03_RELIABLE_CENTURIES = 90.0   # ±9000 yr from J2000: −6800 BCE … 11800 CE

GREAT_YEAR_LENGTH = _pr.GREAT_YEAR_LENGTH


def reliable(year):
    return abs(float(year) - 2000.0) / 100.0 <= P03_RELIABLE_CENTURIES


# ---- star resolution: inline -> seam -> built-in -> error (never invent) -----

def resolve_star(name, inline=None, seam_stars=None):
    """(ra, dec, pmra, pmdec, label) for a star, or raise. `inline`/`seam_stars` are
    {key: (ra,dec,pmra,pmdec[,label])} overrides checked before the built-in table."""
    key = str(name or "").strip().lower().replace("_", "-")
    for src in (inline or {}), (seam_stars or {}):
        if key in src:
            v = src[key]
            ra, dec, pmra, pmdec = v[0], v[1], v[2], v[3]
            return float(ra), float(dec), float(pmra), float(pmdec), (v[4] if len(v) > 4 else key)
    v = _st.lookup(key)
    if v is None:
        raise KeyError(f"unknown star: {name!r} (add it inline, to the seam, or to stars.py)")
    return v[0], v[1], v[2], v[3], v[4]


def star_at_epoch(name, year, inline=None, seam_stars=None):
    """(ra_deg, dec_deg, reliable) at `year` — proper motion THEN precession (P03)."""
    ra0, dec0, pmra, pmdec, _ = resolve_star(name, inline, seam_stars)
    ra1, dec1 = _pm.apply_pm(ra0, dec0, pmra, pmdec, year)
    ra, dec = _pr.precess_p03(ra1, dec1, year)
    return ra, dec, reliable(year)


def ncp_distance(name, year, **kw):
    _, dec, rel = star_at_epoch(name, year, **kw)
    return 90.0 - dec, rel


# ---- capability 1: the Great Year -------------------------------------------

_POLE_CANDIDATES = ["polaris", "thuban", "vega", "kochab", "deneb", "alderamin",
                    "errai", "dubhe"]


def nearest_pole_star(year, catalog=None):
    """The brightest built-in star nearest the north celestial pole at `year`."""
    best, best_d = None, 999.0
    names = catalog or list(_st.STARS.keys())
    for nm in names:
        try:
            _, dec, _ = star_at_epoch(nm, year)
        except KeyError:
            continue
        d = 90.0 - dec
        if d < best_d:
            best, best_d = nm, d
    return best, best_d


# Fagan–Bradley sidereal ayanamsa ≈ 24.736° at J2000 (a STATED convention; the
# equal-30° "age" is convention-dependent — the IAU constellation boundaries differ).
_AYANAMSA_J2000 = 24.736
_SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
          "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]


def great_year_position(year):
    """Where we are in the precession cycle, with every convention named."""
    prec = _pr.general_precession_deg(year)                 # accumulated since J2000
    pole, pole_d = nearest_pole_star(year)
    # vernal-point sidereal longitude (equal-30° / Fagan–Bradley) — regresses with precession
    ayan = _AYANAMSA_J2000 + prec                           # ayanamsa grows ~ precession
    vp_long = (360.0 - ayan) % 360.0
    sign = _SIGNS[int(vp_long // 30.0)]
    into = vp_long % 30.0
    yrs_per_sign = 30.0 * 3600.0 / _pr.GREAT_YEAR_RATE_ARCSEC_PER_YEAR
    yrs_to_prev_boundary = into / 30.0 * yrs_per_sign        # equinox regresses -> next sign is "into" back
    return {
        "cycle_years": _pr.GREAT_YEAR_LENGTH,
        "precession_since_j2000_deg": prec,
        "pole_star": pole,
        "pole_star_distance_deg": pole_d,
        "equinox_sign": sign,
        "equinox_into_sign_deg": into,
        "years_per_age": yrs_per_sign,
        "years_into_current_age": yrs_to_prev_boundary,
        "convention": "equal-30° sidereal, Fagan–Bradley ayanamsa (24.736° @J2000); "
                      "IAU constellation boundaries give different Age dates",
        "reliable": reliable(year),
    }


# ---- capability 3 & 4: alignment solve + window -----------------------------

def resolve_target(target):
    """'culmination-alnitak' -> ('culmination','alnitak'); 'rise-sirius' -> ('rise','sirius');
    'set-vega' -> ('set','vega'). Returns (kind, star)."""
    t = str(target or "").strip().lower()
    for kind in ("culmination", "culm", "rise", "rising", "set", "setting"):
        if t.startswith(kind + "-"):
            k = {"culm": "culmination", "rising": "rise", "setting": "set"}.get(kind, kind)
            return k, t[len(kind) + 1:]
    raise ValueError(f"target must be '<culmination|rise|set>-<star>', got {target!r}")


def modeled_angle(target, year, lat, horizon_alt_deg=0.0, **kw):
    """The sky geometry a built axis is compared against, at `year`:
    culmination -> the star's meridian altitude; rise/set -> its azimuth. Returns None
    if a rise/set target never reaches the horizon at that epoch."""
    kind, star = resolve_target(target)
    _, dec, rel = star_at_epoch(star, year, **kw)
    if kind == "culmination":
        return _fr.culmination_altitude(dec, lat), rel
    az = _fr.rise_azimuth(dec, lat, horizon_alt_deg)
    if az is None:
        return None, rel
    return (az if kind == "rise" else 360.0 - az), rel


def solve_alignment_epoch(target, lat, built_angle, horizon_alt_deg=0.0,
                          lo=-8000, hi=3000, step=25, **kw):
    """Root-find the epoch where modeled_angle == built_angle. Scans [lo,hi] for a
    sign change in (modeled − built), then bisects. Returns (epoch, residual_deg) or
    (None, None) if no crossing in range."""
    def resid(y):
        m, _ = modeled_angle(target, y, lat, horizon_alt_deg, **kw)
        return None if m is None else m - built_angle

    prev_y, prev_r = None, None
    y = lo
    while y <= hi:
        r = resid(y)
        if r is not None and prev_r is not None and (prev_r < 0) != (r < 0):
            a, b, fa = prev_y, y, prev_r          # bisect the bracket [a, b]
            for _ in range(60):
                mid = (a + b) / 2.0
                fm = resid(mid)
                if fm is None:
                    break
                if (fa < 0) != (fm < 0):
                    b = mid
                else:
                    a, fa = mid, fm
                if abs(b - a) < 1e-4:
                    break
            epoch = (a + b) / 2.0
            return round(epoch, 1), resid(epoch)
        if r is not None:
            prev_y, prev_r = y, r
        y += step
    return None, None


def alignment_window(target, lat, built_angle, epoch_fit, tolerance_deg=0.5,
                     horizon_alt_deg=0.0, **kw):
    """How long the match holds, from the EPOCH-LOCAL derivative dV/dt at epoch_fit
    (never a global-average rate — that was the ~2× error this design caught).
    Returns {window_yr, drift_deg_per_century, epoch_early, epoch_late}."""
    h = 1.0  # 1-year finite difference at the fit epoch
    m0, _ = modeled_angle(target, epoch_fit - h, lat, horizon_alt_deg, **kw)
    m1, _ = modeled_angle(target, epoch_fit + h, lat, horizon_alt_deg, **kw)
    if m0 is None or m1 is None:
        return None
    dvdt = (m1 - m0) / (2 * h)                    # deg per year at the fit
    if abs(dvdt) < 1e-12:
        return {"window_yr": None, "drift_deg_per_century": 0.0}
    window = 2.0 * tolerance_deg / abs(dvdt)
    return {
        "window_yr": round(window, 0),
        "drift_deg_per_century": round(dvdt * 100.0, 4),
        "epoch_early": round(epoch_fit - window / 2.0, 0),
        "epoch_late": round(epoch_fit + window / 2.0, 0),
    }
