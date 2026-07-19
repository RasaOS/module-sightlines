#!/usr/bin/env python3
"""
rasa.module.sightlines — proper motion.

Propagates a star's J2000 position by its proper motion to an epoch, as a 3-D
space-motion step on the unit sphere (SOFA/ERFA `starpm` style, parallax and radial
velocity neglected — below the floor for direction over ±few-thousand years). The
3-D method is deliberate: the naïve Δα = μα*/cosδ blows up near the celestial pole
(Polaris, Thuban), and pole stars are exactly where proper motion matters most.

`pmra` is μα* = μα·cosδ (mas/yr, the catalogue convention); `pmdec` is μδ (mas/yr).
Standard library only.
"""

import math

_D2R = math.pi / 180.0
_MAS2R = _D2R / 3600.0 / 1000.0


def apply_pm(ra0_deg, dec0_deg, pmra_mas, pmdec_mas, year):
    """(RA, Dec) at J2000 propagated by proper motion to `year`. Degrees in/out."""
    dt = float(year) - 2000.0
    ra0, dec0 = ra0_deg * _D2R, dec0_deg * _D2R
    ca, sa = math.cos(ra0), math.sin(ra0)
    cd, sd = math.cos(dec0), math.sin(dec0)
    p = [cd * ca, cd * sa, sd]                          # unit position vector
    east = [-sa, ca, 0.0]                               # +RA direction
    north = [-sd * ca, -sd * sa, cd]                    # +Dec direction
    va = pmra_mas * _MAS2R                               # μα* already includes cosδ
    vd = pmdec_mas * _MAS2R
    q = [p[i] + (va * east[i] + vd * north[i]) * dt for i in range(3)]
    n = math.sqrt(sum(x * x for x in q))
    q = [x / n for x in q]
    dec = math.asin(max(-1.0, min(1.0, q[2]))) / _D2R
    ra = math.atan2(q[1], q[0]) / _D2R
    return ra % 360.0, dec
