#!/usr/bin/env python3
"""
rasa.module.sightlines — time.

The one time primitive the engine needs: Julian centuries (TT) since J2000.0,
the argument every precession/obliquity polynomial is written in.

`year` is an astronomical decimal year (proleptic; year 0 = 1 BCE, −2560 = 2561 BCE).
For archaeoastronomy the sub-year offset (the exact JD of an epoch) is far below the
~arcminute floor set by refraction and dating uncertainty, so the linear
century measure T = (year − 2000)/100 is adequate and deterministic (no wall clock).
Standard library only.
"""

J2000_YEAR = 2000.0


def julian_century(year):
    """Julian centuries (TT) from J2000.0 for a decimal astronomical `year`."""
    return (float(year) - J2000_YEAR) / 100.0


def years_from_j2000(year):
    return float(year) - J2000_YEAR
