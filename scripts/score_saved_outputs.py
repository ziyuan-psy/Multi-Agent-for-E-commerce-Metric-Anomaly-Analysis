"""Rebuild or verify final evaluation reports from saved outputs only.

No API key, DuckDB file, snapshot, archive, model SDK or solver import is used.
Run from any directory; all CLI paths are relative to the repository.
"""
from __future__ import annotations

from collections import Counter
import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROVENANCE = ROOT / "_evaluation"
OUT = ROOT / "reports/final_evaluation"
LEGACY = ROOT / "reports/final_evaluation_legacy_end_to_end"
METHODS = ["sql_playbook", "single_agent", "multi_agent"]
NAMES = {"sql_playbook": "Fixed SQL", "single_agent": "Single agent", "multi_agent": "Two agents"}
NUMERIC = ["current_period_value", "comparison_period_value", "baseline_8p_mean"]
FIELDS = ["metric", "anomaly_exists", *NUMERIC, "root_cause_type", "main_driver.dimension", "main_driver.value", "hypothesis_check.verdict"]


def read(path, fallback=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else fallback


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hashes(paths):
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(paths) if p.is_file()}


def ratio(n, d):
    return {"numerator": n, "denominator": d, "rate": n / d if d else None}


def fmt(r):
    return f"{r['numerator']}/{r['denominator']} ({r['rate']:.1%})" if r["rate"] is not None else f"N/A ({r['numerator']}/{r['denominator']})"


def table(headers, rows):
    def cell(v):
        return str(v).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |",
                       *["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]])


def lookup(obj, field):
    for part in field.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return None
        obj = obj[part]
    return obj


def present(obj, field):
    # An explicit null main_driver correctly represents no driver on controls.
    if field.startswith("main_driver.") and "main_driver" in obj and obj["main_driver"] is None:
        return True
    parts = field.split(".")
    for part in parts:
        if not isinstance(obj, dict) or part not in obj:
            return False
        obj = obj[part]
    return True


def field_check(pred, gold, field):
    if field == "hypothesis_check.verdict" and gold.get("hypothesis_check") is None:
        return {"field": field, "applicable": False, "present": present(pred, field),
                "actual": lookup(pred, field), "expected": None, "passed": None,
                "note": "No explicit gold hypothesis: extra hypothesis content is ignored for diagnostic scoring."}
    got, expected = lookup(pred, field), lookup(gold, field)
    exists = present(pred, field)
    if field in NUMERIC:
        tolerance = gold["expected_values"]["tolerance"]
        passed = exists and type(got) in (int, float) and math.isfinite(got) and math.isclose(
            got, expected, rel_tol=tolerance.get("relative", 0), abs_tol=tolerance.get("absolute", 0))
    else:
        passed = exists and type(got) is type(expected) and got == expected
    return {"field": field, "applicable": True, "present": exists, "actual": got,
            "expected": expected, "passed": passed}


def consistency_warnings(pred):
    warnings = []
    cause = pred.get("root_cause_type")
    if pred.get("anomaly_exists") is True and cause in ("no_anomaly", "no_anomaly_calendar_effect"):
        warnings.append("Anomaly flag is true but cause is a no-anomaly label.")
    if pred.get("anomaly_exists") is False and cause not in (None, "no_anomaly", "no_anomaly_calendar_effect"):
        warnings.append("Anomaly flag is false but an anomalous cause label is present.")
    return warnings


def trace_links(row, extra=False):
    base = "../../" + row["trace_folder"]
    names = ["result.json", "gold_check.json", "queries.json", "events.json"]
    if extra:
        names += ["report_check.json", "handoff.md"]
    return " · ".join(f"[{name}]({base}/{name})" for name in names if (ROOT / row["trace_folder"] / name).is_file())


def normalized_sha(path):
    """Ignore only Git/OS line-ending differences in archived text artifacts."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify_inputs():
    manifest = read(PROVENANCE / "saved_output_manifest.json")
    actual = {}
    for name, expected in manifest["normalized_sha256"].items():
        path = ROOT / name
        if not path.is_file():
            raise ValueError(f"Missing saved evaluation input: {name}")
        actual[name] = normalized_sha(path)
        if actual[name] != expected:
            raise ValueError(f"Saved evaluation input changed: {name}")
    return actual


def validate_links():
    for path in OUT.glob("*.md"):
        for ref in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if not ref.startswith(("http:", "https:", "#")) and not (path.parent / ref).exists():
                raise ValueError(f"Broken report link: {path.name}: {ref}")
    index = OUT / "index.html"
    if index.is_file():
        for ref in re.findall(r'href="([^"]+)"', index.read_text(encoding="utf-8")):
            if not ref.startswith(("http:", "https:", "#")) and not (OUT / ref).exists():
                raise ValueError(f"Broken report index link: {ref}")


def main():
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify saved scores without writing any file.")
    parser.add_argument("--output-dir", default="reports/final_evaluation", help="Output directory directly under reports/, relative to the repository.")
    args = parser.parse_args()
    OUT = (ROOT / args.output_dir).resolve()
    if OUT.parent != (ROOT / "reports").resolve() or OUT == LEGACY.resolve():
        parser.error("Keep output in a direct child of reports/ and preserve the legacy directory.")
    before = verify_inputs()
    protocol = read(PROVENANCE / "protocol.json")
    scoring_protocol = read(PROVENANCE / "content_scoring_protocol.json")
    if protocol["phase"] != "executions_finished":
        raise ValueError("The saved final experiment is not marked finished.")
    # Historical protocol paths are metadata; replay always uses this checkout.
    batch_root = ROOT / "runs/final_holdout_20261130"
    legacy_metrics = read(LEGACY / "metrics.json")["metrics"]
    legacy_rows = read(LEGACY / "case_results.json")
    cases = protocol["cases"]
    gold = {case: yaml.safe_load((ROOT / f"gold/test/cases/{case}.yaml").read_text(encoding="utf-8"))["gold"] for case in cases}
    npos = sum(g["anomaly_exists"] for g in gold.values())
    nneg = len(cases) - npos
    definitions = {
        "version": "post_run_content_v2", "created_at_utc": scoring_protocol["created_at_utc"],
        "frozen_commit": protocol["frozen_commit"], "methods": METHODS, "cases": cases,
        "timing": "Component rubric adopted after review of the initial holdout results; supplementary offline rescoring of the same frozen outputs.",
        "selection": "Use saved result.prediction when it is a dict; otherwise use saved final model_prediction when it is a dict; otherwise no diagnostic object. Never select an earlier/best draft or merge fields across objects.",
        "publication_gate": "None for content metrics: completed/report-pass/exit-code are not prerequisites. Original delivery metrics are retained separately.",
        "fields": "Required applicable fields are scored independently. Extra keys and unsolicited hypotheses on gold-null-hypothesis cases do not reduce content scores.",
        "missing": "Missing requested values fail their own field checks. Do not calculate or insert KPI values from SQL traces, decomposition summaries, prose or snapshots.",
        "numeric_tolerance": "Unchanged per-case expected_values.tolerance from frozen gold.",
        "detection": "Compare saved anomaly_exists flag directly with gold. Report missing flags as U+/U-, not normal. The flag comparison does not validate metric/population/evidence; show those limitations alongside it.",
        "cause_type": "Exact root_cause_type on the 14 true-anomaly cases, denominator includes missing predictions.",
        "driver": "Exact driver dimension AND value on the 14 true-anomaly cases. Cause + driver is reported separately.",
        "kpi": "Each KPI independently, plus all three values jointly, over all 17 cases.",
        "hypothesis": "Only the 5 cases with a gold user hypothesis enter the verdict denominator; no-hypothesis cases are not silently counted as correct.",
        "coverage_reference": "Secondary reference only: all applicable requested fields correct, ignoring extra keys and gold-null-hypothesis content; no publication gate. Not the primary content metric.",
        "consistency": "Recorded runtime/report failures and simple categorical contradictions remain visible; they do not zero otherwise correct fields.",
        "no_execution": "No model calls, database queries, solver imports, source modifications or case reruns.",
    }
    rows = []
    metrics = {}
    for method in METHODS:
        subset = []
        for case in cases:
            folder = batch_root / method / case
            saved = read(folder / "result.json", {})
            if isinstance(saved.get("prediction"), dict):
                pred, source = saved["prediction"], "prediction"
            elif isinstance(saved.get("model_prediction"), dict):
                pred, source = saved["model_prediction"], "model_prediction"
            else:
                pred, source = {}, "none"
            prior = next(r for r in legacy_rows if r["method"] == method and r["case_id"] == case)
            original_assessment = read(folder / "gold_check.json", {})
            for original_check in original_assessment.get("gold_checks", []):
                assert original_check["gold"] == lookup(gold[case], original_check["field"]), (method, case, original_check["field"])
            checks = [field_check(pred, gold[case], field) for field in FIELDS]
            flags = {c["field"]: c["passed"] for c in checks}
            actual, predicted = gold[case]["anomaly_exists"], pred.get("anomaly_exists")
            if type(predicted) is not bool:
                outcome = "U+" if actual else "U-"
            else:
                outcome = ("TP" if predicted else "FN") if actual else ("FP" if predicted else "TN")
            hypothesis = pred.get("hypothesis_check")
            extra_hyp = (gold[case].get("hypothesis_check") is None and isinstance(hypothesis, dict)
                         and (bool(hypothesis.get("hypothesis")) or hypothesis.get("verdict") not in (None, "not_applicable")))
            row = {"method": method, "case_id": case, "question": saved.get("question", ""),
                   "gold_anomaly": actual, "gold_cause": gold[case]["root_cause_type"],
                   "gold_scope": gold[case].get("scope"), "question_target": saved.get("question_target"),
                   "prediction_source": source, "diagnostic_object_present": source != "none", "prediction": pred,
                   "status": saved.get("status"), "unpublished_draft": source != "none" and not prior["eligible_answer"],
                   "content_detection": outcome, "legacy_detection": prior["detection"],
                   "legacy_eligible_answer": prior["eligible_answer"], "legacy_full_pass": prior["full_pass"],
                   "legacy_gold_score": {"passed": prior["gold_fields_passed"], "total": prior["gold_fields_total"]},
                   "field_checks": checks, "fields_correct": sum(c["passed"] is True for c in checks),
                   "fields_applicable": sum(c["applicable"] for c in checks),
                   "required_coverage_pass": all(c["passed"] is True for c in checks if c["applicable"]),
                   "cause_type_correct": flags["root_cause_type"] is True,
                   "driver_correct": all(flags[k] is True for k in ("main_driver.dimension", "main_driver.value")),
                   "cause_and_driver_correct": all(flags[k] is True for k in ("root_cause_type", "main_driver.dimension", "main_driver.value")),
                   "all_kpi_correct": all(flags[k] is True for k in NUMERIC),
                   "ignored_extra_hypothesis": bool(extra_hyp), "consistency_warnings": consistency_warnings(pred),
                   "runtime_checks": saved.get("checks", []), "report_errors": prior["report_errors"],
                   "verifier_reviews": saved.get("verifier_reviews", []), "stats": saved.get("stats", {}),
                   "sql_attempts": prior["sql_attempts"], "sql_successes": prior["sql_successes"],
                   "trace_folder": folder.relative_to(ROOT).as_posix()}
            subset.append(row)
            rows.append(row)
        confusion = Counter(r["content_detection"] for r in subset)
        normal_answered = confusion["FP"] + confusion["TN"]
        positive = [r for r in subset if r["gold_anomaly"]]
        by_field = {field: ratio(sum(c["passed"] is True for r in subset for c in r["field_checks"] if c["field"] == field),
                                 sum(c["applicable"] for r in subset for c in r["field_checks"] if c["field"] == field)) for field in FIELDS}
        metrics[method] = {
            "n": len(cases), "positive_cases": npos, "normal_controls": nneg,
            "diagnostic_objects": ratio(sum(r["diagnostic_object_present"] for r in subset), len(cases)),
            "prediction_source_counts": dict(Counter(r["prediction_source"] for r in subset)),
            "unpublished_draft_cases": [r["case_id"] for r in subset if r["unpublished_draft"]],
            "fields": by_field, "confusion": {key: confusion[key] for key in ("TP", "FP", "FN", "TN", "U+", "U-")},
            "flag_accuracy": ratio(confusion["TP"] + confusion["TN"], len(cases)),
            "precision": ratio(confusion["TP"], confusion["TP"] + confusion["FP"]),
            "recall": ratio(confusion["TP"], npos),
            "normal_control_flag_coverage": ratio(normal_answered, nneg),
            "false_alarm_rate_answered": ratio(confusion["FP"], normal_answered),
            "observed_false_alarms_all_controls": ratio(confusion["FP"], nneg),
            "cause_type": ratio(sum(r["cause_type_correct"] for r in positive), npos),
            "driver": ratio(sum(r["driver_correct"] for r in positive), npos),
            "cause_and_driver": ratio(sum(r["cause_and_driver_correct"] for r in positive), npos),
            "all_kpi": ratio(sum(r["all_kpi_correct"] for r in subset), len(cases)),
            "hypothesis": by_field["hypothesis_check.verdict"],
            "sql_attempt_success": ratio(sum(r["sql_successes"] for r in subset), sum(r["sql_attempts"] for r in subset)),
            "required_coverage_reference": ratio(sum(r["required_coverage_pass"] for r in subset), len(cases)),
            "required_coverage_cases": [r["case_id"] for r in subset if r["required_coverage_pass"]],
            "ignored_extra_hypothesis_cases": [r["case_id"] for r in subset if r["ignored_extra_hypothesis"]],
            "categorical_contradiction_cases": [r["case_id"] for r in subset if r["consistency_warnings"]],
        }
    verify_metrics(rows, metrics, legacy_metrics)
    if args.check:
        existing = read(OUT / "metrics.json", {})
        if existing.get("content_metrics") != metrics or existing.get("legacy_end_to_end_metrics") != legacy_metrics:
            raise ValueError("Saved report metrics do not match a replay of the unchanged inputs.")
        if read(OUT / "case_results.json", []) != rows:
            raise ValueError("Saved per-case scores do not match a replay of the unchanged inputs.")
        validate_links()
        if verify_inputs() != before:
            raise ValueError("An input changed during verification.")
        print(json.dumps({"check_passed": True, "case_method_pairs": len(rows), "inputs_verified": len(before),
                          "additional_model_calls": 0, "files_written": 0}))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    entrypoint = OUT / "README.md"
    if not entrypoint.exists():
        canonical_readme = ROOT / "reports/final_evaluation/README.md"
        entrypoint.write_text(canonical_readme.read_text(encoding="utf-8"), encoding="utf-8")
    dump(OUT / "content_protocol.json", definitions)
    dump(OUT / "case_results.json", rows)
    dump(OUT / "metrics.json", {"rubric": "post_run_content_v2", "frozen_commit": protocol["frozen_commit"],
                               "content_metrics": metrics, "legacy_end_to_end_metrics": legacy_metrics,
                               "definitions": definitions})
    metric_rows = [("Saved diagnostic objects", "diagnostic_objects"), ("Anomaly flag accuracy", "flag_accuracy"),
                   ("Anomaly precision", "precision"), ("Anomaly recall (all true anomalies)", "recall"),
                   ("False alarm rate (controls with flags)", "false_alarm_rate_answered"),
                   ("Normal-control flag coverage", "normal_control_flag_coverage"),
                   ("Cause type correct (true anomalies)", "cause_type"), ("Driver dimension + member correct", "driver"),
                   ("Cause + driver jointly correct", "cause_and_driver"), ("All three KPI values correct", "all_kpi"),
                   ("Explicit user-hypothesis verdict correct", "hypothesis"), ("SQL attempt execution success", "sql_attempt_success")]
    content_table = table(["Content metric (no delivery gate)", *[NAMES[m] for m in METHODS]],
                          [[label, *[fmt(metrics[m][key]) for m in METHODS]] for label, key in metric_rows])
    confusion_table = table(["Saved-output outcome", *[NAMES[m] for m in METHODS]],
                            [[key, *[metrics[m]["confusion"][key] for m in METHODS]] for key in ("TP", "FP", "FN", "TN", "U+", "U-")])
    legacy_table = table(["Original end-to-end metric (unchanged)", *[NAMES[m] for m in METHODS]],
                        [[label, *[fmt(legacy_metrics[m][key]) for m in METHODS]] for label, key in
                         (("Accepted answer coverage", "answer_coverage"), ("Strict full success", "full_success"),
                          ("Delivered anomaly recall", "recall_end_to_end"), ("Delivered cause + driver correct", "root_cause_top1"),
                          ("Delivered KPI correctness", "kpi_correct"))])
    field_table = table(["Field", *[NAMES[m] for m in METHODS]], [[field, *[fmt(metrics[m]["fields"][field]) for m in METHODS]] for field in FIELDS])
    resource_table = table(["Recorded resource use (unchanged)", *[NAMES[m] for m in METHODS]], [
        ["Mean process seconds", *[f"{legacy_metrics[m]['mean_process_seconds']:.1f}" for m in METHODS]],
        ["Mean tool calls", *[f"{legacy_metrics[m]['mean_recorded_tool_calls']:.2f}" for m in METHODS]],
        *[[label, *[f"{legacy_metrics[m]['recorded_totals'][key]:,}" for m in METHODS]] for label, key in
          (("Model requests", "model_calls"), ("Input tokens", "input_tokens"), ("Output tokens", "output_tokens"), ("Total tokens", "total_tokens"))]])
    coverage_table = table(["Secondary joint reference", *[NAMES[m] for m in METHODS]],
                           [["All applicable requested fields covered; extras ignored", *[fmt(metrics[m]["required_coverage_reference"]) for m in METHODS]]])
    case_table = table(["Case", "Gold type", *[NAMES[m] for m in METHODS]], [
        [case, gold[case]["root_cause_type"], *[f"{r['content_detection']}; {r['fields_correct']}/{r['fields_applicable']} fields; {r['status']}" for m in METHODS
                                              for r in rows if r["method"] == m and r["case_id"] == case]] for case in cases])
    (OUT / "metrics_table.md").write_text("# Content diagnostics — post-run scoring\n\nIncludes saved unpublished drafts; does not mean successful delivery. Original tolerances and gold labels are unchanged. Hypothesis verdict is scored on five applicable cases only.\n\n" +
        content_table + "\n\n" + confusion_table + "\n\n## Original end-to-end comparison\n\n" + legacy_table +
        "\n\n## Field-level checks\n\n" + field_table + "\n\n" + coverage_table +
        "\n\nThe joint reference is supplementary, not the primary score.\n\n" + resource_table + "\n", encoding="utf-8")
    (OUT / "case_table.md").write_text("# Per-case content diagnostics\n\nCounts cover only applicable required fields. Extra hypotheses on no-hypothesis cases are ignored. TP/FP/FN/TN describe saved flags, including unpublished drafts. U means no saved flag, not normal. Original runtime statuses remain visible.\n\n" + case_table + "\n", encoding="utf-8")
    slide_table = table(["诊断内容指标（含最终草稿）", "固定 SQL", "单 agent", "双 agent"],
                        [[label, *[fmt(metrics[m][key]) for m in METHODS]] for label, key in
                         (("异常标志匹配", "flag_accuracy"), ("异常 Precision", "precision"), ("异常 Recall", "recall"),
                          ("原因类型正确", "cause_type"), ("原因 + driver 同时正确", "cause_and_driver"),
                          ("三个 KPI 全部正确", "all_kpi"), ("明确用户假设判断正确", "hypothesis"))])
    (OUT / "pre_results_table.md").write_text("# Pre 主表：分项诊断内容\n\n这是看到原始结果后、按用户要求对同一批冻结输出进行的补充重评分。包含未通过发布校验的最终草稿；不代表系统已交付成功答案。\n\n" + slide_table +
        "\n\n固定 SQL 仅 4/17 个案例有保存的诊断对象，三个正常 controls 均没有输出，不能把它的零已观察误报解释成正常识别能力良好。两种 agent 的保存内容均为 TP=11、FP=1、FN=3、TN=2。\n\n## 原始端到端对照，保持不变\n\n" + legacy_table +
        "\n\n## 开销，保持不变\n\n" + resource_table + "\n", encoding="utf-8")
    write_cases(rows, gold)
    write_analysis(rows, metrics)
    write_reports(protocol, definitions, content_table, confusion_table, legacy_table, field_table, resource_table, coverage_table)
    after = verify_inputs()
    if before != after:
        raise ValueError("A saved input changed during report generation.")
    audit = {"frozen_commit": protocol["frozen_commit"], "rubric": definitions["version"],
             "case_method_pairs": len(rows), "inputs_verified": len(before),
             "input_line_endings": "SHA-256 after normalizing CRLF to LF; all other bytes are checked.",
             "saved_inputs_unchanged": True, "legacy_reports_preserved": True,
             "additional_model_calls": 0, "additional_solver_runs": 0, "additional_sql_queries": 0,
             "normalized_input_sha256": after, "entrypoint": "scripts/score_saved_outputs.py"}
    dump(OUT / "offline_scoring_audit.json", audit)
    validate_links()
    print(json.dumps({"reports": OUT.relative_to(ROOT).as_posix(), "case_method_pairs": len(rows),
                      "inputs_verified": len(before), "additional_model_calls": 0, "saved_inputs_unchanged": True}))


def write_cases(rows, gold):
    explanations = {
        "C25": ("Extra hypothesis is ignored; core diagnosis receives credit", "双 agent 诊断了正确的 basket-size decline、units_per_order 和三个 KPI。Gold 没有用户假设，因此多输出的 supported 不再扣核心诊断分；本案适用字段为 8/8。单 agent 的机制和 driver 仍不匹配。"),
        "C39": ("Correct components receive credit despite failed delivery", "双 agent 的异常标志、KPI 和 Japan driver 都正确，原因类型却误判为 mix_shift。新口径分别给正确字段分数，原因类型不得分；原始 failed_checks 和交付失败不变。Verifier 两次 pass 仍未识别机制错误。"),
        "C29": ("Correct mechanism does not imply correct localization", "双 agent 识别 price_drop，因此原因类型得分；但 driver 是 avg_unit_price，未定位 gold 的商品类别 Outerwear & Coats，因此定位不得分。报告约束失败单独保留。"),
        "C49": ("Content false alarm is visible even when publication was blocked", "两种 agent 的保存内容都将 Belgium 的局部退货率当作 site-wide 目标，并判断异常。新内容评分都记 FP；双 agent 原始交付口径仍为 U−，因为报告未交付。这两个口径不能混用。"),
        "C33": ("Wrong target metric remains an error", "问题问美国订单发货耗时，两个 agent 都选了订单数。发货耗时 gold 当前 1.7583 天、基线 1.501836 天；模型按订单数 488 与 489.75 判断正常。新口径仍记 FN，并记录指标及 KPI 错误。"),
        "C12": ("Evidence and explicit hypothesis are separate dimensions", "保存的两个 agent 输出均正确识别 channel_traffic_drop 与 Facebook，KPI 也正确。单 agent 错判用户 conversion 假设；双 agent 在 Verifier 要求补 sessions 后，假设判断也正确。不能再说单 agent 在本案完全没有正确诊断。"),
    }
    lines = ["# Presentation cases — content and delivery kept separate", "", "Purposeful examples illustrate the revised rubric and its limits; they do not replace the full 17-case table or establish a causal effect of the Verifier.", ""]
    for case, (title, explanation) in explanations.items():
        lines += [f"## {case}: {title}", "", explanation, ""]
        subset = [r for r in rows if r["case_id"] == case]
        lines += [table(["Method", "Saved flag outcome", "Cause correct", "Driver correct", "3 KPIs correct", "Applicable fields", "Runtime", "Original full pass"],
                        [[NAMES[r["method"]], r["content_detection"], r["cause_type_correct"], r["driver_correct"], r["all_kpi_correct"],
                          f"{r['fields_correct']}/{r['fields_applicable']}", r["status"], r["legacy_full_pass"]] for r in subset]), ""]
        for row in subset:
            lines += [f"- **{NAMES[row['method']]}**: source=`{row['prediction_source']}`; unpublished draft={row['unpublished_draft']}. " + trace_links(row, True)]
        two = next(r for r in subset if r["method"] == "multi_agent")
        lines += ["", "Recorded verifier reviews (unchanged):", "", "```json", json.dumps(two["verifier_reviews"], ensure_ascii=False, indent=2), "```", ""]
    (OUT / "presentation_cases.md").write_text("\n".join(lines), encoding="utf-8")
    dump(OUT / "presentation_cases.json", [{"case_id": c, "title": t, "analysis": e, "methods": [r for r in rows if r["case_id"] == c]} for c, (t, e) in explanations.items()])


def write_analysis(rows, metrics):
    lines = ["# Failure and partial-success analysis — content rubric", "", "Correct fields receive credit even on failed runtime checks. Required-field errors, missing data, ignored extra information and delivery problems are listed separately. Original classifications are preserved in [legacy analysis](../final_evaluation_legacy_end_to_end/failure_analysis.md).", ""]
    lines += ["## Main observations", "", "- Both agent systems have identical saved-flag detection outcomes: TP=11, FP=1, FN=3, TN=2. This includes unpublished drafts, not just delivered answers.",
              "- Two agents improve cause-type matching from 7/14 to 8/14 and explicit-hypothesis verdicts from 3/5 to 4/5 in this single run. Cause + driver remains 6/14 for both, and all-three-KPI correctness remains 9/17.",
              "- The scope/metric problems remain: C03 misses the department-filtered return-rate current value; C05/C09 incorrectly narrow site-wide questions to a hypothesis country; C49 uses Belgium rather than site-wide; C33 selects order counts rather than shipping time.",
              "- Evidence/integration problems remain: C15/C19 need session evidence not available in their selected orders tool path; C22/C35/C55 lack accepted headline KPI values in the saved output. Raw categorical fields can still receive credit, but KPI values are never reconstructed by this analysis.",
              "- C25 demonstrates the extra-information rule; C29 separates a correct price mechanism from missing category localization; C39 separates correct detection/numbers from a wrong cause type. See [case narratives](presentation_cases.md).",
              "- Fixed SQL has no saved diagnostic object on 13/17 cases; absence is retained as missing, not silently discarded or marked normal.", ""]
    partial = []
    for method in METHODS:
        lines += ["## " + NAMES[method], ""]
        for row in [r for r in rows if r["method"] == method]:
            wrong = [c for c in row["field_checks"] if c["applicable"] and not c["passed"]]
            if not wrong and not row["runtime_checks"] and not row["ignored_extra_hypothesis"]:
                continue
            partial.append(row)
            lines += [f"### {row['case_id']}", "", row["question"], "",
                f"Saved-object source: `{row['prediction_source']}`. Runtime: `{row['status']}`. Content detection: `{row['content_detection']}`. Applicable fields: {row['fields_correct']}/{row['fields_applicable']}. Original strict full success: {row['legacy_full_pass']}.", "",
                f"Parsed target: `{row['question_target']}`; gold scope: `{row['gold_scope']}`.", "",
                table(["Requested field", "Present", "Saved value", "Gold"], [[c["field"], c["present"], c["actual"], c["expected"]] for c in wrong]) if wrong else "All applicable requested fields match.", ""]
            if row["ignored_extra_hypothesis"]:
                lines += ["Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.", ""]
            issues = list(dict.fromkeys(row["consistency_warnings"] + row["runtime_checks"] + row["report_errors"]))
            if issues:
                lines += ["Independent consistency/delivery notes:", "", *["- " + issue for issue in issues], ""]
            lines += [trace_links(row, True), ""]
    (OUT / "failure_analysis.md").write_text("\n".join(lines), encoding="utf-8")
    dump(OUT / "failures.json", partial)


def write_reports(protocol, definitions, content_table, confusion_table, legacy_table, field_table, resource_table, coverage_table):
    intro = ["# Final evaluation — component-level content diagnostics", "",
             f"Frozen system commit: `{protocol['frozen_commit']}`. Existing 51 case-method runs only; no rerun, new model call, SQL query or system/prompt modification.", "",
             "## Why there are two score views", "", "The original experiment reported accepted end-to-end outputs and a strict nine-field success criterion. After viewing those results, a supplementary content rubric was adopted: score required diagnostic components separately, ignore unsolicited hypotheses where gold has none, and remove publication checks as prerequisites for content credit. This revision is explicitly post-run; original results and definitions are preserved unchanged in [the legacy report](../final_evaluation_legacy_end_to_end/evaluation_report.md).", "",
             "## Inputs, anomaly definition and labels", "", "The frozen holdout contains 17 synthetic TheLook-schema cases: 14 anomalies and three controls, selected from the existing 38-train/17-test split. An anomaly is an absolute relative change above 5% against the arithmetic mean of eight prior complete weekly KPI values; current week is excluded. Ratio KPIs average weekly rates. WoW is descriptive only. Controlled injections and SQL calculations/self-checks produce the labels. No test labels or scoring feedback entered a rerun or modified prompt.", "",
             "## Revised content rules", "", "1. Use the saved prediction object; if absent, use the final saved model_prediction. Never choose the best intermediate draft or combine objects.",
             "2. Each applicable required field receives independent credit. Extra keys and no-user-hypothesis material do not reduce core scores. Explicit hypotheses are still evaluated on the five applicable cases.",
             "3. Existing numeric tolerances and cause/driver labels remain unchanged. Missing numeric fields are not filled from queries, traces, weekly summaries or snapshots. Category localization is distinct from identifying a price mechanism.",
             "4. Runtime status, exit code and report acceptance do not gate content metrics. This includes unpublished drafts and measures recorded diagnostic content, not successfully delivered answers.",
             "5. Field/flag matches do not establish correct scope or fully grounded reasoning. Metric identification, KPI differences, contradictions, missing evidence and original delivery outcomes remain visible.", "",
             "Full rules: [content_protocol.json](content_protocol.json). Original frozen execution protocol: [protocol.json](../../_evaluation/protocol.json).", "",
             "## Content metrics — primary presentation table", "", content_table, "", "## Saved-output detection outcomes", "", confusion_table, "",
             "U+ and U− mean no saved anomaly flag on positive and negative cases. The fixed SQL method provides only four saved predictions and answers none of the three controls: its precision is based on three alarms and its answered-control false-alarm rate is undefined. Both LLM methods have saved flags for all 17 cases after including unpublished drafts; both now have one FP and three FNs. The original two-agent zero delivered false alarms was a publication outcome, not correct classification of all controls.", "",
             "## Original implementation-level end-to-end comparison — unchanged", "", legacy_table, "",
             "These outcomes retain the original gates and original handling of no-hypothesis cases. Do not replace or relabel them with content scores. Original accepted answers: fixed SQL 4/17, single agent 10/17, two agents 6/17. Strict full successes remain 2/17, 3/17 and 3/17.", "",
             "## Field details and a secondary joint reference", "", field_table, "", coverage_table, "",
             "Ignoring extra hypotheses gives C25 two-agent credit for all applicable requested fields. The joint reference remains a demanding conjunction and is not the headline content measure. Gold-null hypotheses are excluded, not counted as automatic successes.", "",
             "## Resource use — no additional inference cost", "", resource_table, "",
             "All recorded failed-run and Verifier usage is retained. USD estimates are omitted because an effective course/Portkey tariff was not supplied. Offline rescoring does not alter the original request, runtime or token measurements.", "",
             "## Interpreting this run", "", "Both agent systems have identical flag precision/recall in the saved content. The two-agent method has one additional cause-type match and one additional explicit-hypothesis match; cause-plus-driver accuracy and three-KPI accuracy are tied. It still delivers fewer accepted answers. These are small single-run differences between complete systems with different internal revision limits, prompts and checks, not an isolated or statistically established Verifier advantage.", "",
             "The remaining bottlenecks include question scope, metric selection, evidence availability/integration, mechanism classification and localization. Report consistency and successful SQL execution alone do not establish question correctness. No semantic LLM judge, prose-based answer recovery or new adversarial tests were introduced.", "",
             "## Evidence", "", "- [Pre-ready result tables](pre_results_table.md) and [Chinese presentation notes](pre_notes_zh.md).",
             "- [Per-case outcomes](case_table.md), [machine-readable content scores](case_results.json), [case narratives](presentation_cases.md), and [failure/partial-success analysis](failure_analysis.md).",
             "- [Original end-to-end metrics](../final_evaluation_legacy_end_to_end/metrics_table.md), [original audit](../final_evaluation_legacy_end_to_end/evaluation_audit.json), and [offline replay audit](offline_scoring_audit.json).", "",
             "The shared synthetic base, only three normal controls, one execution per case, revised post-run rubric, and inclusion of unpublished drafts limit generalization. No claim of production reliability or a statistically significant multi-agent improvement is supported.", ""]
    (OUT / "evaluation_report.md").write_text("\n".join(intro), encoding="utf-8")
    notes = ["# Pre 讲稿：内容诊断与端到端交付分开呈现", "",
             "## 评测口径", "", "系统冻结于 7f30efe，三种方法 × 17 个 holdout cases 各一次，原始执行未变。在复盘初次端到端评测结果后，对同一批输出补充分项内容评分；这不是新的独立 holdout 实验。", "",
             "内容评分逐项衡量异常标志、原因、driver、KPI 和明确用户假设；无用户假设时，多写假设不扣核心分。数值容差、gold 标签和 driver 定位要求未放宽。报告未通过或状态 failed_checks 不再让其他正确字段失分。", "",
             "使用每个 run 保存的 prediction；缺失时使用最后保存的 model_prediction。包含未通过交付检查的草稿；不挑中间最好答案，不从 SQL 补写缺失数值。", "",
             "## 主表", "", "直接使用 [pre_results_table.md](pre_results_table.md)。两个 agent 的内容检测均为 TP=11、FP=1、FN=3、TN=2，Precision=91.7%、Recall=78.6%。原因类型正确率为 7/14 与 8/14，原因+driver 均为 6/14，三个 KPI 全对均为 9/17，明确用户假设正确为 3/5 与 4/5。", "",
             "原始交付率仍为单 agent 10/17、双 agent 6/17；严格完整通过仍为两者 3/17。内容评分不能改称成功交付率，也不能把它当作一轮新的实验。固定 SQL 只有 4/17 保存了预测，三个 controls 没有输出，不能用零误报推断安全性。", "",
             "## 四个重点案例", "",
             "- **C25：额外内容不抹掉正确诊断。** 双 agent 的原因、driver、KPI 都对，多判一个用户未提出的假设，原来只有 8/9。新口径跳过不适用的假设项，为适用字段 8/8。",
             "- **C39：分项得分与交付失败可以并存。** 双 agent 检测、KPI、Japan 定位正确，原因错判 mix_shift；分别计分，failed_checks 保留。Verifier 两次 pass，没有发现该机制错误。",
             "- **C29：机制与定位分开。** 双 agent 识别 price_drop，原因得分；未找到 Outerwear & Coats 类别，driver 定位不得分。",
             "- **C49 / C33：真实问题不会因新口径消失。** C49 错把 Belgium 当成 site-wide，两种 agent 的保存内容都为 FP；C33 错把发货耗时当成订单数，两种都为 FN。双 agent 原来被拦住的草稿现在也暴露在内容评分中。", "",
             "C12 可作为补证据的辅助案例：两种 agent 的原因和 KPI 原本都对；双 agent 通过 Verifier 要求补 sessions，明确假设判断也正确。不要把它表述成单 agent 没有任何正确诊断。所有链接见 [案例分析](presentation_cases.md)。", "",
             "## 可以直接讲的英文", "",
             "> We separate diagnostic content from successful delivery. Using the same saved outputs, both agent systems achieved 91.7% anomaly precision and 78.6% recall. The two-agent system had slightly more correct cause-type and explicit-hypothesis judgments, while cause-plus-driver accuracy and KPI correctness were tied. These content scores include unpublished drafts. Under the implementation's initial strict acceptance checks, both systems still fully passed three of seventeen cases.", "",
             "## 教授反馈与限制", "", "异常定义仍为相对八周基线变化超过 5%，标签来自受控注入和 SQL 自检。内容口径明确报告误报和漏报，缺失预测与正常预测分开。Guardrails 与 handoff 可用原有架构/trace 说明，本次未增加演示或安全实验。", "",
             "17 个 synthetic cases、3 个正常 controls、每个 case 一次，不能声称显著提升或运行稳定性。调整后的口径必须标注为对既有输出的事后内容分析；保留原口径对照，不能只呈现较好看的数字。", ""]
    (OUT / "pre_notes_zh.md").write_text("\n".join(notes), encoding="utf-8")
    links = ["README.md", "pre_results_table.md", "pre_notes_zh.md", "evaluation_report.md", "metrics_table.md", "case_table.md", "presentation_cases.md", "failure_analysis.md", "metrics.json", "case_results.json", "../final_evaluation_legacy_end_to_end/evaluation_report.md"]
    page = '<!doctype html><html lang="en"><meta charset="utf-8"><title>Content diagnostics and delivery</title><style>body{font:16px system-ui;max-width:1050px;margin:36px auto;padding:0 20px;color:#172033}td,th{border:1px solid #ccd4df;padding:9px}table{border-collapse:collapse;width:100%}th{background:#edf2f8}li{margin:10px 0}a{color:#174fc4}</style><h1>Content diagnostics and delivery</h1><p>Supplementary post-run scoring of 51 unchanged case-method runs. Includes unpublished drafts; original end-to-end results are preserved.</p>'
    data = read(OUT / "metrics.json")
    page += '<table><tr><th>Method</th><th>Content precision</th><th>Content recall</th><th>Cause type</th><th>Original full success</th></tr>'
    for method in METHODS:
        m = data["content_metrics"][method]
        values = [NAMES[method], fmt(m["precision"]), fmt(m["recall"]), fmt(m["cause_type"]), fmt(data["legacy_end_to_end_metrics"][method]["full_success"])]
        page += '<tr>' + ''.join('<td>' + html.escape(v) + '</td>' for v in values) + '</tr>'
    page += '</table><ul>' + ''.join(f'<li><a href="{link}">{link}</a></li>' for link in links) + '</ul></html>'
    (OUT / "index.html").write_text(page, encoding="utf-8")


def verify_metrics(rows, metrics, legacy_metrics):
    assert len(rows) == 51 and len({(r["method"], r["case_id"]) for r in rows}) == 51
    for method in METHODS:
        m = metrics[method]
        assert sum(m["confusion"].values()) == 17
        assert m["fields"]["hypothesis_check.verdict"]["denominator"] == 5
        assert all(m["fields"][f]["denominator"] == 17 for f in FIELDS if f != "hypothesis_check.verdict")
        assert sum(r["legacy_full_pass"] for r in rows if r["method"] == method) == legacy_metrics[method]["full_success"]["numerator"]
    for method, expected_cause, expected_hyp in (("single_agent", 7, 3), ("multi_agent", 8, 4)):
        m = metrics[method]
        assert m["confusion"] == {"TP": 11, "FP": 1, "FN": 3, "TN": 2, "U+": 0, "U-": 0}
        assert m["cause_type"]["numerator"] == expected_cause
        assert m["cause_and_driver"]["numerator"] == 6
        assert m["all_kpi"]["numerator"] == 9
        assert m["hypothesis"]["numerator"] == expected_hyp
    c25 = next(r for r in rows if r["method"] == "multi_agent" and r["case_id"] == "C25")
    assert c25["required_coverage_pass"] and c25["fields_applicable"] == 8 and c25["ignored_extra_hypothesis"]
    c39 = next(r for r in rows if r["method"] == "multi_agent" and r["case_id"] == "C39")
    assert c39["content_detection"] == "TP" and c39["all_kpi_correct"] and not c39["cause_type_correct"] and not c39["legacy_full_pass"]
    for method in ("single_agent", "multi_agent"):
        c49 = next(r for r in rows if r["method"] == method and r["case_id"] == "C49")
        assert c49["content_detection"] == "FP"


if __name__ == "__main__":
    main()
