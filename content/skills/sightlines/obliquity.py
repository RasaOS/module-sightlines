#!/usr/bin/env python3
"""
rasa.module.sightlines — obliquity of the ecliptic.

IAU 2006 / P03 mean obliquity ε_A(T), a degree-5 polynomial in Julian centuries
(Capitaine, Wallace & Chapront 2003; adopted IAU 2006). Valid to a few arcsec over
±several thousand years; the long-secular decrease is what tilts a solstice-Sun
declination — hence the drift of a solstice-sunrise azimuth over millennia.
Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epoch import julian_century  # noqa: E402

# ε_A in arcseconds (IAU 2006), ε_A(J2000) = 84381.406″ = 23.4392794°
_EPS0 = 84381.406
_C = (-46.836769, -0.0001831, 0.00200340, -0.000000576, -0.0000000434)


def obliquity_deg(year):
    """Mean obliquity of the ecliptic ε_A in degrees for a decimal `year`."""
    t = julian_century(year)
    arcsec = _EPS0
    p = 1.0
    for c in _C:
        p *= t
        arcsec += c * p
    return arcsec / 3600.0
