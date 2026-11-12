"""Write / load a snapshot (7 TheLook tables as CSV) with a fixed schema.

Usage (agent side):
    py scripts/load_snapshot.py data/snapshots/snapshot_06 --to-duckdb snapshot_06.duckdb
    # then open read-only:  duckdb.connect("snapshot_06.duckdb", read_only=True)

Python:
    from load_snapshot import connect
    con = connect("data/snapshots/snapshot_06")   # in-memory DuckDB with 7 tables
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import duckdb
import pandas as pd

TS = "TIMESTAMP"
SCHEMA: dict[str, dict[str, str]] = {
    "distribution_centers": {"id": "BIGINT", "name": "VARCHAR", "latitude": "DOUBLE", "longitude": "DOUBLE",
                             "distribution_center_geom": "VARCHAR"},
    "products": {"id": "BIGINT", "cost": "DOUBLE", "category": "VARCHAR", "name": "VARCHAR", "brand": "VARCHAR",
                 "retail_price": "DOUBLE", "department": "VARCHAR", "sku": "VARCHAR",
                 "distribution_center_id": "BIGINT"},
    "users": {"id": "BIGINT", "first_name": "VARCHAR", "last_name": "VARCHAR", "email": "VARCHAR", "age": "BIGINT",
              "gender": "VARCHAR", "state": "VARCHAR", "street_address": "VARCHAR", "postal_code": "VARCHAR",
              "city": "VARCHAR", "country": "VARCHAR", "latitude": "DOUBLE", "longitude": "DOUBLE",
              "traffic_source": "VARCHAR", "created_at": TS, "user_geom": "VARCHAR"},
    "orders": {"order_id": "BIGINT", "user_id": "BIGINT", "status": "VARCHAR", "gender": "VARCHAR",
               "created_at": TS, "returned_at": TS, "shipped_at": TS, "delivered_at": TS, "num_of_item": "BIGINT"},
    "order_items": {"id": "BIGINT", "order_id": "BIGINT", "user_id": "BIGINT", "product_id": "BIGINT",
                    "inventory_item_id": "BIGINT", "status": "VARCHAR", "created_at": TS, "shipped_at": TS,
                    "delivered_at": TS, "returned_at": TS, "sale_price": "DOUBLE"},
    "inventory_items": {"id": "BIGINT", "product_id": "BIGINT", "created_at": TS, "sold_at": TS, "cost": "DOUBLE",
                        "product_category": "VARCHAR", "product_name": "VARCHAR", "product_brand": "VARCHAR",
                        "product_retail_price": "DOUBLE", "product_department": "VARCHAR",
                        "product_sku": "VARCHAR", "product_distribution_center_id": "BIGINT"},
    "events": {"id": "BIGINT", "user_id": "BIGINT", "sequence_number": "BIGINT", "session_id": "VARCHAR",
               "created_at": TS, "ip_address": "VARCHAR", "city": "VARCHAR", "state": "VARCHAR",
               "postal_code": "VARCHAR", "browser": "VARCHAR", "traffic_source": "VARCHAR", "uri": "VARCHAR",
               "event_type": "VARCHAR"},
}


def lp(p) -> Path:
    """Windows long-path safe Path for Python file APIs (DuckDB itself handles long paths)."""
    p = Path(p).resolve()
    if os.name == "nt" and len(str(p)) >= 240 and not str(p).startswith("\\\\?\\"):
        return Path("\\\\?\\" + str(p))
    return p


def _file(snapshot_dir: Path, table: str) -> Path:
    for ext in (".csv", ".csv.gz"):
        p = Path(snapshot_dir).resolve() / f"{table}{ext}"
        if lp(p).exists():
            return p
    raise FileNotFoundError(f"{table}.csv(.gz) not found in {snapshot_dir}")


def write_snapshot(tables: dict[str, pd.DataFrame], out_dir: Path, gzip: bool = True) -> None:
    """Write tables with DuckDB's CSV writer (fast, consistent timestamp format)."""
    out_dir = Path(out_dir).resolve()
    lp(out_dir).mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for name, df in tables.items():
        cols = SCHEMA[name]
        df = df[list(cols)]
        con.register("df_view", df)
        select = ", ".join(f'CAST("{c}" AS {t}) AS "{c}"' for c, t in cols.items())
        ext = ".csv.gz" if gzip else ".csv"
        for old in (out_dir / f"{name}.csv", out_dir / f"{name}.csv.gz"):
            if lp(old).exists():
                lp(old).unlink()
        path = (out_dir / f"{name}{ext}").as_posix()
        opts = "HEADER, DELIMITER ',', TIMESTAMPFORMAT '%Y-%m-%d %H:%M:%S'" + (", COMPRESSION gzip" if gzip else "")
        con.execute(f"COPY (SELECT {select} FROM df_view) TO '{path}' ({opts})")
        con.unregister("df_view")
    con.close()


def connect(snapshot_dir, database: str = ":memory:") -> duckdb.DuckDBPyConnection:
    snapshot_dir = Path(snapshot_dir)
    con = duckdb.connect(database)
    for name, cols in SCHEMA.items():
        path = _file(snapshot_dir, name).as_posix()
        spec = ", ".join(f"'{c}': '{t}'" for c, t in cols.items())
        con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv('{path}', header = true, "
                    f"columns = {{{spec}}}, timestampformat = '%Y-%m-%d %H:%M:%S')")
    return con


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("snapshot_dir")
    ap.add_argument("--to-duckdb", help="write a persistent .duckdb file")
    a = ap.parse_args()
    con = connect(a.snapshot_dir, a.to_duckdb or ":memory:")
    for t in SCHEMA:
        print(f"{t:22s} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>9,}")
    con.close()


if __name__ == "__main__":
    main()
