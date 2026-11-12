"""Store snapshots compactly as base + per-snapshot deltas, and restore them.

Every snapshot is the shared base plus a small injection, so >99% of its rows are identical to the base.
`data/packed/` (committed to git, ~25 MB) holds the gzipped base and, per snapshot, only the rows that differ:

    data/packed/base/<table>.csv.gz                    the clean base (gzip of data/base/<table>.csv)
    data/packed/deltas/<snapshot_id>/<table>.added.csv.gz    rows of the snapshot that are not in the base
    data/packed/deltas/<snapshot_id>/<table>.removed.csv.gz  primary keys of base rows not in the snapshot
    data/packed/deltas/<snapshot_id>/manifest.json           row counts per delta file (present even if the delta is empty)

Usage
    py scripts/delta.py unpack                     # restore data/base/ and all 55 data/snapshots/ (~1-2 min)
    py scripts/delta.py unpack snapshot_06 snapshot_12
    py scripts/delta.py pack                       # rebuild data/packed/ from data/base + data/snapshots (run after a build)

A restored snapshot is byte-identical (after decompression) to the one build_cases.py writes; `pack` checks this
for every snapshot unless --no-verify is given.
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from load_snapshot import SCHEMA, _file, lp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE, SNAPS, PACKED = DATA / "base", DATA / "snapshots", DATA / "packed"
KEY = {t: next(iter(cols)) for t, cols in SCHEMA.items()}  # first column is the primary key
COPY_OPTS = "HEADER, DELIMITER ','"


def _read(con, name, path):
    con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv('{Path(path).as_posix()}', header = true, "
                f"all_varchar = true)")


def _order(table):
    return f'ORDER BY CAST("{KEY[table]}" AS BIGINT)'


def _load_base(con, base_dir):
    for t in SCHEMA:
        _read(con, f"b_{t}", _file(base_dir, t))


def make_delta(con, snap_dir: Path, out_dir: Path) -> int:
    """Write the delta of one snapshot vs the base tables already loaded as b_<table>. Returns changed rows."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    n, counts = 0, {}
    for t in SCHEMA:
        _read(con, "s", _file(snap_dir, t))
        k = KEY[t]
        con.execute(f"CREATE OR REPLACE TABLE added AS SELECT * FROM s EXCEPT ALL SELECT * FROM b_{t}")
        con.execute(f'CREATE OR REPLACE TABLE removed AS SELECT "{k}" FROM '
                    f"(SELECT * FROM b_{t} EXCEPT ALL SELECT * FROM s)")
        for part in ("added", "removed"):
            cnt = con.execute(f"SELECT COUNT(*) FROM {part}").fetchone()[0]
            counts[f"{t}.{part}"] = cnt
            if cnt:
                n += cnt
                path = (out_dir / f"{t}.{part}.csv.gz").as_posix()
                con.execute(f"COPY (SELECT * FROM {part} {_order(t)}) TO '{path}' ({COPY_OPTS}, COMPRESSION gzip)")
    write_manifest(out_dir, counts)
    return n


def write_manifest(delta_dir: Path, counts: dict) -> None:
    """Row counts per delta file. Also keeps empty deltas (snapshot == base) as a non-empty folder git can track."""
    (delta_dir / "manifest.json").write_text(json.dumps({"snapshot_id": delta_dir.name, "rows": counts}, indent=1) + "\n",
                                             encoding="utf-8")


def apply_delta(con, delta_dir: Path, out_dir: Path, gz: bool = True) -> None:
    """Write one full snapshot from the base tables (b_<table>) and a delta directory."""
    lp(out_dir).mkdir(parents=True, exist_ok=True)
    for t in SCHEMA:
        k = KEY[t]
        add, rem = delta_dir / f"{t}.added.csv.gz", delta_dir / f"{t}.removed.csv.gz"
        q = f"SELECT * FROM b_{t}"
        if rem.exists():
            _read(con, "removed", rem)
            q += f' WHERE "{k}" NOT IN (SELECT "{k}" FROM removed)'
        if add.exists():
            _read(con, "added", add)
            q = f"{q} UNION ALL SELECT * FROM added"
        for old in (out_dir / f"{t}.csv", out_dir / f"{t}.csv.gz"):
            if lp(old).exists():
                lp(old).unlink()
        path = (out_dir / (f"{t}.csv.gz" if gz else f"{t}.csv")).as_posix()
        con.execute(f"COPY (SELECT * FROM ({q}) {_order(t)}) TO '{path}' ({COPY_OPTS}"
                    f"{', COMPRESSION gzip' if gz else ''})")


def _text(path: Path) -> bytes:
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(lp(path), "rb") as f:
        return f.read()


def pack(verify: bool = True, only: list[str] | None = None) -> None:
    """Pack data/base + data/snapshots into data/packed. `only` repacks just those snapshots (base is always rewritten)."""
    t0 = time.time()
    (PACKED / "base").mkdir(parents=True, exist_ok=True)
    for t in SCHEMA:
        with open(lp(_file(BASE, t)), "rb") as src, gzip.open(PACKED / "base" / f"{t}.csv.gz", "wb", compresslevel=9) as dst:
            shutil.copyfileobj(src, dst)
    con = duckdb.connect()
    _load_base(con, BASE)
    snaps = sorted(p.name for p in SNAPS.iterdir() if p.is_dir())
    deltas = PACKED / "deltas"
    if only:
        snaps = [s for s in snaps if s in set(only)]
    else:
        for p in (deltas.iterdir() if deltas.exists() else []):
            if p.name not in snaps:
                shutil.rmtree(p)
    with tempfile.TemporaryDirectory() as tmp:
        for s in snaps:
            n = make_delta(con, SNAPS / s, deltas / s)
            msg = f"[{s}] {n:>6} changed rows"
            if verify:
                apply_delta(con, deltas / s, Path(tmp) / s, gz=False)
                bad = [t for t in SCHEMA if _text(_file(SNAPS / s, t)) != _text(Path(tmp) / s / f"{t}.csv")]
                shutil.rmtree(Path(tmp) / s)
                if bad:
                    raise SystemExit(f"{msg}: restored snapshot differs in {bad}")
                msg += ", restore verified byte-identical"
            print(msg)
    con.close()
    size = sum(p.stat().st_size for p in PACKED.rglob("*") if p.is_file())
    print(f"packed {len(snaps)} snapshots into {PACKED.relative_to(ROOT)} ({size / 1e6:.1f} MB) in {time.time() - t0:.0f}s")


def unpack(only: list[str] | None, plain: bool) -> None:
    t0 = time.time()
    BASE.mkdir(parents=True, exist_ok=True)
    for t in SCHEMA:
        with gzip.open(PACKED / "base" / f"{t}.csv.gz", "rb") as src, open(BASE / f"{t}.csv", "wb") as dst:
            shutil.copyfileobj(src, dst)
    con = duckdb.connect()
    _load_base(con, BASE)
    snaps = sorted(p.name for p in (PACKED / "deltas").iterdir() if (p / "manifest.json").exists())
    if only:
        missing = set(only) - set(snaps)
        if missing:
            raise SystemExit(f"unknown snapshots: {sorted(missing)}")
        snaps = [s for s in snaps if s in only]
    for s in snaps:
        apply_delta(con, PACKED / "deltas" / s, SNAPS / s, gz=not plain)
        print(f"[{s}] restored")
    con.close()
    print(f"restored data/base and {len(snaps)} snapshots in {time.time() - t0:.0f}s")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack", help="data/base + data/snapshots -> data/packed")
    p.add_argument("--no-verify", action="store_true")
    u = sub.add_parser("unpack", help="data/packed -> data/base + data/snapshots")
    u.add_argument("snapshots", nargs="*")
    u.add_argument("--plain", action="store_true", help="write snapshots as plain .csv")
    a = ap.parse_args()
    if a.cmd == "pack":
        pack(verify=not a.no_verify)
    else:
        unpack(a.snapshots, a.plain)


if __name__ == "__main__":
    main()
