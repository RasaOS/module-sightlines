#!/usr/bin/env python3
"""
rasa.module.sightlines — precession of the equator (P03).

Precesses an equatorial position from the J2000.0 mean frame to the mean equator &
equinox of a given epoch, using the IAU 2006 (P03) accumulated equatorial precession
angles ζ_A, z_A, θ_A (Capitaine et al. 2003) and Meeus (Astronomical Algorithms,
ch. 21) pole-robust rotation. Accurate to arcseconds near J2000 and validated
arcminute-accurate over the ±90-century range human structures occupy
(`engine.P03_RELIABLE_CENTURIES`, the single source of the reliability threshold).
At deeper epochs P03 diverges; the Vondrák 2011 long-term model is **deferred to
v0.2** — `engine.star_at_epoch` flags out-of-range epochs `reliable=False` rather
than auto-switching to an unvalidated model.

Also exposes the general precession in longitude p_A, the equinox regression that
defines the ~25,772-year Great Year. Standard library only.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epoch import julian_century  # noqa: E402

_D2R = math.pi / 180.0
_AS2R = _D2R / 3600.0

# P03 accumulated angles (arcsec), referred to J2000, argument t = Julian centuries.
_ZETA = (2.650545, 2306.083227, 0.2988499, 0.01801828, -0.000005971, -0.0000003173)
_Z = (-2.650545, 2306.077181, 1.0927348, 0.01826837, -0.000028596, -0.0000002904)
_THETA = (0.0, 2004.191903, -0.4294934, -0.04182264, -0.000007089, -0.0000001274)
# General precession in longitude p_A (arcsec) — the equinox motion along the ecliptic.
_PA = (0.0, 5028.796195, 1.1054348, 0.00007964, -0.000023857, -0.0000000383)


def _poly(coeffs, t):
    s, p = 0.0, 1.0
    for c in coeffs:
        s += c * p
        p *= t
    return s


def precess_p03(ra0_deg, dec0_deg, year):
    """(RA, Dec) at J2000 -> (RA, Dec) at the mean equinox of `year`, degrees. P03."""
    t = julian_century(year)
    zeta = _poly(_ZETA, t) * _AS2R
    z = _poly(_Z, t) * _AS2R
    theta = _poly(_THETA, t) * _AS2R
    ra0 = ra0_deg * _D2R
    dec0 = dec0_deg * _D2R
    # Meeus 21.4 (rigorous rotation)
    a = math.cos(dec0) * math.sin(ra0 + zeta)
    b = math.cos(theta) * math.cos(dec0) * math.cos(ra0 + zeta) - math.sin(theta) * math.sin(dec0)
    c = math.sin(theta) * math.cos(dec0) * math.cos(ra0 + zeta) + math.cos(theta) * math.sin(dec0)
    ra = (math.atan2(a, b) + z) / _D2R
    dec = math.atan2(c, math.hypot(a, b)) / _D2R
    return ra % 360.0, dec


def general_precession_deg(year):
    """Accumulated general precession in longitude since J2000 (degrees), P03."""
    return _poly(_PA, julian_century(year)) / 3600.0


# Great-Year length from the J2000 instantaneous rate p_A' = 5028.796195″/century.
GREAT_YEAR_RATE_ARCSEC_PER_YEAR = 5028.796195 / 100.0
GREAT_YEAR_LENGTH = 360.0 * 3600.0 / GREAT_YEAR_RATE_ARCSEC_PER_YEAR   # ≈ 25771.6 yr
