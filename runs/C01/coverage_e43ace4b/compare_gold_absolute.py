"""Supplemental offline gold comparison; no model calls or production-code changes."""
import json
import math
from pathlib import Path
import sys

import yaml

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[2]
sys.path.insert(0, str(ROOT))
from scripts.compare_c06_effort import lookup

result = json.loads((FOLDER / "result.json").read_text(encoding="utf-8"))
public = [json.loads(line) for line in (ROOT / "gold/train/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
case = next(row for row in public if row["case_id"] == result["case_id"])
assert all(result[key] == case[key] for key in ("case_id", "snapshot_id", "question"))
gold = yaml.safe_load((ROOT / "gold/train/cases" / f"{case['case_id']}.yaml").read_text(encoding="utf-8"))["gold"]
tolerance = gold["expected_values"]["tolerance"]
prediction = result["prediction"]
numeric = {"current_period_value", "comparison_period_value", "baseline_8p_mean"}
fields = ["metric", "anomaly_exists", *sorted(numeric), "root_cause_type",
          "main_driver.dimension", "main_driver.value", "hypothesis_check.verdict"]
checks = []
for field in fields:
    actual, expected = lookup(prediction, field), lookup(gold, field)
    if field in numeric:
        passed = type(actual) in (int, float) and math.isclose(
            actual, expected, rel_tol=tolerance.get("relative", 0), abs_tol=tolerance.get("absolute", 0))
    elif field == "hypothesis_check.verdict" and gold.get("hypothesis_check") is None:
        hypothesis = prediction.get("hypothesis_check", {})
        passed = actual == "not_applicable" and isinstance(hypothesis.get("hypothesis"), str) and not hypothesis["hypothesis"].strip()
    else:
        passed = type(actual) is type(expected) and actual == expected
    checks.append({"field": field, "actual": actual, "gold": expected, "passed": passed})
assessment = {"case_id": case["case_id"], "runtime_status": result["status"],
              "official_evaluator_status": "failed", "official_evaluator_error": "KeyError: 'relative'",
              "comparison_mode": "Supplemental offline comparison using the tolerance supplied by gold; not an official evaluator success.",
              "tolerance": tolerance, "gold_fields_passed": sum(row["passed"] for row in checks),
              "gold_fields_total": len(checks), "gold_checks": checks, "acceptance_passed": False,
              "stats": result["stats"]}
(FOLDER / "manual_gold_check.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
lines = ["# Supplemental C01 gold comparison", "", assessment["comparison_mode"], "",
         f"Original status: {result['status']}. Gold: {assessment['gold_fields_passed']}/9. Acceptance: failed.", "",
         f"Numeric tolerance: {tolerance}. Production evaluator stopped on missing relative tolerance; no code or original result was changed.", "",
         "| Field | Actual | Gold | Passed |", "| --- | --- | --- | --- |"]
lines += [f"| {row['field']} | {row['actual']} | {row['gold']} | {row['passed']} |" for row in checks]
(FOLDER / "manual_evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({key: assessment[key] for key in ("runtime_status", "official_evaluator_status", "gold_fields_passed", "gold_fields_total", "tolerance")}, indent=2))
