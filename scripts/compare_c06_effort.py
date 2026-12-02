"""Compare two saved C06 runs offline. Never makes model calls."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from single_agent import check_prediction  # noqa: E402
from multi_investigator import check_prediction as check_multi_prediction  # noqa: E402


def lookup(record, path):
    for key in path.split("."):
        if not isinstance(record, dict):
            return None
        record = record.get(key)
    return record


def assess(folder, gold):
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    trace = json.loads((folder / "queries.json").read_text(encoding="utf-8"))
    prediction = result.get("prediction")
    prediction_present = isinstance(prediction, dict)
    numeric = {"current_period_value", "comparison_period_value", "baseline_8p_mean"}
    fields = ["metric", "anomaly_exists", *sorted(numeric), "root_cause_type",
              "main_driver.dimension", "main_driver.value", "hypothesis_check.verdict"]
    checks = []
    for field in fields:
        got, expected = lookup(prediction, field), lookup(gold, field)
        comparison_note = None
        if not prediction_present:
            passed = None  # An API failure without an answer has no accuracy score.
        elif field in numeric:
            tolerance = gold["expected_values"]["tolerance"]
            passed = type(got) in (int, float) and math.isclose(
                got, expected, rel_tol=tolerance.get("relative", 0), abs_tol=tolerance.get("absolute", 0))
        elif field == "hypothesis_check.verdict" and "hypothesis_check" in gold and gold["hypothesis_check"] is None:
            hypothesis = prediction.get("hypothesis_check")
            passed = (isinstance(hypothesis, dict) and got == "not_applicable"
                      and isinstance(hypothesis.get("hypothesis"), str) and not hypothesis["hypothesis"].strip())
            comparison_note = "Gold hypothesis_check=null means no user hypothesis; accept only not_applicable with empty hypothesis text."
        else:
            passed = type(got) is type(expected) and got == expected
        checks.append({"field": field, "actual": got, "gold": expected, "passed": passed})
        if comparison_note:
            checks[-1]["comparison_note"] = comparison_note
    sql = [q for q in trace if "query" in q]
    assessment = {"folder": str(folder.relative_to(ROOT)), "runtime_status": result["status"],
        "runtime_checks": result["checks"], "prediction_present": prediction_present,
        "rechecked_with_current_validator": (check_multi_prediction if result.get("method") == "multi_agent" else check_prediction)(
            prediction, trace, result.get("question", "")) if prediction_present else None,
        "gold_fields_passed": sum(c["passed"] for c in checks) if prediction_present else None, "gold_fields_total": len(checks),
        "gold_checks": checks, "stats": result["stats"], "prediction": prediction,
        "sql_successes": sum(bool(q.get("ok")) for q in sql),
        "sql_errors": sum(not q.get("ok", False) for q in sql)}
    (folder / "gold_check.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return assessment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--low", type=Path, default=ROOT / "runs/C06/eebd1b25")
    parser.add_argument("--high", type=Path, required=True)
    args = parser.parse_args()
    gold_path = ROOT / "gold/train/cases/C06.yaml"
    gold = yaml.safe_load(gold_path.read_text(encoding="utf-8"))["gold"]
    low, high = assess(args.low.resolve(), gold), assess(args.high.resolve(), gold)
    caveat = ("Historical low run predates the purchases/purchase_sessions alias fix and passed "
              "offline revalidation; its measured cost includes the old validator's extra revision. "
              "These are two individual runs, not a controlled same-version A/B or a stability estimate.")
    data = {"case_id": "C06", "low": low, "high": high, "comparison_caveat": caveat,
            "scope": "Nine structured gold fields and actual query checks; no full narrative score.",
            "token_note": "Usage totals cover returned model responses. An interrupted in-flight request may have no reported usage."}
    (args.high / "comparison.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# C06 reasoning effort comparison", "", "| Measure | low | high |", "| --- | --- | --- |",
        f"| Original runtime status | {low['runtime_status']} | {high['runtime_status']} |",
        f"| Prediction produced | {low['prediction_present']} | {high['prediction_present']} |",
        f"| Structured gold fields passed | {str(low['gold_fields_passed']) + '/9' if low['prediction_present'] else 'N/A (no answer)'} | {str(high['gold_fields_passed']) + '/9' if high['prediction_present'] else 'N/A (no answer)'} |",
        f"| Current-validator errors | {len(low['rechecked_with_current_validator']) if low['prediction_present'] else 'N/A'} | {len(high['rechecked_with_current_validator']) if high['prediction_present'] else 'N/A'} |"]
    for field in ("tool_calls", "model_calls", "input_tokens", "output_tokens", "total_tokens", "seconds"):
        lines.append(f"| {field} | {low['stats'][field]:,} | {high['stats'][field]:,} |")
    lines += [f"| SQL successes / errors | {low['sql_successes']} / {low['sql_errors']} | {high['sql_successes']} / {high['sql_errors']} |",
              "", "## Field checks", "", "| Field | Gold | low | high |", "| --- | --- | --- | --- |"]
    for left, right in zip(low["gold_checks"], high["gold_checks"]):
        lines.append(f"| {left['field']} | {left['gold']} | {left['actual']} | {right['actual']} |")
    lines += ["", "## Limits and interpretation", "", caveat, "", data["scope"], "", data["token_note"],
              "", "High stop/check details:", *[f"- {e}" for e in high["runtime_checks"]],
              "", "Gold is read only by this post-run comparison, not by the solving Agent."]
    (args.high / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"low": {k: low[k] for k in ("runtime_status", "gold_fields_passed", "stats")},
                      "high": {k: high[k] for k in ("runtime_status", "gold_fields_passed", "stats")},
                      "report": str((args.high / "comparison.md").resolve())}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
