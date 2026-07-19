#!/usr/bin/env python3
"""
rasa.module.sightlines — coordinate geometry (the observer's sky).

Turns an equatorial declination into what a surveyor measures on the ground: the
azimuth at which a body of that declination rises/sets over a given horizon, and its
altitude at upper culmination (meridian transit). These are the two geometries a
built axis is compared against. Standard library only.
"""

import math

_D2R = math.pi / 180.0


def rise_azimuth(dec_deg, lat_deg, horizon_alt_deg=0.0):
    """Azimuth (deg, from true North, 0–180 = the rising/eastern half) at which a body
    of declination `dec_deg` crosses altitude `horizon_alt_deg` at latitude `lat_deg`.
    Returns None if the body never reaches that altitude (circumpolar or never-rises).
    Setting azimuth is 360 − this value."""
    dec, lat, h = dec_deg * _D2R, lat_deg * _D2R, horizon_alt_deg * _D2R
    denom = math.cos(h) * math.cos(lat)
    if abs(denom) < 1e-12:
        return None
    cos_a = (math.sin(dec) - math.sin(h) * math.sin(lat)) / denom
    if cos_a < -1.0 or cos_a > 1.0:
        return None
    return math.degrees(math.acos(cos_a))


def culmination_altitude(dec_deg, lat_deg):
    """Altitude (deg) of a body of declination `dec_deg` at upper culmination
    (meridian transit) as seen from latitude `lat_deg`. 90 − |φ − δ|; a value > 90
    means it transits north of the zenith (returned folded to ≤ 90)."""
    alt = 90.0 - abs(lat_deg - dec_deg)
    return alt if alt <= 90.0 else 180.0 - alt


def hour_angle_of_altitude(dec_deg, lat_deg, alt_deg):
    """Hour angle (deg) at which a body reaches altitude `alt_deg`, or None. Used for
    span/window scans that need the time a body sits above a threshold."""
    dec, lat, a = dec_deg * _D2R, lat_deg * _D2R, alt_deg * _D2R
    denom = math.cos(lat) * math.cos(dec)
    if abs(denom) < 1e-12:
        return None
    cos_h = (math.sin(a) - math.sin(lat) * math.sin(dec)) / denom
    if cos_h < -1.0 or cos_h > 1.0:
        return None
    return math.degrees(math.acos(cos_h))
