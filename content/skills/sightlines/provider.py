#!/usr/bin/env python3
"""
rasa.module.sightlines — the optional accelerator seam.

The engine is stdlib-only and complete on its own. This module is the ONE place a
richer backend may be used IF a deployment happens to have it installed — never a
dependency, never on the release path. Its purpose is dev-time cross-validation and
(future) Moon/planet precision, resolved by a function-local `try/except ImportError`
so a bare install is unaffected.

At v0.1 it only reports what, if anything, is available; the engine never calls into
it for the shipped capabilities.
"""


def available():
    """Return the name of an installed astronomy backend, or None (stdlib engine)."""
    for mod in ("erfa", "astropy", "skyfield"):
        try:
            __import__(mod)
            return mod
        except ImportError:
            continue
    return None


def note():
    a = available()
    return (f"accelerator available: {a} (used only for optional cross-validation; "
            f"the shipped engine is stdlib-only)") if a else \
        "stdlib engine only (no optional accelerator installed — this is the norm)"
