# `rasa.module.sightlines` — content

What this module ships and where it installs. Author-time documentation (not installed
into consumer projects).

## The one-liner

The **sightlines** module: a deterministic stdlib archaeoastronomy engine (precession,
star-at-epoch, alignment solve + window) plus the `aln-NNNNNN` alignment record it owns.

## What installs where

| Source | Installs to | Policy | What it is |
|---|---|---|---|
| `content/sightlines-rules.md` | `.claude/sightlines-rules.md` | file-replace | The spine — the four capabilities, the record node, the engine + reliability guard, star resolution, the seams, the one target hard-stop. Distinct filename (no collision with research/theory/atlas/proverbs rules). |
| `content/sightlines-template/` | `.claude/sightlines-template/` | directory-mirror | The single-file `aln.md` skeleton `/sightlines new` instantiates. |
| `content/skills/` | `.claude/skills/` | directory-mirror | The `/sightlines` driver + the stdlib engine (`epoch`/`obliquity`/`precession`/`propermotion`/`frames`/`refraction`/`stars`/`engine`/`provider`/`lib`/`compute`.py) + the house skills. |
| `seed/sightlines-canon.md.template` | `.claude/sightlines-canon.md` | skip-if-exists | **The seam** — sanctioned targets, deployment star overrides, tolerance. `solve` refuses an undeclared target. |
| `seed/sightlines/INDEX.md.template` | `sightlines/INDEX.md` | skip-if-exists | The dashboard (counts + targets + health). Also creates the `sightlines/` root. |
| `seed/rasa.lock.json.template` | `.claude/rasa.lock.json` | init-only-with-sha | Connection-Contract lockfile, SHA-stamped at init. |
| `seed/rasa-deployment.md.template` | `.claude/rasa-deployment.md` | skip-if-exists | The deployment identity layer (SA-025). |

## The engine (the reason it exists)

`content/skills/sightlines/` ships runnable Python (standard library only):

- `epoch.py` / `obliquity.py` / `precession.py` — Julian centuries, IAU-2006/P03
  obliquity + equatorial precession.
- `propermotion.py` — pole-safe 3-D proper motion (correct near Polaris/Thuban).
- `frames.py` / `refraction.py` — rising/setting azimuth, culmination altitude, Bennett
  refraction.
- `stars.py` — the built-in ~30-star reference table (J2000 + proper motion; machinery).
- `engine.py` — the four capabilities (Great Year, star-at-epoch, alignment solve +
  window) + the ±90-century reliability guard.
- `provider.py` — the optional accelerator seam (never a dependency).
- `lib.py` / `compute.py` — the `aln-NNNNNN` record I/O + the `/sightlines` CLI.

Validated by `test/ephemeris_test.py` (the known-epoch release gate).

## The shape

Toolkit module, `requires.parent_kind: [domain, tenant]`, `requires.elements[]` empty.
Soft cross-refs to `rasa.module.atlas` (the site), `rasa.module.theory` (evidence), and
`rasa.module.research` — none hardened.

## See also

- [`BUILD_PLAN.md`](BUILD_PLAN.md) — the full spec + design record.
- `content/sightlines-rules.md` — the installed spine.
- `../module-atlas/`, `../module-theory/`, `../domain-proverbs/` — the composed corpus.
