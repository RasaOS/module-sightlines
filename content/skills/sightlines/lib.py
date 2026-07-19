#!/usr/bin/env python3
"""
rasa.module.sightlines — record I/O (the aln-NNNNNN chassis).

The alignment RECORD's id scheme + frontmatter engine, transposed from the atlas
catalog chassis: fixed-width `aln-NNNNNN`, id-block sharding, a deterministic
scalar/flow-list/one-level-nested-map frontmatter emitter+parser that round-trips.
The astronomy lives in engine.py; this is just how a record is stored, and how the
DERIVED (computed) block is (re)written without ever becoming source-of-truth.
Standard library only.
"""

import os
import re

ID_PREFIX = "aln-"
ID_WIDTH = 6
SHARD = 1000


def id_num(x):
    return int(str(x).split("-", 1)[1])


def make_id(n):
    return f"{ID_PREFIX}{int(n):0{ID_WIDTH}d}"


def id_block(n):
    lo = (int(n) // SHARD) * SHARD
    return f"{lo:0{ID_WIDTH}d}-{lo + SHARD - 1:0{ID_WIDTH}d}"


def record_relpath(n):
    return os.path.join("records", id_block(n), make_id(n) + ".md")


def highest_id(root):
    hi = -1
    d = os.path.join(root, "records")
    if not os.path.isdir(d):
        return hi
    for block in os.listdir(d):
        bd = os.path.join(d, block)
        if os.path.isdir(bd):
            for fn in os.listdir(bd):
                m = re.match(r"^(aln-\d+)\.md$", fn)
                if m:
                    hi = max(hi, id_num(m.group(1)))
    return hi


# ---- frontmatter engine ----------------------------------------------------

FM_ORDER = [
    "id", "name", "target", "from", "observer", "axis_az_deg", "axis_alt_deg",
    "axis_precision", "horizon_alt_deg", "to", "epoch_built", "sites", "sources",
    "status", "graduated_to", "provenance", "derived", "extended",
]
NESTED = ("observer", "provenance", "derived", "extended")
LISTS = ("sites", "sources")
# The compute overwrites only `derived` + `provenance.computed_*`; everything else is
# the surveyor's canonical measurement, preserved on recompute.
DERIVED_KEY = "derived"

_SAFE = re.compile(r"^[A-Za-z0-9_./:+@-]+$")


def _esc(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", "\\n").replace("\t", "\\t"))


def _unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(s[i + 1], s[i + 1]))
            i += 2
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def _emit_scalar(v):
    if v is None:
        return "null"
    s = str(v)
    if s == "" or s == "null" or not _SAFE.match(s):
        return '"' + _esc(s) + '"'
    return s


def _parse_scalar(s):
    s = s.strip()
    if s == "":
        return ""
    if s == "null":
        return None
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return _unesc(s[1:-1])
    return s


def _emit_list(items):
    return "[" + ", ".join(_emit_scalar(x) for x in (items or [])) + "]"


def _parse_list(s):
    s = s.strip().lstrip("[").rstrip("]").strip()
    if not s:
        return []
    out, cur, q = [], "", False
    for ch in s:
        if ch == '"':
            q = not q; cur += ch
        elif ch == "," and not q:
            out.append(cur); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return [_parse_scalar(x) for x in out]


def emit_frontmatter(d):
    lines = []
    def emit(k, v):
        if k in NESTED:
            lines.append(f"{k}:")
            for sk in (v or {}):
                lines.append(f"  {sk}: {_emit_scalar(v[sk])}")
        elif k in LISTS:
            lines.append(f"{k}: {_emit_list(v)}")
        else:
            lines.append(f"{k}: {_emit_scalar(v)}")
    for k in FM_ORDER:
        if k in d:
            emit(k, d[k])
    for k in d:
        if k not in FM_ORDER and k != "_body":
            emit(k, d[k])
    return "\n".join(lines)


def parse_frontmatter(text):
    d, cur = {}, None
    for raw in text.splitlines():
        if not raw.strip():
            continue
        if raw.startswith("  ") and cur is not None:
            k, _, v = raw.strip().partition(":")
            d[cur][k.strip()] = _parse_scalar(v)
            continue
        cur = None
        k, _, v = raw.partition(":")
        k, v = k.strip(), v.strip()
        if k in NESTED and v == "":
            d[k] = {}; cur = k
        elif k in LISTS:
            d[k] = _parse_list(v)
        else:
            d[k] = _parse_scalar(v)
    return d


def parse_record(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not m:
        raise ValueError(f"no frontmatter in {path}")
    fm = parse_frontmatter(m.group(1))
    fm["_body"] = m.group(2)
    return fm


def render_record(fm):
    d = {k: v for k, v in fm.items() if k != "_body"}
    body = fm.get("_body")
    if not body or not body.strip():
        name = fm.get("name") or ""
        body = (f"\n# {name} · {fm.get('id','')}".rstrip(" ·") +
                "\n\n## Notes\n<!-- The surveyor's notes. The astronomical interpretation "
                "(target/epoch/window) is DERIVED by /sightlines compute, never asserted here. -->\n")
    return f"---\n{emit_frontmatter(d)}\n---\n{body}"
