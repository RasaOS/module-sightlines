---
id: {{ALN_ID}}
name: "{{NAME}}"
target: {{TARGET}}              # <culmination|rise|set>-<star>, e.g. culmination-alnitak
from:                          # atlas site-NNNNNN (soft) — the observing point
observer:                      # inline fallback so the record stands alone without atlas
  lat:                         #   observer latitude (deg, +N) — REQUIRED to compute
  lon:                         #   observer longitude (deg, +E)
  alt:                         #   observer elevation (m); optional
axis_az_deg:                   # CANONICAL measured axis bearing, true North (for rise/set targets)
axis_alt_deg:                  # CANONICAL measured axis elevation — the "built angle" (for culmination)
axis_precision: estimated      # instrument | survey | estimated | unknown
horizon_alt_deg: null          # apparent skyline altitude in the sighting direction; null if none
to: sky                        # sky (celestial target) | site-NNNNNN (terrestrial intervisibility)
epoch_built:                   # sourced archaeological build/use epoch (astronomical year; the PRIOR, not the fit)
sites: []                      # the N atlas sites this sightline relates (owned by none)
sources: []                    # src-NNNN / lib-NNNNNN join keys — coins no source id of its own
status: active                 # active | provisional | retired: "<reason>"
graduated_to:                  # [[topic-slug]] once contested (module.research)
provenance:
  source_type: survey
derived: {}                    # written by /sightlines solve — target_match/epoch_fit/residual/window; NEVER edit by hand
extended: {}
# --- added by rasa.domain.proverbs; inert without it:
# cadence: 5y
# last_computed: {{TODAY}}
# contested: false
---

# {{NAME}} · {{ALN_ID}}

## Notes
<!-- The surveyor's notes on the structure + the measured axis. The astronomical
     interpretation (which target, which epoch, how long) is DERIVED by
     /sightlines solve into the `derived:` block — never asserted here as truth. -->
