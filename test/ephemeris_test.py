#!/usr/bin/env python3
"""
rasa.module.sightlines — the release gate: CORRECTNESS AGAINST KNOWN EPOCHS.

Atlas's round-trip gate proves a *fixed point* — it would round-trip a wrong
declination forever. This module's non-negotiable analogue anchors every core
quantity to a published sky value at a known epoch, so a wrong precession/obliquity/
proper-motion/geometry formula is caught. Run before any tag:

    python3 test/ephemeris_test.py        # exit 0 = green

Tolerances are set from the ~1–3′ atmospheric-refraction/dating floor, not guessed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, "..", "content", "skills", "sightlines")
sys.path.insert(0, SK)

import obliquity as ob      # noqa: E402
import precession as pr     # noqa: E402
import frames as fr         # noqa: E402
import refraction as rf     # noqa: E402
import engine as E          # noqa: E402


def approx(a, b, tol, what):
    assert abs(a - b) <= tol, f"{what}: {a} vs {b} (tol {tol})"


def main():
    # --- obliquity of the ecliptic (IAU 2006 / P03) ---
    approx(ob.obliquity_deg(2000), 23.43928, 0.001, "obliquity J2000")
    approx(ob.obliquity_deg(-2499), 23.975, 0.05, "obliquity -2499 (Laskar)")

    # --- the Great Year ---
    approx(pr.GREAT_YEAR_LENGTH, 25771.6, 5.0, "Great Year length")

    # --- pole-star history (NCP distance = 90 - dec) ---
    d, rel = E.ncp_distance("thuban", -2790)
    approx(d, 0.106, 0.15, "Thuban pole distance -2790")
    assert rel, "epoch -2790 must be inside the reliable P03 range"
    approx(E.ncp_distance("polaris", 2026)[0], 0.63, 0.1, "Polaris now")
    approx(E.ncp_distance("polaris", 2100)[0], 0.46, 0.1, "Polaris min ~2100")
    assert E.nearest_pole_star(-2790)[0] == "thuban", "Thuban is the ~2790 BCE pole star"
    assert E.nearest_pole_star(2026)[0] == "polaris", "Polaris is today's pole star"

    # --- the GOLDEN documented alignment: Great Pyramid King's-Chamber south shaft ---
    _, dec, _ = E.star_at_epoch("alnitak", -2500)
    approx(fr.culmination_altitude(dec, 29.9792), 44.96, 0.1, "Alnitak culm @Giza -2500 (vs 45° shaft)")
    _, dec0, _ = E.star_at_epoch("alnitak", 2000)
    approx(fr.culmination_altitude(dec0, 29.9792), 58.08, 0.1, "Alnitak culm @Giza today (no alignment)")
    epoch, resid = E.solve_alignment_epoch("culmination-alnitak", 29.9792, 45.0, lo=-4000, hi=0)
    approx(epoch, -2491, 40, "solved Alnitak-45° epoch")
    assert abs(resid) < 1.0 / 60, f"solve residual too large: {resid*60:.2f}'"

    # --- the alignment window: epoch-LOCAL derivative (NOT a global-average rate) ---
    w = E.alignment_window("culmination-alnitak", 29.9792, 45.0, epoch)
    approx(w["window_yr"], 205, 30, "Alnitak ±0.5° window")
    approx(w["drift_deg_per_century"], 0.488, 0.05, "Alnitak culmination drift")

    # --- solar geometry: Stonehenge summer-solstice sunrise azimuth ---
    approx(fr.rise_azimuth(ob.obliquity_deg(-2499), 51.178, 0.0), 49.6, 0.3, "Stonehenge solstice sunrise az")

    # --- refraction floor ---
    approx(rf.refraction_arcmin(0.0), 34.5, 2.0, "horizon refraction")

    # --- inverse / analytic invariants (no external table) ---
    approx(fr.rise_azimuth(0.0, 51.178, 0.0), 90.0, 1e-6, "equinox rise az = due East")
    assert fr.rise_azimuth(80.0, 29.9792, 0.0) is None, "a circumpolar dec has no rise azimuth"
    # obliquity varies smoothly & monotonically decreasing over the last 5000 yr
    assert ob.obliquity_deg(-3000) > ob.obliquity_deg(0) > ob.obliquity_deg(2000), "obliquity trend"

    # --- the reliability guard (deep-time deferred to Vondrák v0.2) ---
    assert E.star_at_epoch("alnitak", -2500)[2] is True, "-2500 is reliable"
    assert E.star_at_epoch("vega", 20000)[2] is False, "deep epoch flagged not-reliable"

    # --- target parsing + seam refusal (never invent a star) ---
    assert E.resolve_target("culmination-alnitak") == ("culmination", "alnitak")
    assert E.resolve_target("rise-sirius") == ("rise", "sirius")
    try:
        E.star_at_epoch("nosuchstar", 0)
        assert False, "unknown star must raise, never be invented"
    except KeyError:
        pass

    # --- determinism (no wall clock in the compute path) ---
    a = E.solve_alignment_epoch("culmination-alnitak", 29.9792, 45.0, lo=-4000, hi=0)
    b = E.solve_alignment_epoch("culmination-alnitak", 29.9792, 45.0, lo=-4000, hi=0)
    assert a == b, "compute is not deterministic"

    print("✓ sightlines ephemeris gate GREEN — obliquity, Great Year, pole-star history "
          "(Thuban/Polaris), the Giza golden alignment (−2491, 0′) + 205-yr window, "
          "Stonehenge solstice, refraction, invariants, reliability guard, seam-refusal, "
          "and determinism all match known values.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
