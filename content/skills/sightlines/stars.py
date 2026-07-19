#!/usr/bin/env python3
"""
rasa.module.sightlines — the built-in bright-star reference table.

MACHINERY, NOT SUBJECT CONTENT. A star's J2000.0 position + proper motion is an
astronomical constant — the fixed reference frame the compute needs — identical for
every deployment and authored by nobody's research (same category as π or a
leap-second table). "Ships zero subject content" governs the user's corpus (the
monuments, the aln-NNNNNN records, any interpretive claim), not the compute's inputs.

Values: J2000.0 (ICRS/Hipparcos), RA & Dec in degrees, proper motion pmra = μα*
(μα·cosδ) and pmdec = μδ in mas/yr. A deployment may override or add stars via the
seam; a record may carry an inline star. Resolution order (engine.resolve_star):
inline → seam → this table → error (never invent a star).

PM_REQUIRED lists stars whose proper motion is large enough that skipping it over
millennia would exceed the accuracy budget — the engine never drops PM for these.
"""

# key: (ra_deg, dec_deg, pmra_mas_star, pmdec_mas, common_name, bayer)
STARS = {
    "thuban":   (211.097291,  64.375851,  -56.34,   17.21, "Thuban", "alpha Draconis"),
    "polaris":  (37.954561,   89.264109,   44.48,  -11.85, "Polaris", "alpha Ursae Minoris"),
    "vega":     (279.234735,  38.783689,  200.94,  286.23, "Vega", "alpha Lyrae"),
    "sirius":   (101.287155, -16.716116, -546.01,-1223.07, "Sirius", "alpha Canis Majoris"),
    "canopus":  (95.987958,  -52.695661,   19.99,   23.67, "Canopus", "alpha Carinae"),
    "arcturus": (213.915300,  19.182410, -1093.45,-1999.40, "Arcturus", "alpha Bootis"),
    "capella":  (79.172328,   45.997991,   75.52, -427.11, "Capella", "alpha Aurigae"),
    "rigel":    (78.634467,  -8.201638,     1.31,   0.50, "Rigel", "beta Orionis"),
    "procyon":  (114.825498,  5.224993,   -714.59,-1036.80, "Procyon", "alpha Canis Minoris"),
    "betelgeuse":(88.792939,  7.407064,     27.54,  11.30, "Betelgeuse", "alpha Orionis"),
    "aldebaran":(68.980163,  16.509302,    62.78, -189.36, "Aldebaran", "alpha Tauri"),
    "antares":  (247.351915,-26.432003,    -12.11, -23.30, "Antares", "alpha Scorpii"),
    "spica":    (201.298247,-11.161319,    -42.50, -31.73, "Spica", "alpha Virginis"),
    "regulus":  (152.092962, 11.967209,   -248.73,   5.59, "Regulus", "alpha Leonis"),
    "altair":   (297.695827,  8.868321,    536.23,  385.29, "Altair", "alpha Aquilae"),
    "deneb":    (310.357980, 45.280339,      1.99,   1.95, "Deneb", "alpha Cygni"),
    "fomalhaut":(344.412693,-29.622237,    329.22, -164.22, "Fomalhaut", "alpha Piscis Austrini"),
    "pollux":   (116.328958, 28.026199,   -626.55,-45.80, "Pollux", "beta Geminorum"),
    "castor":   (113.649472, 31.888276,   -206.33,-148.18, "Castor", "alpha Geminorum"),
    "bellatrix":(81.282764,   6.349703,    -8.75,  -13.28, "Bellatrix", "gamma Orionis"),
    # Orion's Belt (the Orion-correlation targets)
    "alnitak":  (85.189694,  -1.942574,     3.99,   2.54, "Alnitak", "zeta Orionis"),
    "alnilam":  (84.053389,  -1.201919,     1.49,  -1.06, "Alnilam", "epsilon Orionis"),
    "mintaka":  (83.001667,  -0.299095,     1.67,   0.56, "Mintaka", "delta Orionis"),
    # circumpolar / pole-history stars
    "kochab":   (222.676357, 74.155505,    -32.29,  11.91, "Kochab", "beta Ursae Minoris"),
    "dubhe":    (165.931965, 61.751035,   -136.46, -35.25, "Dubhe", "alpha Ursae Majoris"),
    "alkaid":   (206.885157, 49.313267,   -121.23, -15.56, "Alkaid", "eta Ursae Majoris"),
    "deneb-algedi":(326.760184,-16.127287, 261.79,-296.61, "Deneb Algedi", "delta Capricorni"),
    "algol":    (47.042219,  40.955648,     2.39,  -1.44, "Algol", "beta Persei"),
    "mizar":    (200.981429, 54.925362,   -121.23, -22.01, "Mizar", "zeta Ursae Majoris"),
    "alcyone":  (56.871151,  24.105136,    19.35,  -43.11, "Alcyone", "eta Tauri (Pleiades)"),
    "elnath":   (81.572971,  28.607452,    23.28, -174.22, "Elnath", "beta Tauri"),
    "alphard":  (141.896847, -8.658602,   -14.49,  33.25, "Alphard", "alpha Hydrae"),
    "gienah":   (183.951543,-17.541929,   -159.58,  22.31, "Gienah", "gamma Corvi"),
}

# Aliases (common designation -> key).
ALIASES = {
    "alpha draconis": "thuban", "polaris australis": "polaris",
    "dog star": "sirius", "orions belt west": "mintaka",
}

# Proper motion is large enough here that dropping it over millennia breaks budget.
PM_REQUIRED = {"sirius", "arcturus", "vega", "aldebaran", "antares", "regulus",
               "capella", "polaris", "thuban", "procyon", "altair", "fomalhaut",
               "pollux", "castor", "spica", "canopus"}


def lookup(name):
    """Return (ra, dec, pmra, pmdec, common, bayer) for a star key/alias, or None."""
    k = str(name or "").strip().lower().replace("_", "-")
    k = ALIASES.get(k, k)
    return STARS.get(k)
