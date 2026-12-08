"""Build a gold-blind KPI preview for the ten live training snapshots."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from multi_agent_tools import QueryTools
from multi_reporting import question_target


CASES = ("C01", "C13", "C17", "C23", "C27", "C32", "C36", "C41", "C46", "C53")
LABELS = {
    "return_rate": ("Return rate", "percent"),
    "orders": ("Orders", "count"),
    "conversion_rate": ("Conversion rate", "percent"),
    "revenue": ("Revenue", "money"),
    "avg_delivery_days": ("Delivery time", "days"),
    "cancel_rate": ("Cancellation rate", "percent"),
    "sessions": ("Sessions", "count"),
}


def build():
    public = {row["case_id"]: row for row in map(json.loads,
        (ROOT / "gold/train/cases_public.jsonl").read_text(encoding="utf-8").splitlines())}
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    cases = []
    for case_id in CASES:
        question = public[case_id]["question"]
        target = question_target(question, dictionary)
        metric, country, department = target["metric"], target["country"] or "", target["department"] or ""
        tools = QueryTools(ROOT / f"snap{case_id[1:]}.duckdb")
        try:
            if metric == "return_rate":
                result = tools.get_return_rates("overall", country, department)
            elif metric == "orders":
                result = tools.get_orders(country)
            elif metric == "conversion_rate":
                result = tools.get_conversion_rates("overall", country)
            elif metric == "revenue":
                result = tools.get_revenue(country, department)
            elif metric == "avg_delivery_days":
                result = tools.get_delivery_times("overall", country)
            elif metric == "cancel_rate":
                result = tools.get_cancel_rates("overall", country, target["traffic_source"] or "")
            elif metric == "sessions":
                result = tools.get_session_counts(country)
            else:
                raise ValueError(f"Unsupported overview metric: {metric}")
            if not result.get("ok") or not result.get("rows"):
                raise ValueError(f"No KPI result for {case_id}: {result.get('error')}")
            row = result["rows"][0]
            current, previous, baseline = (float(row[key]) for key in
                ("current_value", "comparison_value", "baseline_8p_mean"))
            cases.append({"id": case_id, "metric": metric, "label": LABELS[metric][0],
                          "unit": LABELS[metric][1], "scope": country or "Site-wide",
                          "current": current, "previous": previous, "baseline": baseline,
                          "change_percent": (current / baseline - 1) * 100 if baseline else None,
                          "question": question})
        finally:
            tools.con.close()
    destination = ROOT / "ui_preview/hybrid/overview.json"
    destination.write_text(json.dumps({"week": "Nov 2–8, 2026", "cases": cases},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {destination} ({len(cases)} aggregate previews)")


if __name__ == "__main__":
    build()
