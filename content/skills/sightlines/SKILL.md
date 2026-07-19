---
name: sightlines
description: Archaeoastronomy — precession, star positions at any epoch, and when a built structure aligned to the sky (and for how long). Track Earth's 25,772-year Great-Year cycle, compute a star's position at a past epoch, and root-find the epoch a surveyed axis matched a sky target. Reads .claude/sightlines-rules.md + .claude/sightlines-canon.md. Triggered by "/sightlines", "precession", "great year", "zodiac age", "pole star", "star alignment", "when did X align", "archaeoastronomy", "aln-".
---

# /sightlines — the archaeoastronomy engine + alignment catalog

Compute the deep-time sky and catalog structure-to-sky alignments as
`sightlines/records/<id-block>/aln-NNNNNN.md`. **Read `.claude/sightlines-rules.md`
first** (the record, the id, the engine, the reliability guard). Sanctioned targets +
star data are the project-owned `.claude/sightlines-canon.md` seam.

The astronomy is **deterministic stdlib Python** in this folder — call it; never do
precession or coordinate math in prose. All record ops **stage** files; the human
commits.

## Behavior contract

- The engine is validated against known epochs (`test/ephemeris_test.py`): obliquity,
  the Thuban/Polaris pole history, the Giza Alnitak alignment, the Stonehenge
  solstice. v0.1 is reliable within **±90 centuries** (all human structures); deeper
  epochs are flagged `reliable: false` (the Vondrák long-term model is v0.2).
- A record's **canonical** data is the surveyor's axis (`axis_az_deg`/`axis_alt_deg`),
  the observer, and the sourced `epoch_built`. The astronomical interpretation
  (`target_match`, `epoch_fit`, `residual`, `window`) is **DERIVED** by `solve` and
  never edited by hand or treated as truth.
- The engine **never invents a star** (inline → seam → built-in → error) and never
  invents a target: `solve` refuses a `target:` not declared in the seam.
- `aln-NNNNNN` is immutable, fixed 6 digits, never recycled; the axis lives on the
  record (a sightline property), never on the atlas site (which stays a point).

## Process

Run the driver from `.claude/skills/sightlines/` (`<root>` = the sightlines root,
default `sightlines/`; `<canon>` = `.claude/sightlines-canon.md`):

- **`/sightlines cycle [year]`** — `python3 …/compute.py cycle [year]`. Where we are
  in the Great Year: cycle length, the current north pole star + its NCP distance, the
  vernal-equinox sign (convention named). (Capability 1.)
- **`/sightlines pos <star> <year>`** — a star's RA/Dec + pole distance at an epoch,
  with the reliability flag. (Capability 2.)
- **`/sightlines new "<name>" <target> <lat> <lon> <az> <alt> [epoch_built]`** —
  scaffold a record from `.claude/sightlines-template/aln.md` (mint id, fill the
  surveyor's axis). Then fill `observer`/`sources`/`from` and run `solve`.
- **`/sightlines solve <aln-NNNNNN | --all>`** — `python3 …/compute.py solve <root>
  <canon> <id|--all>`. Root-find the epoch where the axis met the target and the
  window it holds; write the `derived:` block. Refuses an undeclared target;
  deterministic (re-solve gives the same astronomy). (Capabilities 3 + 4.)
- **`/sightlines index`** — regenerate `sightlines/INDEX.md` (counts + targets +
  health: uncomputed, no-match, deep-time/unreliable, undeclared target).

## What NOT to do

- Don't do precession / azimuth / obliquity math in prose — call the engine.
- Don't edit the `derived:` block by hand; don't treat a computed epoch as the
  surveyed truth (the axis + `epoch_built` are canonical, the interpretation is derived).
- Don't invent a star or a target; don't put the axis on an atlas site; don't recycle
  an id; don't delete a record — retire it.
- Don't ship a deep-time (> ±90 cy) result as reliable — it is flagged for the v0.2
  Vondrák model.
- Don't build the re-computation cadence / contested / survey-axis here — those are
  the consuming domain's overlays.

## Done when

- New records are valid files under `sightlines/records/`, staged not committed;
  their `derived:` block is computed and any undeclared target reported.
- `/sightlines cycle`/`pos` answer the precession queries; a re-solve is a no-op on
  the astronomy (deterministic).
- The human reviews and commits.
