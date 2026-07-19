# Sightlines Rules

The portable archaeoastronomy discipline that `rasa.module.sightlines` installs at
`.claude/sightlines-rules.md`. It covers the one thing the module exists to do —
**compute the deep-time sky and catalog structure-to-sky alignments** — plus the
record node, the astronomy engine and its honest limits, star resolution, and the
seams to atlas/theory/research. **Read this when computing a precession position,
authoring or solving an alignment, or citing one as evidence.**

This file is **Element-owned** — it refreshes on upgrade. It does **not** decide the
per-project things: the sanctioned targets, any deployment star data, the alignment
root. Those live in the project-owned **`.claude/sightlines-canon.md`** seam.
`/sightlines solve` **hard-stops** on a record whose `target:` is not declared there.

---

## The one idea, first: the axis is measured; the sky is computed; the interpretation is derived

A surveyor measures a structure's **axis** (an azimuth and/or altitude) and dates its
**build**. The engine computes where the sky was. The *interpretation* — which target,
which epoch, how long the match held — is **DERIVED** and regenerable, **never** stored
as source-of-truth. This split is load-bearing: the design's own first draft carried a
~2× error in the alignment window (a global-average rate where an epoch-local
derivative was needed), which is exactly why the window is a computed field and never a
hand-typed number.

## The four capabilities

1. **Where we are in the Great Year** — Earth's axis precesses a full circle in
   **~25,772 years** (the equinox regresses ~50.29″/yr). `cycle` reports the current
   north pole star, its distance from the celestial pole, and the vernal equinox's
   sign — **with the convention named** (equal-30° sidereal vs IAU constellation
   boundaries disagree by centuries; never print "the" Aquarius date).
2. **A star at any epoch** — proper motion **then** IAU-2006/P03 precession (the order
   is load-bearing). Proper motion is the dominant deep-time error and is applied as a
   3-D space-motion step so it stays correct near the pole (Polaris, Thuban).
3. **When a built axis matched a target** — root-find the epoch where the modeled sky
   geometry equals the surveyed built angle. Culmination targets compare the star's
   meridian altitude to `axis_alt_deg`; rise/set targets compare its horizon azimuth to
   `axis_az_deg`.
4. **How long the match held** — the **epoch-local derivative** of the geometry at the
   fit epoch, `window = 2·tolerance / |dV/dt|`. Never a global-average rate.

## The astronomy engine — and its honest limits

Deterministic, standard-library Python (`skills/sightlines/{epoch, obliquity,
precession, propermotion, frames, refraction, stars, engine}.py`). No numpy, no
ephemeris data file, no network. This is *adequate*, not a compromise: the two things a
real ephemeris library adds — nutation and aberration (~0.3′ each) — sit **below** the
~1–3′ atmospheric-refraction floor; the **accuracy budget is ≤ ~3′ of azimuth over
±3,000 years**, an order of magnitude inside a 0.5° alignment doorway.

**The reliability guard.** v0.1 uses the P03 precession series, validated
arcminute-accurate to at least **±90 centuries** (−6800 BCE … 11800 CE — every human
structure). Beyond that, P03 diverges and the **Vondrák 2011 long-term model is
required** — and is **deferred to v0.2**. `star_at_epoch` returns `reliable: false`
for such epochs rather than a confidently-wrong deep-time position; `cycle` and `pos`
surface the flag. Shipping wrong deep-time astronomy would defeat the module's whole
reason to exist, so it is flagged, not faked.

**The release gate is correctness against known epochs** (`test/ephemeris_test.py`) —
the analogue of atlas's round-trip fixture, but atlas proves a *fixed point* (which
would round-trip a wrong declination forever), while this anchors every quantity to a
published sky value: obliquity 23.4393° @J2000; Thuban 0.106° from the pole @−2790 BCE;
**Alnitak culminating 44.96° over Giza @−2500 BCE** vs the 45° King's-Chamber shaft
(the golden case); Stonehenge solstice sunrise 49.6°; the Giza fit −2491 with a 205-yr
window.

## Star resolution — never invent a star

A star resolves **inline (on the record) → the seam's `stars:` overrides → the built-in
table → error**. The built-in ~30-star table (`stars.py`) carries J2000 position +
proper motion and is **astronomical machinery, not subject content**: a star's position
is a constant, the fixed reference frame the compute needs — the same category as π.
"Ships zero subject content" governs the user's corpus (the monuments, the records, any
interpretive claim), not the compute's fixed inputs. An unresolved star is an error, a
guess never.

## The alignment record

One file per sightline: `sightlines/records/<id-block>/aln-NNNNNN.md`. **`aln-NNNNNN`**
— fixed 6 digits (honors the prefix the atlas design reserved, matches the
`site-NNNNNN`/`lib-NNNNNN` width), immutable, `highest+1`, never recycled, sharded
classification-free on the id. `target` is a field, never a folder.

```yaml
id: aln-000042              # [M] immutable
name: "King's Chamber south shaft"
target: culmination-alnitak # [M] the ONE classifier + the seam join
from: site-000007           # [M] observing point — an atlas site (SOFT)
observer: {lat: 29.9792, lon: 31.1342, alt: 74}   # [M] inline FALLBACK — stands alone without atlas
axis_az_deg: 180.0          # [M] CANONICAL measured axis bearing (true N) — the built angle for rise/set
axis_alt_deg: 45.0          # [M] CANONICAL measured axis altitude — the built angle for culmination
axis_precision: survey      # [M] instrument | survey | estimated | unknown
horizon_alt_deg: null       # [M] apparent skyline altitude in the sighting direction
epoch_built: -2560          # [M] sourced build epoch — the PRIOR, not the fit
sites: [site-000007]        # [M] the N atlas sites this relates (owned by none)
sources: [src-0114]         # [M] src-/lib- join keys — coins no source id
derived: { … }              # [M] DERIVED by /sightlines solve — regenerable, NEVER source-of-truth
# cadence: 5y  last_computed: … # [D] added by rasa.domain.proverbs; inert without it
```

**The AXIS lives on the record, never on the atlas site** — an azimuth is a property of
a *sightline*, and one monument affords N axes = N records; the site stays a point.
**`epoch_built` (sourced prior) vs `epoch_fit` (derived) is a correctness split**: the
archaeology gives the build epoch, the engine gives the best fit, and **their agreement
is what makes the match evidence rather than coincidence.**

## The seams (soft, present-if-mounted)

`requires.elements[]` stays **empty**; all coupling degrades gracefully.

- **atlas** — *where*. `from:`/`sites:` reference `site-NNNNNN`; drop atlas and the
  inline `observer:` still computes. The site owns nothing of the alignment; the
  relation lives on the record, discovered from it, never the reverse.
- **theory** — *why*. A `module.theory` prediction cites a record as evidence
  (`predictions.md`: `P3 · supports · @sightlines/records/…/aln-000042.md`) — the
  pointer only, never restating the number (theory's iron rule).
- **research** — *dispute*. A contested alignment `graduated_to:` a research topic.
- **library / src** — a record cites `src-NNNN`/`lib-NNNNNN`; it coins no source id.

## What a consuming domain adds — NOT here

`rasa.domain.proverbs` requires this module (its **first** hard `requires.elements[]`)
and overlays `[D]` discipline, inert without it:

- **A re-computation cadence** — an alignment's computed bearing is a *claim* whose
  inputs move (a revised site dating, a better target id, an engine version bump), so
  unlike a stone circle it **is** swept; a no-change recompute still advances
  `last_computed` and writes a log line.
- **The dated survey axis** — "1965 Thom survey" is a closed timeline fact; the
  alignment is a re-computable node. The module computes; the domain dates the
  observations of it.
- **Contested / held-open** — the module computes a bearing; it never adjudicates
  *intentionality* or which-star. Disagreements are held open.
- **Precision ≠ intentional-confidence** — a ±0.1° geometric match is not proof the
  builders intended it (a tight match among many candidate targets may be coincidence).

## Conventions (mandatory)

- **The axis is canonical; the interpretation is derived.** Never hand-write `derived:`;
  never treat a fit epoch as the surveyed truth.
- **Name every convention.** The zodiac Age is convention-dependent; a window depends on
  the tolerance; refraction assumes a standard atmosphere. State them.
- **Never invent a star or a target.** Unresolved → error; undeclared target → solve
  refuses.
- **Deep time is flagged, not faked.** Beyond ±90 centuries, `reliable: false` until the
  v0.2 Vondrák model.
- **`aln-NNNNNN` is identity** — immutable, fixed width, never recycled. Retire, don't
  delete. The axis is never stored on the atlas site.
- **Stage, never auto-commit; the human commits.**

## Soft cross-references to sibling modules

- **`rasa.module.atlas`** — the observing site; the axis references it, never lives on it.
- **`rasa.module.theory`** — an alignment is evidence for a prediction.
- **`rasa.module.research`** — a contested alignment graduates to a topic.
- **A future v0.2** adds the Vondrák long-term precession (deep epochs) and
  lunar-standstill azimuths (megalithic lunar alignments).
