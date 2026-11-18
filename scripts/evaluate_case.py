"""Score one saved case run offline; never calls the model.

Example: python scripts/evaluate_case.py --case-id C07 --run runs/C07/run_id
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.compare_c06_effort import assess  # noqa: E402


def evaluate_case(case_id: str, folder: Path, split="train"):
    if split not in ("train", "test"):
        raise ValueError("split must be train or test.")
    public = [json.loads(line) for line in
              (ROOT / f"gold/{split}/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
    case = next((row for row in public if row["case_id"] == case_id), None)
    if case is None:
        raise ValueError(f"Unknown {split} case: {case_id}.")
    folder = folder.resolve()
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    for key in ("case_id", "snapshot_id", "question"):
        if result.get(key) != case[key]:
            raise ValueError(f"Run {key} does not match the selected public case {case_id}.")
    if result.get("split", "train") != split:  # Older train runs have no split field.
        raise ValueError(f"Run split does not match the selected {split} split.")
    gold_path = ROOT / f"gold/{split}/cases" / f"{case_id}.yaml"
    gold = yaml.safe_load(gold_path.read_text(encoding="utf-8"))["gold"]
    assessment = assess(folder, gold)
    assessment.update(case_id=case_id, snapshot_id=case["snapshot_id"], split=split,
        acceptance_passed=(result["status"] == "completed"
                           and assessment["gold_fields_passed"] == assessment["gold_fields_total"]
                           and assessment["rechecked_with_current_validator"] == []),
        scope="Structured gold fields and saved query checks; not a full narrative score.",
        token_note="Reported usage covers returned responses; a failed/in-flight request may have unknown usage.")
    (folder / "gold_check.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    score = f"{assessment['gold_fields_passed']}/{assessment['gold_fields_total']}" if assessment["prediction_present"] else "N/A (no answer)"
    lines = [f"# {case_id} offline evaluation", "", case["question"], "",
        f"Original status: {result['status']}. Structured gold: {score}. Acceptance passed: {assessment['acceptance_passed']}.", "",
        "| Measure | Value |", "| --- | ---: |"]
    for key in ("tool_calls", "model_calls", "input_tokens", "output_tokens", "total_tokens", "seconds"):
        lines.append(f"| {key} | {result['stats'][key]:,} |")
    lines += ["", "| Field | Actual | Gold | Passed |", "| --- | --- | --- | --- |"]
    for check in assessment["gold_checks"]:
        lines.append(f"| {check['field']} | {check['actual']} | {check['gold']} | {check['passed']} |")
    lines += ["", "Runtime checks:", *[f"- {e}" for e in result["checks"]], "",
              assessment["scope"], "", assessment["token_note"], "",
              "Gold was read only by this post-run evaluator, not by the solving Agent."]
    (folder / "evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return assessment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id", "--case", dest="case_id", required=True)
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    assessment = evaluate_case(args.case_id, args.run, split=args.split)
    print(json.dumps({key: assessment[key] for key in
        ("case_id", "runtime_status", "acceptance_passed", "gold_fields_passed", "gold_fields_total", "stats")},
        ensure_ascii=False, indent=2))
    return 0 if assessment["acceptance_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
