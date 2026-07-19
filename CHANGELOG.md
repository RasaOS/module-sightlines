# CHANGELOG — `rasa.module.sightlines`

Reverse-chronological. Each entry is a version bump.

---

## 0.1.0 — 2026-07-19

Initial ship — the **archaeoastronomy engine + alignment catalog** (greenfield,
author-requested; the *compute* module of the proverbs program). A deterministic
standard-library astronomy engine + the `aln-NNNNNN` record it owns.

### The four capabilities

- **Great Year** — Earth's ~25,772-yr axial precession: current pole star, equinox sign
  (conventions named).
- **Star at epoch** — proper motion (3-D, pole-safe) then IAU-2006/P03 precession.
- **Alignment solve** — root-find the epoch a surveyed axis matched a sky target.
- **Alignment window** — the epoch-LOCAL derivative (never a global-average rate).

### Design decisions locked (four-design / two-judge review)

- **Model A** — the module OWNS the `aln-NNNNNN` record + the compute (a record's
  fit-epoch/window are engine outputs). This **discharges** the `aln-NNNN` registry the
  atlas design reserved on the domain side; `rasa.domain.proverbs` will require this
  module and overlays only `[D]` discipline (atlas docs repointed).
- **stdlib math only** on the critical path (nutation/aberration ~0.3′ sit below the
  ~1–3′ refraction floor); an optional `provider.py` `try/except` accelerator, never on
  the release path; no `network:fetch`.
- **Validated against KNOWN EPOCHS** by `test/ephemeris_test.py` (the correctness
  analogue of atlas's round-trip fixture): obliquity 23.4393° @J2000; Thuban 0.106° from
  the pole @−2790; Alnitak 44.96° over Giza @−2500 vs the 45° shaft (golden); Stonehenge
  solstice 49.6°; the Giza fit −2491 + 205-yr window.
- **`aln-NNNNNN`** — fixed 6 digits (honors atlas's reserved prefix), sharded, immutable,
  never recycled. The **axis lives on the record**, not the atlas site. `epoch_built`
  (sourced prior) vs `epoch_fit` (derived) — their agreement is the evidence.
- **The astronomical interpretation is DERIVED**, never source-of-truth — the direct
  lesson from the ~2× window error the design caught (global-average vs epoch-local rate).
- **The built-in ~30-star table** is astronomical machinery (J2000 + proper motion), not
  subject content; resolution inline → seam → built-in → error, never invent a star.

### Scope — v0.1 is P03; deep-time Vondrák deferred to v0.2

- The engine is validated arcminute-accurate to **±90 centuries** (every human
  structure). The **Vondrák 2011 long-term model** (deep epochs, the full Great-Year
  walk to extreme past/future) is **deferred to v0.2**: an initial build attempted it,
  but the coefficient transcription could not be validated against a reference ephemeris
  in the stdlib-only sandbox, so it was pulled rather than shipped confidently-wrong.
  `star_at_epoch` flags out-of-range epochs `reliable: false`. Lunar-standstill azimuths
  are also v0.2.

### Ships

- **Spine** — `content/sightlines-rules.md` → `.claude/sightlines-rules.md` (file-replace).
- **Template** — `content/sightlines-template/aln.md` → `.claude/sightlines-template/`.
- **Skills + engine** — `content/skills/` → `.claude/skills/` (directory-mirror): the
  `/sightlines` driver + `sightlines/{epoch,obliquity,precession,propermotion,frames,
  refraction,stars,engine,provider,lib,compute}.py` (stdlib only) + house skills.
- **Seam** — `seed/sightlines-canon.md.template` → `.claude/sightlines-canon.md`
  (skip-if-exists): the sanctioned targets + star overrides + tolerance.
- **Index** — `seed/sightlines/INDEX.md.template` → `sightlines/INDEX.md` (skip-if-exists).
- **Author docs** — `content/README.md` + `content/BUILD_PLAN.md` (opt-in).
- Canon-required files: Apache-2.0 LICENSE, `bin/init`, `bin/check-manifest`, lockfile
  template, `.gitignore`.

### Notes

- Forked from the atlas catalog chassis (id scheme + frontmatter engine) with a bespoke
  astronomy engine; `bin/check-manifest` GREEN; `bin/init` smoke-tested;
  `test/ephemeris_test.py` GREEN. Built locally; not yet pushed. Target repo:
  `RasaOS/module-sightlines`.
