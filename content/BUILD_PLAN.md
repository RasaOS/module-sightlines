# `rasa.module.sightlines` — Specification & Design Record

**Status:** v0.1.0 = the stdlib astronomy engine + the `/sightlines` driver +
`aln-NNNNNN` records + the known-epoch release gate. Author-time design record behind
the installed spine (`content/sightlines-rules.md`).

---

## Why this module exists

Requested by the workspace author (2026-07-19): track Earth's ~25,772-yr axial
precession (the Great Year / zodiac ages), compute a star's position at any epoch, and
answer "when did structure X align with the sky above it, which target, how far back,
and how long did it last?" (the Great Pyramid / Giza case). It is the **compute outlier**
of the proverbs program — the only module that computes rather than catalogs.

## The four forks, resolved

**① Model A — the module owns the record + the compute.** A record's core fields
(`target`, fit-epoch, residual, window) are *engine outputs*, version-stamped and
reproducible only alongside the code — record and compute cannot straddle an ownership
boundary. This **discharges** the `aln-NNNN` registry the atlas design reserved on the
DOMAIN side (atlas decision 8): `rasa.domain.proverbs` will require this module (its
first hard `requires.elements[]`) and overlays only `[D]` discipline; `atlas-rules.md`
+ atlas `BUILD_PLAN.md` are repointed from "added by the domain" to "owned by
`rasa.module.sightlines`; the domain overlays `[D]`."

**② stdlib-only on the critical path.** The dominant deep-time error is proper motion (a
trivial linear term, applied as a pole-safe 3-D step). The two things a real ephemeris
library adds — nutation + aberration (~0.3′ each) — sit **below** the ~1–3′
atmospheric-refraction floor. Accuracy budget: **≤ ~3′ of azimuth over ±3,000 yr**, an
order of magnitude inside a 0.5° doorway. `provider.py` is an optional
`try/except ImportError` accelerator for dev cross-validation only; no `network:fetch`.

**③ Validated against known epochs, not asserted.** `test/ephemeris_test.py` anchors
every quantity to a published sky value — the analogue of atlas's round-trip gate, but
atlas proves a *fixed point* (which would round-trip a wrong declination forever), while
this proves *correctness*: obliquity 23.4393° @J2000; Thuban 0.106° from the pole
@−2790; Alnitak 44.96° over Giza @−2500 vs the 45° shaft (golden); Stonehenge solstice
49.6°; the Giza fit −2491 + 205-yr window.

**④ The interpretation is derived, never source-of-truth.** The surveyor's axis +
`epoch_built` are canonical; `target`/`epoch_fit`/`window` are the regenerable `derived:`
block. This is the direct lesson from a **caught ~2× error**: the first-pass window used
a global-average declination rate (~450 yr) where the epoch-local derivative gives 205
yr — proof that a window must be a computed field, never a stored number.

## The astronomy engine

Deterministic stdlib (`epoch`/`obliquity`/`precession`/`propermotion`/`frames`/
`refraction`/`stars`/`engine`). Proper motion **then** IAU-2006/P03 precession (order
load-bearing). The record chassis (`aln-NNNNNN` id + a scalar/list/nested frontmatter
engine) is transposed from atlas's `lib.py`.

## Scope — P03 now, Vondrák deep-time deferred to v0.2

v0.1 uses the P03 precession series, validated arcminute-accurate to **±90 centuries**
(−6800 BCE … 11800 CE — every human structure, and the Great-Year length + current
cycle position). The **Vondrák 2011 long-term model** is required beyond that (P03
diverges to an impossible ~114° at deep epochs) and was attempted in the initial build —
but the coefficient transcription (from the ERFA `ltpecl`/`ltpequ` tables) could not be
**validated** against a reference ephemeris in the stdlib-only sandbox (it failed to
reduce to the identity at J2000 by ~1.8°), so it was **pulled rather than shipped
confidently-wrong**. `star_at_epoch` flags out-of-range epochs `reliable: false`.
Deferred to v0.2 (with reference validation): the Vondrák long-term walk and
lunar-standstill azimuths (Meeus ch.47, for megalithic lunar alignments).

## The alignment record

File-per-sightline `aln-NNNNNN` (6-digit fixed, sharded, immutable). The AXIS
(`axis_az_deg`/`axis_alt_deg`) lives on the record — an azimuth is a sightline property,
and one monument affords N axes = N records; the atlas site stays a point. `from:`/
`sites:` softly reference `site-NNNNNN` with an inline `observer:` fallback. A
`module.theory` prediction cites a record as evidence by `@path`, pointer-only.

## Skills

- **v0.1.0** — `/sightlines` (`cycle`, `pos`, `new`, `solve`, `index`) + house skills.
- **v0.2.0 (deferred)** — the Vondrák long-term engine + deep-time queries, lunar
  standstills, a map-overlay `sightlines.geojson` export + a round-trip fixture,
  heliacal-rising queries.

## Version plan

- **v0.1.0 (this)** — engine + driver + records + the ephemeris gate. `check-manifest`
  GREEN; `ephemeris_test.py` GREEN; `bin/init` smoke-tested. Local commit + tag.
- **v0.2.0** — validated Vondrák deep-time + lunar + the map export.
- **v1.0.0** — record shape + id + engine contract locked after two real verticals.

## How `rasa.domain.proverbs` composes it

Proverbs adds `rasa.module.sightlines >= 0.1.0` as its first `requires.elements[]`
(a minor additive bump) and overlays `[D]`: a **re-computation cadence** (an alignment's
computed bearing is a claim whose inputs move, so it IS swept; a no-change recompute
still advances `last_computed`), the **dated survey axis** (a 1965 survey is a closed
timeline fact; the alignment is a re-computable node), **contested/held-open** (the
module computes a bearing, never adjudicates intentionality), and **precision ≠
intentional-confidence**.

## First consumer

- **`rasa.domain.proverbs`** — the reference consumer; requires this module and layers
  the four `[D]` disciplines. The Giza sightlines are a deployment, never the Element.
