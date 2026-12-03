"""Run cases from one split serially once, then reuse the offline evaluators."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.evaluate_case import evaluate_case  # noqa: E402
from scripts.check_report import evaluate_report  # noqa: E402

DEFAULT_CASES = ["C01", "C06", "C07", "C11", "C18", "C21", "C41", "C46"]
STAT_FIELDS = ("tool_calls", "model_calls", "input_tokens", "output_tokens", "total_tokens", "seconds")


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save_summary(output, cases, rows, started, split="train", method="single_agent"):
    totals = {key: round(sum(row.get(key) or 0 for row in rows), 2) for key in STAT_FIELDS}
    summary = {"method": method, "split": split, "cases": cases, "finished": len(rows), "completed": sum(row["runtime_status"] == "completed" for row in rows),
               "fully_passed": sum(row["passed"] for row in rows), "totals": totals,
               "batch_seconds": round(time.perf_counter() - started, 2),
               "usage_may_be_incomplete_cases": [row["case_id"] for row in rows if row["usage_may_be_incomplete"]],
               "rows": rows}
    write_json(output / "summary.json", summary)
    lines = [f"# {method.replace('_', ' ').title()} serial batch", "",
             f"Split: {split}.", "",
             f"Method: {method}.", "",
             f"Finished: {len(rows)}/{len(cases)}. Original completed: {summary['completed']}. Full acceptance: {summary['fully_passed']}.", "",
             "One process per case, in the requested order. No batch repair or retry. Each solver uses its own revision limit.", "",
             "| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |",
             "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for row in rows:
        score = f"{row['gold_fields_passed']}/{row['gold_fields_total']}" if row["gold_fields_passed"] is not None else "N/A"
        report = {True: "passed", False: "failed", None: "N/A"}[row["report_passed"]]
        stats = [f"{row[key]:,}" if row[key] is not None else "N/A" for key in STAT_FIELDS]
        lines.append("| " + " | ".join([f"[{row['case_id']}]({row['case_id']}/batch_case.json)",
                     row["runtime_status"] or "N/A (no result)", score, report, *stats, str(row["passed"])]) + " |")
    lines += ["", "Recorded totals: " + "; ".join(f"{key}={value:,}" for key, value in totals.items()) + ".",
              f"Batch wall time (including startup and scoring): {summary['batch_seconds']:,} seconds.", "",
              "Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. "
              "Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. "
              "Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. "
              "Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.", ""]
    if summary["usage_may_be_incomplete_cases"]:
        lines += ["Usage may be incomplete: " + ", ".join(summary["usage_may_be_incomplete_cases"]) + ".", ""]
    (output / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


def run_batch(cases, output, split="train", method="single_agent"):
    """Isolate each execution in a process; a failure never triggers a rerun."""
    if split not in ("train", "test"):
        raise ValueError("split must be train or test.")
    if method not in ("single_agent", "multi_agent", "sql_playbook"):
        raise ValueError("method must be single_agent, multi_agent or sql_playbook.")
    public = [json.loads(line) for line in (ROOT / f"gold/{split}/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
    if cases is None:
        cases = DEFAULT_CASES if split == "train" else [row["case_id"] for row in public]
    if not cases or len(set(cases)) != len(cases) or set(cases) - {c["case_id"] for c in public}:
        raise ValueError(f"Supply distinct {split} case IDs from cases_public.jsonl.")
    output = output.resolve()
    if not output.is_relative_to(ROOT.resolve()):
        raise ValueError("Keep batch output inside the repository for the existing scorer.")
    output.mkdir(parents=True, exist_ok=False)  # Never overwrite or resume a batch.
    files = ["single_agent.py", "agent_tools.py", "reporting.py", "request_logging.py", "scripts/run_batch.py",
             "scripts/evaluate_case.py", "scripts/compare_c06_effort.py", "scripts/check_report.py",
             "config/metric_dictionary.yaml", "config/business_calendar.yaml"]
    if method == "sql_playbook":
        files += ["sql_playbook.py", "scripts/build_cases.py"]
    if method == "multi_agent":
        files += ["multi_agent.py", "multi_investigator.py", "multi_agent_tools.py", "multi_reporting.py", "verifier.py"]
    write_json(output / "manifest.json", {"created_at_utc": datetime.now(timezone.utc).isoformat(), "method": method, "split": split, "cases": cases,
               "python": sys.executable, "source_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files}})
    started, rows = time.perf_counter(), []
    save_summary(output, cases, rows, started, split=split, method=method)
    for case in cases:
        folder = output / case
        folder.mkdir()
        row = {"case_id": case, "split": split, "method": method, "run": str(folder.relative_to(ROOT)), "process_returncode": None,
               "runtime_status": None, "runtime_checks": [], "gold_fields_passed": None, "gold_fields_total": None,
               "report_passed": None, "passed": False, "errors": [], "usage_may_be_incomplete": True,
               **dict.fromkeys(STAT_FIELDS)}
        print(f"[batch] Starting {case} (one execution).", flush=True)
        process_started = time.perf_counter()
        try:
            with (folder / "console.log").open("w", encoding="utf-8") as log:
                process = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / f"{method}.py"),
                                          "--case", case, "--split", split, "--output", str(folder)], cwd=ROOT,
                                         stdout=log, stderr=subprocess.STDOUT, check=False)
            row["process_returncode"] = process.returncode
        except Exception as error:
            row["errors"].append({"stage": "process", "error": f"{type(error).__name__}: {error}"})
        row["process_seconds"] = round(time.perf_counter() - process_started, 2)
        result = None
        try:
            result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
            row.update(runtime_status=result["status"], runtime_checks=result["checks"])
            row.update({key: result["stats"].get(key) for key in STAT_FIELDS})
            row["usage_may_be_incomplete"] = not result["stats"].get("usage_available", False)
            requests = [json.loads(line) for line in (folder / "requests.jsonl").read_text(encoding="utf-8").splitlines()]
            starts = [r for r in requests if r["event"] == "request_start"]
            ends = [r for r in requests if r["event"] == "request_end"]
            row["usage_may_be_incomplete"] |= len(starts) != len(ends) or any(r["outcome"] != "response" for r in ends)
        except Exception as error:
            row["usage_may_be_incomplete"] = True
            row["errors"].append({"stage": "read_result_or_requests", "error": f"{type(error).__name__}: {error}"})
        gold = None
        if result is not None:
            try:
                gold = evaluate_case(case, folder, split=split)  # Only after this solver process exits.
                row.update(gold_fields_passed=gold["gold_fields_passed"], gold_fields_total=gold["gold_fields_total"])
            except Exception as error:
                row["errors"].append({"stage": "gold", "error": f"{type(error).__name__}: {error}"})
            try:  # Report checking still runs if gold scoring fails.
                report = evaluate_report(folder)
                row["report_passed"] = report["passed"]
            except Exception as error:
                row["errors"].append({"stage": "report", "error": f"{type(error).__name__}: {error}"})
        row["passed"] = (not row["errors"] and row["process_returncode"] == 0 and row["runtime_status"] == "completed"
                         and bool(gold and gold["acceptance_passed"]) and row["report_passed"] is True)
        write_json(folder / "batch_case.json", row)
        rows.append(row)
        summary = save_summary(output, cases, rows, started, split=split, method=method)
        print(f"[batch] {case}: status={row['runtime_status']}, gold={row['gold_fields_passed']}/{row['gold_fields_total']}, "
              f"report={row['report_passed']}, passed={row['passed']}.", flush=True)
    print(f"[batch] Finished {len(rows)} cases; {summary['fully_passed']} fully passed. Summary: {output / 'summary.md'}", flush=True)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", nargs="+")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--method", choices=("single_agent", "multi_agent", "sql_playbook"), default="single_agent")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or ROOT / "runs/batch" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    summary = run_batch(args.cases, output, split=args.split, method=args.method)
    raise SystemExit(0 if summary["fully_passed"] == len(summary["cases"]) else 1)
