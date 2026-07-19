#!/usr/bin/env python3
"""
rasa.module.sightlines — atmospheric refraction.

Bennett (1982) refraction: the apparent lift of a body near the horizon. At the true
horizon this is ~34′ — larger than the nutation+aberration terms a full ephemeris
library would add, which is why hand-rolled stdlib astronomy is *adequate* here: the
refraction floor dominates. Refraction is applied to horizon-grazing sightlines
(rising/setting azimuths), not to a high meridian culmination. Standard library only.
"""

import math


def refraction_arcmin(apparent_alt_deg):
    """Bennett refraction (arcmin) for an APPARENT altitude in degrees. ~34.5′ at 0°."""
    h = apparent_alt_deg
    return 1.0 / math.tan(math.radians(h + 7.31 / (h + 4.4)))


def refraction_deg(apparent_alt_deg):
    return refraction_arcmin(apparent_alt_deg) / 60.0


HORIZON_REFRACTION_DEG = refraction_deg(0.0)   # ≈ 0.575° (34.5′)
