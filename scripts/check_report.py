"""Check a saved report against its SQL and calendar, without gold or model calls."""
import argparse
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reporting import check_report, render_summary_chart  # noqa: E402
from multi_reporting import check_report as check_multi_report, render_summary_chart as render_multi_chart  # noqa: E402


def evaluate_report(folder):
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    trace = json.loads((folder / "queries.json").read_text(encoding="utf-8"))
    calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    is_multi = result.get("method") == "multi_agent"
    assessment = (check_multi_report if is_multi else check_report)(result["question"], result["status"], result.get("prediction"), trace, calendar, dictionary,
                              report_text=(folder / "report.md").read_text(encoding="utf-8"), runtime_errors=result["checks"],
                              method=result.get("method", "single_agent"))
    if is_multi:
        facts = json.loads((folder / "report_facts.json").read_text(encoding="utf-8"))
        expected_chart = render_multi_chart(facts)
        if expected_chart is not None and ((not (folder / "chart.svg").is_file()) or
                                           (folder / "chart.svg").read_text(encoding="utf-8") != expected_chart):
            assessment["errors"].append("Published KPI chart differs from the checked overall numeric facts.")
            assessment["passed"] = False
    (folder / "report_check.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# Report consistency acceptance", "", f"Passed: {assessment['passed']}", "", assessment["scope"], "",
             *assessment["statements"], "", *[f"- {error}" for error in assessment["errors"]]]
    (folder / "report_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return assessment


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    assessment = evaluate_report(parser.parse_args().run)
    print(json.dumps({key: assessment[key] for key in ("passed", "errors", "calendar", "contribution")},
                     ensure_ascii=False, indent=2))
    raise SystemExit(0 if assessment["passed"] else 1)
