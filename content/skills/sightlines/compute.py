#!/usr/bin/env python3
"""
rasa.module.sightlines — the /sightlines CLI driver.

Ties the astronomy engine to the aln-NNNNNN records. Deterministic, stdlib-only.

    compute.py cycle [year]                          # (1) where are we in the Great Year
    compute.py pos <star> <year>                     # (2) a star's position/pole-distance at an epoch
    compute.py new <root> <name> <target> <lat> <lon> <az> <alt> [epoch_built]
    compute.py solve <root> <canon> <aln-id | --all> # (3)+(4) fit epoch + window -> DERIVED block
    compute.py index <root> <canon>                  # regenerate the dashboard

The astronomical interpretation (target/epoch/window) is DERIVED and rewritten each
run; the surveyor's canonical axis/observer/epoch_built is never touched.
"""

import glob
import os
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib     # noqa: E402
import engine  # noqa: E402


def _now_ts():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_targets(canon):
    """Sanctioned `target:` keys from the seam (a `targets:` block). Empty set = allow any."""
    out = set()
    if not canon or not os.path.isfile(canon):
        return out
    inblk = False
    for raw in open(canon, encoding="utf-8"):
        line = raw.rstrip("\n")
        if re.match(r"^\s*targets:\s*$", line):
            inblk = True
            continue
        if inblk:
            if line.lstrip().startswith("#"):
                continue
            m = re.match(r"^\s+-\s+([A-Za-z0-9][A-Za-z0-9_-]*)", line)
            if m:
                out.add(m.group(1))
            elif line.strip() and not line.startswith(" "):
                inblk = False
    return out


def _observer_lat(fm):
    obs = fm.get("observer") or {}
    return float(obs["lat"]) if obs.get("lat") not in (None, "") else None


def _built_angle(fm, kind):
    return float(fm["axis_alt_deg"]) if kind == "culmination" else float(fm["axis_az_deg"])


def cmd_cycle(argv):
    year = float(argv[0]) if argv else 2026.0
    g = engine.great_year_position(year)
    print(f"Great Year (precession cycle): {g['cycle_years']:.1f} years")
    print(f"  epoch {year:.0f}: precession since J2000 = {g['precession_since_j2000_deg']:.3f}°")
    print(f"  north pole star: {g['pole_star']} ({g['pole_star_distance_deg']:.2f}° from the NCP)")
    print(f"  vernal equinox in {g['equinox_sign']} ({g['equinox_into_sign_deg']:.1f}° in), "
          f"~{g['years_per_age']:.0f} yr/age")
    print(f"  convention: {g['convention']}")
    if not g["reliable"]:
        print("  ⚠ epoch beyond the P03 reliable range (±90 cy) — deep-time (Vondrák) is v0.2")
    return 0


def cmd_pos(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    star, year = argv[0], float(argv[1])
    ra, dec, rel = engine.star_at_epoch(star, year)
    print(f"{star} @ {year:.0f}: RA={ra:.3f}°  Dec={dec:.3f}°  ({90 - dec:.2f}° from the NCP)"
          f"{'' if rel else '   ⚠ deep-time, not reliable (Vondrák v0.2)'}")
    return 0


def cmd_new(argv):
    if len(argv) < 7:
        print(__doc__); return 2
    root, name, target, lat, lon, az, alt = argv[:7]
    epoch_built = argv[7] if len(argv) > 7 else ""
    sid = lib.make_id(lib.highest_id(root) + 1)
    fm = {
        "id": sid, "name": name, "target": target, "from": "",
        "observer": {"lat": lat, "lon": lon, "alt": ""},
        "axis_az_deg": az, "axis_alt_deg": alt, "axis_precision": "estimated",
        "horizon_alt_deg": None, "to": "sky", "epoch_built": epoch_built or None,
        "sites": [], "sources": [], "status": "active", "graduated_to": "",
        "provenance": {"source_type": "survey"}, "derived": {}, "extended": {},
    }
    dst = os.path.join(root, lib.record_relpath(lib.id_num(sid)))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(lib.render_record(fm))
    print(f"✓ scaffolded {sid} → {dst} (staged; run `solve` to compute the alignment)")
    return 0


def _solve_one(fm, targets):
    tgt = fm.get("target") or ""
    if targets and tgt not in targets:
        return None, f"target '{tgt}' not declared in the seam"
    try:
        kind, star = engine.resolve_target(tgt)
    except ValueError as e:
        return None, str(e)
    lat = _observer_lat(fm)
    if lat is None:
        return None, "no observer latitude (fill observer.lat, or resolve `from:` via atlas)"
    horizon = float(fm["horizon_alt_deg"]) if fm.get("horizon_alt_deg") not in (None, "") else 0.0
    tol = 0.5
    try:
        built = _built_angle(fm, kind)
    except (KeyError, ValueError, TypeError):
        return None, "missing axis_alt_deg/axis_az_deg"
    epoch, resid = engine.solve_alignment_epoch(tgt, lat, built, horizon)
    if epoch is None:
        return {"hit": "false", "target_match": star,
                "note": "no epoch in range where the axis matched this target"}, None
    _, dec, rel = engine.star_at_epoch(star, epoch)
    win = engine.alignment_window(tgt, lat, built, epoch, tol, horizon) or {}
    return {
        "hit": "true", "target_match": star, "epoch_fit": round(epoch, 0),
        "dec_at_fit_deg": round(dec, 3), "residual_arcmin": round((resid or 0) * 60, 2),
        "window_yr": win.get("window_yr"), "drift_deg_per_century": win.get("drift_deg_per_century"),
        "epoch_early": win.get("epoch_early"), "epoch_late": win.get("epoch_late"),
        "tolerance_deg": tol, "reliable": "true" if rel else "false",
    }, None


def cmd_solve(argv):
    if len(argv) < 3:
        print(__doc__); return 2
    root, canon, which = argv[0], argv[1], argv[2]
    targets = load_targets(canon)
    if which == "--all":
        paths = sorted(glob.glob(os.path.join(root, "records", "*", "aln-*.md")))
    else:
        paths = [os.path.join(root, lib.record_relpath(lib.id_num(which)))]
    done, skipped = 0, []
    for p in paths:
        try:
            fm = lib.parse_record(p)
        except (ValueError, OSError) as e:
            skipped.append((os.path.basename(p), str(e))); continue
        derived, err = _solve_one(fm, targets)
        if err:
            skipped.append((fm.get("id", os.path.basename(p)), err)); continue
        fm["derived"] = derived
        prov = dict(fm.get("provenance") or {})
        prov.update({"engine_version": "0.1.0", "precession_model": "P03",
                     "computed_at": _now_ts()})
        fm["provenance"] = prov
        open(p, "w", encoding="utf-8").write(lib.render_record(fm))
        done += 1
        if which != "--all":
            e = derived
            if e.get("hit") == "true":
                print(f"✓ {fm['id']}: {e['target_match']} at ~{int(e['epoch_fit'])} "
                      f"(residual {e['residual_arcmin']}′), window {e['window_yr']} yr "
                      f"[{int(e['epoch_early'])}…{int(e['epoch_late'])}]"
                      f"{'' if e['reliable']=='true' else '  ⚠ deep-time, not reliable'}")
            else:
                print(f"· {fm['id']}: no match — {e.get('note','')}")
    print(f"✓ solved {done} record(s); {len(skipped)} skipped")
    for who, why in skipped:
        print(f"    ⚠ {who}: {why}")
    return 0


def cmd_index(argv):
    if len(argv) < 1:
        print(__doc__); return 2
    root = argv[0]
    paths = sorted(glob.glob(os.path.join(root, "records", "*", "aln-*.md")))
    recs = []
    for p in paths:
        try:
            recs.append(lib.parse_record(p))
        except (ValueError, OSError):
            pass
    by_target = {}
    hits = uncomputed = unreliable = 0
    for fm in recs:
        by_target[fm.get("target", "?")] = by_target.get(fm.get("target", "?"), 0) + 1
        d = fm.get("derived") or {}
        if not d:
            uncomputed += 1
        elif d.get("hit") == "true":
            hits += 1
            if d.get("reliable") == "false":
                unreliable += 1
    print(f"records: {len(recs)}  ·  computed hits: {hits}  ·  uncomputed: {uncomputed}"
          f"  ·  deep-time(unreliable): {unreliable}")
    for t, n in sorted(by_target.items()):
        print(f"    {t}: {n}")
    return 0


def main(argv):
    if not argv:
        print(__doc__); return 2
    cmd, rest = argv[0], argv[1:]
    return {"cycle": cmd_cycle, "pos": cmd_pos, "new": cmd_new,
            "solve": cmd_solve, "index": cmd_index}.get(cmd, lambda a: (print(__doc__) or 2))(rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
