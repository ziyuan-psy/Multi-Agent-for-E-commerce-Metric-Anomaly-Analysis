"""Developer-only C06 data acceptance; reads train gold, not an agent evaluator.

Run after unpack, check_integrity.py and load_snapshot.py:
    .venv/Scripts/python.exe scripts/verify_c06.py
Reports go to reports/c06/. Never expose this script or reports to the solving agent.
"""
from __future__ import annotations

import datetime as dt
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import platform
import subprocess

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]


def normalize(value):
    if isinstance(value, (dt.date, dt.datetime)):
        return value.isoformat()
    return value


def compare(actual, expected, path="result"):
    """Compare every gold cell; gold SQL results round floats to six decimals."""
    errors = []
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(actual) != set(expected):
            return [f"{path}: column keys differ"]
        for key in expected:
            errors.extend(compare(actual[key], expected[key], f"{path}.{key}"))
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            return [f"{path}: row counts differ"]
        for index, (got, want) in enumerate(zip(actual, expected)):
            errors.extend(compare(got, want, f"{path}[{index}]"))
    elif isinstance(expected, bool):
        if type(actual) is not bool or actual != expected:
            errors.append(f"{path}: {actual!r} != {expected!r}")
    elif isinstance(expected, (int, float)):
        if (isinstance(actual, bool) or not isinstance(actual, (int, float))
                or not math.isclose(actual, expected, abs_tol=1e-6, rel_tol=1e-10)):
            errors.append(f"{path}: {actual!r} != {expected!r}")
    elif actual != expected:
        errors.append(f"{path}: {actual!r} != {expected!r}")
    return errors


def table(rows):
    if not rows:
        return "(no rows)"
    columns = list(rows[0])
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    return "\n".join([
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
        *("| " + " | ".join(cell(row[c]) for c in columns) + " |" for row in rows),
    ])


def main():
    gold_path = ROOT / "gold/train/cases/C06.yaml"
    public_path = ROOT / "gold/train/cases_public.jsonl"
    gold = yaml.safe_load(gold_path.read_text(encoding="utf-8"))
    public = next(row for line in public_path.read_text(encoding="utf-8").splitlines()
                  if (row := json.loads(line))["case_id"] == "C06")
    if any(gold[key] != public[key] for key in ("case_id", "snapshot_id", "split", "question")):
        raise ValueError("C06 public input and gold metadata differ")

    database = ROOT / "snap06.duckdb"
    report = {
        "purpose": "Data acceptance using train gold SQL; no LLM/agent was evaluated.",
        "case_id": "C06", "snapshot_id": "snapshot_06", "split": "train",
        "commit": subprocess.check_output([
            "git", "-c", f"safe.directory={ROOT.as_posix()}", "-C", str(ROOT),
            "rev-parse", "HEAD"], text=True).strip(),
        "python": platform.python_version(),
        "packages": {name: version(name) for name in ("duckdb", "pandas", "pyyaml")},
        "gold_sha256": hashlib.sha256(gold_path.read_bytes()).hexdigest(),
        "comparison": {"absolute_tolerance": 1e-6, "relative_tolerance": 1e-10,
                       "note": "Compare all stored SQL result cells, allowing six-decimal gold rounding."},
        "table_counts": {}, "queries": [],
    }
    with duckdb.connect(str(database), read_only=True) as con:
        names = [row[0] for row in con.execute("SHOW TABLES").fetchall()]
        from load_snapshot import SCHEMA
        if set(names) != set(SCHEMA):
            raise ValueError(f"Expected seven snapshot tables; got {names}")
        for name in names:
            report["table_counts"][name] = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        for query in gold["sql"]:
            cursor = con.execute(query["query"])
            columns = [desc[0] for desc in cursor.description]
            rows = [dict(zip(columns, map(normalize, row))) for row in cursor.fetchall()]
            actual = rows[0] if isinstance(query["result"], dict) and len(rows) == 1 else rows
            errors = compare(actual, query["result"])
            report["queries"].append({
                "name": query["name"], "passed": not errors, "errors": errors,
                "sql": query["query"], "expected": query["result"], "actual": actual,
            })
    report["passed"] = bool(report["queries"]) and all(q["passed"] for q in report["queries"])
    output = ROOT / "reports/c06"
    output.mkdir(parents=True, exist_ok=True)
    (output / "sql_acceptance.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# C06 SQL data acceptance", "", f"Result: {'PASS' if report['passed'] else 'FAIL'}.", "",
             report["purpose"], "", f"Source commit: `{report['commit']}`.", "",
             "Database opened read-only. All result cells are compared against train gold,",
             "with absolute tolerance 1e-6 and relative tolerance 1e-10 for rounded numeric values.", "",
             "## Snapshot table counts", "", table([{"table": k, "rows": v} for k, v in report["table_counts"].items()])]
    for query in report["queries"]:
        actual = query["actual"]
        lines += ["", f"## {query['name']}: {'PASS' if query['passed'] else 'FAIL'}", "",
                  table([actual] if isinstance(actual, dict) else actual)]
        lines.extend(f"\n- {error}" for error in query["errors"])
        print(f"{query['name']}: {'PASS' if query['passed'] else 'FAIL'}")
    (output / "sql_acceptance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Reports: {output}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
