"""Build the base dataset, every case snapshot, and the gold outputs.

    py scripts/build_cases.py              # everything (base + all snapshots + gold + validation)
    py scripts/build_cases.py --only C02   # one case
    py scripts/build_cases.py --plain      # snapshots as plain .csv instead of .csv.gz

Inputs
    config/cases_train.yaml / cases_test.yaml   case definitions, one file per split

Outputs
    data/base/*.csv                        clean baseline (no injection), for inspection only
    data/snapshots/<snapshot_id>/*.csv.gz  what the agent sees for that case
    data/packed/                           compact committed copy: gzipped base + per-snapshot deltas (see delta.py)
    gold/<split>/cases/<case_id>.yaml/.md  gold output per case (SQL + SQL results + expected answer)
    gold/<split>/gold_cases.jsonl          gold records of that split (for the evaluator)
    gold/<split>/cases_public.jsonl        case_id / snapshot_id / question only (safe to give the agent)
    gold/<split>/summary.md                one-line-per-case overview
    gold/<split>/validation_report.md      self-checks (anomaly flag, driver rank, base cleanliness ...)
    gold/split.md                          which case ids are train / test
    gold/base_noise_report.md              natural noise of the clean base vs the 5% rule
    (<split> = train | test)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
from load_snapshot import connect, write_snapshot  # noqa: E402

ROOT = synth.ROOT
CFG, DATA, GOLD = ROOT / "config", ROOT / "data", ROOT / "gold"
SPLITS = ("train", "test")
MD = yaml.safe_load((CFG / "metric_dictionary.yaml").read_text(encoding="utf-8"))
THR = float(MD["anomaly_definition"]["threshold"])
NB = int(MD["anomaly_definition"]["baseline_periods"])
WEEK = pd.Timedelta(days=7)

COUNTRY_DISPLAY = {"Brasil": "Brazil"}
DIM_LABEL = MD["dimension_labels"]


def mlabel(metric: str) -> str:
    return MD["metrics"][metric]["label"]


# ============================================================================ formatting
def _nan(v):
    return v is None or (isinstance(v, (float, np.floating)) and math.isnan(v)) or v is pd.NA


def fmt(v, f: str) -> str:
    if _nan(v):
        return "N/A"
    v = float(v)
    return {
        "money": lambda: f"${v:,.0f}", "money2": lambda: f"${v:,.2f}", "num": lambda: f"{v:,.0f}",
        "pct": lambda: f"{v * 100:+.1f}%", "share": lambda: f"{v * 100:.1f}%", "rate": lambda: f"{v * 100:.2f}%",
        "pp": lambda: f"{v * 100:+.2f}pp", "days": lambda: f"{v:.2f}", "dec2": lambda: f"{v:.2f}",
        "dec3": lambda: f"{v:.3f}", "raw": lambda: f"{v:.6g}",
    }[f]()


def value_fmt(metric: str) -> str:
    unit = MD["metrics"][metric]["unit"]
    if unit == "money":
        return "money2" if metric in ("aov", "avg_unit_price") else "money"
    return {"count": "num", "rate": "rate", "days": "days", "decimal": "dec2"}[unit]


def effect_str(v, metric: str) -> str:
    if _nan(v):
        return "N/A"
    unit = MD["metrics"][metric]["unit"]
    return {"rate": lambda: f"{v * 100:+.2f}pp", "days": lambda: f"{v:+.3f}d", "money": lambda: f"{v:+,.2f}",
            "decimal": lambda: f"{v:+.3f}"}.get(unit, lambda: f"{v:+.4f}")()


def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    return s.strip()


def sanitize(o):
    if isinstance(o, dict):
        return {str(k): sanitize(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [sanitize(v) for v in o]
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return None if math.isnan(o) else round(float(o), 6)
    if isinstance(o, (pd.Timestamp,)):
        return o.strftime("%Y-%m-%d")
    if hasattr(o, "isoformat") and not isinstance(o, str):
        return o.isoformat()
    if o is pd.NA:
        return None
    return o


def iso_week(ts) -> str:
    y, w, _ = pd.Timestamp(ts).isocalendar()
    return f"{y}-W{w:02d}"


def d(ts) -> str:
    return pd.Timestamp(ts).strftime("%Y-%m-%d")


def scope_label(filters: dict) -> str:
    if not filters:
        return "Site-wide"
    parts = []
    for k, v in filters.items():
        if k == "country":
            parts.append(COUNTRY_DISPLAY.get(v, v))
        elif k == "department":
            parts.append(f"{v} department")
        elif k == "traffic_source":
            parts.append(f"{v} channel")
        else:
            parts.append(f"{k}={v}")
    return " / ".join(parts)


# ============================================================================ SQL
def sql_lit(v) -> str:
    return "'" + str(v).replace("'", "''") + "'"


def _metric(metric, dimension=None):
    m = MD["metrics"][metric]
    g = MD["grains"][m["grain"]]
    if dimension and m.get("allowed_dimensions") and dimension not in m["allowed_dimensions"]:
        raise ValueError(f"{metric} cannot be split by {dimension}")
    return m, g


def weekly_select(metric, filters, dimension, cur) -> str:
    m, g = _metric(metric, dimension)
    t = g["time_column"]
    cols = [f"CAST(date_trunc('week', {t}) AS DATE) AS week_start"]
    if dimension:
        cols.append(f"{g['dimensions'][dimension]} AS member")
    if m["type"] == "additive":
        cols.append(f"{m['numerator']} AS value")
    else:
        cols += [f"{m['numerator']} AS num", f"{m['denominator']} AS den"]
    where = [f"{t} >= TIMESTAMP '{d(cur - NB * WEEK)}'", f"{t} < TIMESTAMP '{d(cur + WEEK)}'"]
    where += [f"{g['dimensions'][k]} = {sql_lit(v)}" for k, v in (filters or {}).items()]
    frm = g["from"].replace("\n", "\n  ")
    return ("  SELECT " + ",\n         ".join(cols) + f"\n  FROM {frm}\n  WHERE " + "\n    AND ".join(where)
            + "\n  GROUP BY ALL")


def series_sql(metric, filters, cur, cmp) -> str:
    m, _ = _metric(metric)
    val = "value" if m["type"] == "additive" else "num / NULLIF(den, 0) AS value"
    return f"""-- {metric} | scope: {json.dumps(filters or {}, ensure_ascii=False)} | current {iso_week(cur)} vs comparison {iso_week(cmp)} vs mean of {NB} prior weeks
WITH weekly AS (
{weekly_select(metric, filters, None, cur)}
), w AS (
  SELECT week_start, {val} FROM weekly
), agg AS (
  SELECT
    MAX(value) FILTER (WHERE week_start = DATE '{d(cur)}') AS current_value,
    MAX(value) FILTER (WHERE week_start = DATE '{d(cmp)}') AS comparison_value,
    AVG(value) FILTER (WHERE week_start < DATE '{d(cur)}') AS baseline_8p_mean,
    COUNT(*)  FILTER (WHERE week_start < DATE '{d(cur)}') AS baseline_periods
  FROM w
)
SELECT current_value,
       comparison_value,
       baseline_8p_mean,
       baseline_periods,
       current_value / comparison_value - 1 AS change_vs_comparison,
       current_value / baseline_8p_mean - 1 AS change_vs_baseline,
       ABS(current_value / baseline_8p_mean - 1) > {THR} AS anomaly_exists
FROM agg"""


def trend_sql(metric, filters, cur) -> str:
    m, _ = _metric(metric)
    val = "value" if m["type"] == "additive" else "num / NULLIF(den, 0) AS value"
    return f"""-- weekly trend: {metric} | scope: {json.dumps(filters or {}, ensure_ascii=False)}
WITH weekly AS (
{weekly_select(metric, filters, None, cur)}
)
SELECT week_start, {val}
FROM weekly
ORDER BY week_start"""


def breakdown_sql(metric, filters, dimension, cur, cmp) -> str:
    m, _ = _metric(metric, dimension)
    head = (f"-- {metric} by {dimension} | scope: {json.dumps(filters or {}, ensure_ascii=False)} | "
            f"{iso_week(cur)} vs {iso_week(cmp)} vs mean of {NB} prior weeks")
    if m["type"] == "additive":
        return f"""{head}
WITH weekly AS (
{weekly_select(metric, filters, dimension, cur)}
), pm AS (
  SELECT member,
         COALESCE(SUM(value) FILTER (WHERE week_start = DATE '{d(cmp)}'), 0) AS comparison_value,
         COALESCE(SUM(value) FILTER (WHERE week_start = DATE '{d(cur)}'), 0) AS current_value,
         COALESCE(SUM(value) FILTER (WHERE week_start < DATE '{d(cur)}'), 0) / {NB}.0 AS baseline_8p_mean
  FROM weekly
  GROUP BY member
)
SELECT member,
       comparison_value,
       current_value,
       current_value / NULLIF(comparison_value, 0) - 1 AS change_vs_comparison,
       baseline_8p_mean,
       current_value / NULLIF(baseline_8p_mean, 0) - 1 AS change_vs_baseline,
       current_value - baseline_8p_mean AS delta_vs_baseline,
       (current_value - baseline_8p_mean) / NULLIF(SUM(current_value - baseline_8p_mean) OVER (), 0) AS contribution_share,
       (current_value - comparison_value) / NULLIF(SUM(current_value - comparison_value) OVER (), 0) AS contribution_share_wow,
       current_value / NULLIF(SUM(current_value) OVER (), 0) AS current_share
FROM pm
ORDER BY ABS(current_value - baseline_8p_mean) DESC"""
    return f"""{head}
-- shift-share: total change = sum(rate_effect) + sum(mix_effect)
WITH weekly AS (
{weekly_select(metric, filters, dimension, cur)}
), pm AS (
  SELECT member,
         COALESCE(SUM(num) FILTER (WHERE week_start = DATE '{d(cmp)}'), 0) AS num_p,
         COALESCE(SUM(den) FILTER (WHERE week_start = DATE '{d(cmp)}'), 0) AS den_p,
         COALESCE(SUM(num) FILTER (WHERE week_start = DATE '{d(cur)}'), 0) AS num_c,
         COALESCE(SUM(den) FILTER (WHERE week_start = DATE '{d(cur)}'), 0) AS den_c,
         COALESCE(SUM(num) FILTER (WHERE week_start < DATE '{d(cur)}'), 0) / {NB}.0 AS num_b,
         COALESCE(SUM(den) FILTER (WHERE week_start < DATE '{d(cur)}'), 0) / {NB}.0 AS den_b
  FROM weekly
  GROUP BY member
), tot AS (
  SELECT SUM(num_c) AS n_c, SUM(den_c) AS d_c, SUM(num_b) AS n_b, SUM(den_b) AS d_b FROM pm
), decomp AS (
  SELECT pm.member,
         num_p / NULLIF(den_p, 0) AS comparison_rate,
         num_c / NULLIF(den_c, 0) AS current_rate,
         num_b / NULLIF(den_b, 0) AS baseline_rate,
         den_c AS current_denominator,
         den_b / tot.d_b AS baseline_weight,
         den_c / tot.d_c AS current_weight,
         COALESCE((den_c / tot.d_c) * (num_c / NULLIF(den_c, 0) - num_b / NULLIF(den_b, 0)), 0) AS rate_effect,
         COALESCE((den_c / tot.d_c - den_b / tot.d_b) * (num_b / NULLIF(den_b, 0) - tot.n_b / tot.d_b), 0) AS mix_effect
  FROM pm, tot
)
SELECT member,
       comparison_rate,
       current_rate,
       current_rate / NULLIF(comparison_rate, 0) - 1 AS change_vs_comparison,
       baseline_rate,
       current_rate / NULLIF(baseline_rate, 0) - 1 AS change_vs_baseline,
       current_denominator,
       baseline_weight,
       current_weight,
       rate_effect,
       mix_effect,
       rate_effect + mix_effect AS total_effect,
       (rate_effect + mix_effect) / NULLIF(SUM(rate_effect + mix_effect) OVER (), 0) AS effect_share
FROM decomp
ORDER BY ABS(rate_effect + mix_effect) DESC"""


# ============================================================================ query results
class Series:
    kind = "series"

    def __init__(self, con, name, metric, filters, cur, cmp, purpose=""):
        self.name, self.metric, self.filters, self.cur, self.cmp = name, metric, filters or {}, cur, cmp
        self.sql = series_sql(metric, filters, cur, cmp)
        self.row = con.execute(self.sql).df().iloc[0].to_dict()
        self.trend_sql = trend_sql(metric, filters, cur)
        self.trend = con.execute(self.trend_sql).df()
        self.purpose = purpose or (f"{scope_label(self.filters)} {mlabel(metric)}: current week vs previous week vs "
                                   f"mean of the last {NB} weeks")
        self.dimension = None

    def md(self) -> str:
        f = value_fmt(self.metric)
        r = self.row
        return ("| Metric | Previous week " + iso_week(self.cmp) + " | Current week " + iso_week(self.cur)
                + " | WoW | 8-week mean | vs 8-week mean | Anomaly (>±5%) |\n"
                "|---|---:|---:|---:|---:|---:|:---:|\n"
                f"| {mlabel(self.metric)} ({scope_label(self.filters)}) | {fmt(r['comparison_value'], f)} | "
                f"{fmt(r['current_value'], f)} | {fmt(r['change_vs_comparison'], 'pct')} | {fmt(r['baseline_8p_mean'], f)} | "
                f"{fmt(r['change_vs_baseline'], 'pct')} | {'Yes' if r['anomaly_exists'] else 'No'} |")

    def trend_md(self) -> str:
        f = value_fmt(self.metric)
        lines = ["| Week | Monday | " + mlabel(self.metric) + " | Role |", "|---|---|---:|---|"]
        for _, r in self.trend.iterrows():
            ws = pd.Timestamp(r.week_start)
            tag = "current" if ws == self.cur else ("previous" if ws == self.cmp else "baseline")
            lines.append(f"| {iso_week(ws)} | {d(ws)} | {fmt(r.value, f)} | {tag} |")
        return "\n".join(lines)


class Breakdown:
    kind = "breakdown"

    def __init__(self, con, name, metric, filters, dimension, cur, cmp, purpose="", style="contribution"):
        self.name, self.metric, self.filters, self.dimension, self.cur, self.cmp = name, metric, filters or {}, dimension, cur, cmp
        self.style = style
        self.sql = breakdown_sql(metric, filters, dimension, cur, cmp)
        self.df = con.execute(self.sql).df()
        self.df["member"] = self.df["member"].astype(str)
        self.rows = {r["member"]: r for r in self.df.to_dict("records")}
        self.additive = MD["metrics"][metric]["type"] == "additive"
        self.purpose = purpose or (f"{scope_label(self.filters)} {mlabel(metric)} by "
                                   f"{DIM_LABEL.get(dimension, dimension)}")
        df = self.df
        if self.additive:
            tot_delta = (df.current_value - df.baseline_8p_mean).sum()
            sign = np.sign(tot_delta)
            same = df[np.sign(df.current_value - df.baseline_8p_mean) == sign]
            top = same.iloc[0] if len(same) else df.iloc[0]
            self.summary = {"total_current": df.current_value.sum(), "total_comparison": df.comparison_value.sum(),
                            "total_baseline": df.baseline_8p_mean.sum(), "total_delta": tot_delta,
                            "top_member": top.member, "top_share": top.contribution_share,
                            "rest_share": 1 - top.contribution_share}
        else:
            tot = df.total_effect.sum()
            sign = np.sign(tot)
            same = df[np.sign(df.total_effect) == sign]
            top = same.iloc[0] if len(same) else df.iloc[0]
            self.summary = {"total_effect": tot, "rate_sum": df.rate_effect.sum(), "mix_sum": df.mix_effect.sum(),
                            "rate_share": df.rate_effect.sum() / tot if tot else np.nan,
                            "mix_share": df.mix_effect.sum() / tot if tot else np.nan,
                            "top_member": top.member, "top_share": top.effect_share,
                            "rest_share": 1 - top.effect_share}

    def md(self, max_rows: int = 12) -> str:
        f = value_fmt(self.metric)
        dl = DIM_LABEL.get(self.dimension, self.dimension)
        df = self.df.head(max_rows)
        w44, w45 = iso_week(self.cmp), iso_week(self.cur)
        if self.additive:
            share_style = self.style == "share"
            last = "Share (mean → current)" if share_style else "Contribution share (vs mean)"
            lines = [f"| {dl} | Previous week {w44} | Current week {w45} | WoW | 8-week mean | vs 8-week mean | {last} |",
                     "|---|---:|---:|---:|---:|---:|---:|"]
            tb_all = self.df.baseline_8p_mean.sum()
            for r in df.itertuples():
                tail = (f"{fmt(r.baseline_8p_mean / tb_all, 'share')} → {fmt(r.current_share, 'share')}" if share_style
                        else fmt(r.contribution_share, "share"))
                lines.append(f"| {r.member} | {fmt(r.comparison_value, f)} | {fmt(r.current_value, f)} | "
                             f"{fmt(r.change_vs_comparison, 'pct')} | {fmt(r.baseline_8p_mean, f)} | "
                             f"{fmt(r.change_vs_baseline, 'pct')} | {tail} |")
            s = self.summary
            tc, tb, tp = s["total_current"], s["total_baseline"], s["total_comparison"]
            lines.append(f"| **Total** | {fmt(tp, f)} | {fmt(tc, f)} | {fmt(tc / tp - 1 if tp else np.nan, 'pct')} | "
                         f"{fmt(tb, f)} | {fmt(tc / tb - 1 if tb else np.nan, 'pct')} | 100.0% |")
        else:
            lines = [f"| {dl} | Previous week {w44} | Current week {w45} | WoW | 8-week mean | vs 8-week mean | "
                     f"Denominator share (mean → current) | Rate effect | Mix effect | Contribution share |",
                     "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for r in df.itertuples():
                lines.append(f"| {r.member} | {fmt(r.comparison_rate, f)} | {fmt(r.current_rate, f)} | "
                             f"{fmt(r.change_vs_comparison, 'pct')} | {fmt(r.baseline_rate, f)} | "
                             f"{fmt(r.change_vs_baseline, 'pct')} | {fmt(r.baseline_weight, 'share')} → {fmt(r.current_weight, 'share')} | "
                             f"{effect_str(r.rate_effect, self.metric)} | {effect_str(r.mix_effect, self.metric)} | "
                             f"{fmt(r.effect_share, 'share')} |")
            s = self.summary
            lines.append(f"| **Total** |  |  |  |  |  |  | {effect_str(s['rate_sum'], self.metric)} | "
                         f"{effect_str(s['mix_sum'], self.metric)} | 100.0% |")
        if len(self.df) > max_rows:
            lines.append(f"| … ({len(self.df) - max_rows} more rows omitted) |" + " |" * (len(lines[1].split("|")) - 3))
        return "\n".join(lines)


def run_query(con, q, cur, cmp):
    qcur = pd.Timestamp(q.get("current_week", cur))
    qcmp = qcur - WEEK if "current_week" in q else cmp
    if q["kind"] == "series":
        return Series(con, q["name"], q["metric"], q.get("filters"), qcur, qcmp, q.get("purpose", ""))
    return Breakdown(con, q["name"], q["metric"], q.get("filters"), q["dimension"], qcur, qcmp, q.get("purpose", ""),
                     q.get("table_style", "contribution"))


# ============================================================================ templating
PH = re.compile(r"\{(\w+)(?:\[([^\]]+)\])?\.(\w+)(?::(\w+))?\}")


def render(tpl: str, ctx: dict) -> str:
    def rep(m):
        src, member, field, f = m.groups()
        obj = ctx[src]
        if member is not None:
            if member not in obj.rows:
                raise KeyError(f"member '{member}' not in query '{src}' ({list(obj.rows)[:8]}...)")
            row = obj.rows[member]
        else:
            row = obj.row if isinstance(obj, Series) else obj.summary
        return fmt(row[field], f or "raw")
    return clean_text(PH.sub(rep, tpl))


# ============================================================================ gold logic
def main_driver(spec, ctx):
    if not spec:
        return None
    if spec.get("type") == "decomposition":
        comps = {}
        for comp, qn in spec["components"].items():
            r = ctx[qn].row
            comps[comp] = {"current_value": r["current_value"], "baseline_8p_mean": r["baseline_8p_mean"],
                           "comparison_value": r["comparison_value"], "change_vs_baseline": r["change_vs_baseline"],
                           "log_change_vs_baseline": math.log(1 + r["change_vs_baseline"])}
        top = max(comps, key=lambda k: abs(comps[k]["log_change_vs_baseline"]))
        return {"type": "decomposition", "dimension": "revenue_decomposition", "value": spec["value"],
                "identity": MD["attribution"]["revenue_identity"], "components": comps, "top_component": top,
                "is_top": top == spec["value"], "explanation": spec.get("explanation", "")}
    q = ctx[spec["query"]]
    r = q.rows[spec["value"]]
    out = {"dimension": q.dimension, "value": spec["value"], "metric": q.metric, "evidence_query": q.name}
    if q.additive:
        out.update({k: r[k] for k in ["comparison_value", "current_value", "baseline_8p_mean", "change_vs_comparison",
                                      "change_vs_baseline", "contribution_share", "contribution_share_wow"]})
        out["share"] = r["contribution_share"]
    else:
        out.update({k: r[k] for k in ["comparison_rate", "current_rate", "baseline_rate", "change_vs_comparison",
                                      "change_vs_baseline", "rate_effect", "mix_effect", "effect_share",
                                      "baseline_weight", "current_weight"]})
        out["share"] = r["effect_share"]
        out["effect_type"] = spec.get("effect", "rate")
    out["is_top"] = q.summary["top_member"] == spec["value"]
    out["explanation"] = spec.get("explanation", "")
    return out


def eval_hypothesis(h, ctx):
    if not h:
        return None
    q = ctx[h["query"]]
    sign = -1 if h.get("claim") == "down" else 1
    if h["type"] in ("member_change", "series_change"):
        r = q.rows[h["value"]] if h["type"] == "member_change" else q.row
        ch = r["change_vs_baseline"]
        supported = sign * ch > THR
        label = h.get("value", scope_label(q.filters))
        ev = (f"{label} {mlabel(q.metric)}: {fmt(ch, 'pct')} vs the 8-week mean, "
              f"{fmt(r['change_vs_comparison'], 'pct')} WoW (threshold ±{THR:.0%})")
    elif h["type"] == "member_is_driver":
        r = q.rows[h["value"]]
        share = r["contribution_share"] if q.additive else r["effect_share"]
        top, top_share = q.summary["top_member"], q.summary["top_share"]
        supported = top == h["value"] and (share or 0) >= 0.5
        ev = (f"{h['value']} explains {fmt(share, 'share')} of the change in {mlabel(q.metric)} vs the 8-week mean "
              f"(split by {DIM_LABEL.get(q.dimension, q.dimension)}); the top contributor is {top} "
              f"({fmt(top_share, 'share')}). A member is treated as the driver only if it is the top contributor "
              f"and explains >= 50%.")
    elif h["type"] == "any_member_rate_change":
        moved = []
        parts = []
        for m, r in q.rows.items():
            if (r["current_weight"] or 0) < 0.05:
                continue
            rel = r["current_rate"] / r["baseline_rate"] - 1
            parts.append(f"{m} {fmt(rel, 'pct')}")
            if sign * rel > THR:
                moved.append(m)
        supported = bool(moved)
        ev = (f"Change of each {DIM_LABEL.get(q.dimension, q.dimension)}'s own {mlabel(q.metric)} vs the 8-week mean: "
              + ", ".join(parts))
    else:
        raise ValueError(h["type"])
    verdict = "supported" if supported else "rejected"
    return {"hypothesis": h["text"], "verdict": verdict, "evidence": ev,
            "expected_verdict": h.get("expected_verdict"), "evidence_query": q.name}


def decomposition_md(head: Series, ctx, comps: dict) -> str:
    lines = [f"| Metric | Previous week {iso_week(head.cmp)} | Current week {iso_week(head.cur)} | WoW | 8-week mean | "
             f"vs 8-week mean |",
             "|---|---:|---:|---:|---:|---:|"]
    rows = [(head.metric, head.row)] + [(ctx[q].metric, ctx[q].row) for q in ["aov_series"] + list(comps.values())
                                        if q in ctx]
    seen = set()
    for metric, r in rows:
        if metric in seen:
            continue
        seen.add(metric)
        f = value_fmt(metric)
        lines.append(f"| {mlabel(metric)} | {fmt(r['comparison_value'], f)} | {fmt(r['current_value'], f)} | "
                     f"{fmt(r['change_vs_comparison'], 'pct')} | {fmt(r['baseline_8p_mean'], f)} | {fmt(r['change_vs_baseline'], 'pct')} |")
    return "\n".join(lines)


def table_title(obj) -> str:
    lbl = mlabel(obj.metric)
    if isinstance(obj, Breakdown):
        return (f"{scope_label(obj.filters)} {lbl} by {DIM_LABEL.get(obj.dimension, obj.dimension)} "
                f"(current week vs previous week vs 8-week mean)")
    return f"{scope_label(obj.filters)} {lbl} weekly trend"


def build_case(case, con, base_con, defaults):
    cur = pd.Timestamp(defaults["current_week"])
    cmp = pd.Timestamp(defaults["comparison_week"])
    gs = case["gold_spec"]
    head = Series(con, "headline", gs["metric"], gs.get("filters"), cur, cmp)
    ctx = {"headline": head}
    for q in case.get("queries", []):
        ctx[q["name"]] = run_query(con, q, cur, cmp)
    r = head.row
    drv = main_driver(gs.get("main_driver"), ctx)
    hyp = eval_hypothesis(gs.get("hypothesis"), ctx)
    conclusion = render(case["conclusion"], ctx)

    tables = []
    for t in case.get("answer_tables", []):
        if t == "trend":
            tables.append((table_title(head), head.trend_md()))
        elif t == "decomposition":
            tables.append((f"{scope_label(head.filters)} {head.metric} decomposition "
                           f"(revenue = orders × units per order × average unit price)",
                           decomposition_md(head, ctx, gs["main_driver"]["components"])))
        else:
            tables.append((table_title(ctx[t]), ctx[t].md()))
    detail = "\n\n".join([f"**{scope_label(head.filters)} {mlabel(head.metric)} overview**\n\n{head.md()}"]
                         + [f"**{tt}**\n\n{tb}" for tt, tb in tables])
    expected_output = f"Conclusion: {conclusion}\n\nDetailed data:\n\n{detail}"

    ch = r["change_vs_baseline"]
    unit = MD["metrics"][gs["metric"]]["unit"]
    tol = {"relative": 0.01} if unit in ("money", "count") else {"absolute": 0.005 if unit == "rate" else 0.02}
    gold = {
        "anomaly_exists": bool(r["anomaly_exists"]),
        "metric": gs["metric"],
        "metric_label": mlabel(gs["metric"]),
        "scope": gs.get("filters") or "all",
        "granularity": "week",
        "current_period": "last_week",
        "current_period_range": f"{iso_week(cur)} ({d(cur)} ~ {d(cur + WEEK - pd.Timedelta(days=1))})",
        "comparison_period": "previous_week",
        "comparison_period_range": f"{iso_week(cmp)} ({d(cmp)} ~ {d(cmp + WEEK - pd.Timedelta(days=1))})",
        "baseline_period_range": f"{iso_week(cur - NB * WEEK)} ~ {iso_week(cur - WEEK)} ({NB} weeks)",
        "current_period_value": r["current_value"],
        "comparison_period_value": r["comparison_value"],
        "baseline_8p_mean": r["baseline_8p_mean"],
        "change_vs_comparison": r["change_vs_comparison"],
        "change_vs_baseline": ch,
        "anomaly_threshold": THR,
        "direction": "up" if ch > 0 else "down",
        "expected_values": {"previous": r["comparison_value"], "current": r["current_value"],
                            "baseline_8p_mean": r["baseline_8p_mean"], "tolerance": tol,
                            "change_tolerance_abs": 0.01},
        "root_cause_type": gs["root_cause_type"],
        "main_driver": drv,
        "hypothesis_check": hyp,
        "calendar_event": gs.get("calendar_event"),
        "required_evidence": gs.get("required_evidence", []),
        "uncertainty": gs.get("uncertainty"),
    }
    sqls = [{"name": "headline", "purpose": head.purpose, "query": head.sql, "result_md": head.md(),
             "result": head.row},
            {"name": "headline_trend", "purpose": "Weekly trend over the last 9 weeks", "query": head.trend_sql,
             "result_md": head.trend_md(), "result": head.trend.to_dict("records")}]
    for q in case.get("queries", []):
        o = ctx[q["name"]]
        sqls.append({"name": o.name, "purpose": o.purpose, "metric": o.metric, "dimension": o.dimension,
                     "filters": o.filters, "query": o.sql, "result_md": o.md(),
                     "result": o.row if isinstance(o, Series) else o.df.to_dict("records")})

    # ---------------- validation
    checks = []
    exp = gs["expected_anomaly"]
    checks.append(("anomaly flag matches expectation", bool(r["anomaly_exists"]) == exp,
                   f"change_vs_baseline={fmt(ch, 'pct')} expected_anomaly={exp}"))
    margin = abs(abs(ch) - THR)
    checks.append(("distance from 5% threshold >= 1.5pp", margin >= 0.015, f"margin={margin * 100:.2f}pp"))
    bh = Series(base_con, "base", gs["metric"], gs.get("filters"), cur, cmp).row
    checks.append(("clean base is NOT anomalous for this headline", not bool(bh["anomaly_exists"]),
                   f"base change_vs_baseline={fmt(bh['change_vs_baseline'], 'pct')}"))
    if drv:
        checks.append(("expected driver is the top contributor", bool(drv["is_top"]),
                       f"top={drv.get('top_component') or ctx[gs['main_driver']['query']].summary['top_member']}"))
        if drv.get("type") != "decomposition":
            checks.append(("driver explains >= 50% of the change", (drv["share"] or 0) >= 0.5,
                           f"share={fmt(drv['share'], 'share')}"))
            if drv.get("effect_type") == "mix":
                ms = ctx[gs["main_driver"]["query"]].summary["mix_share"]
                checks.append(("change is mix-driven (mix_share >= 60%)", ms >= 0.6, f"mix_share={fmt(ms, 'share')}"))
    if drv and gs["main_driver"].get("min_share"):
        checks.append((f"driver share >= {gs['main_driver']['min_share']:.0%}",
                       (drv["share"] or 0) >= gs["main_driver"]["min_share"], f"share={fmt(drv['share'], 'share')}"))
    for c in gs.get("claims", []):
        obj = ctx[c["query"]]
        row = obj.rows[c["member"]] if "member" in c else (obj.row if isinstance(obj, Series) else obj.summary)
        v = float(row[c["field"]])
        ok = {"abs_lt": abs(v) < c["value"], "lt": v < c["value"], "gt": v > c["value"]}[c["op"]]
        where = f"{c['query']}" + (f"[{c['member']}]" if "member" in c else "")
        checks.append((f"claim: {where}.{c['field']} {c['op']} {c['value']}", ok, f"value={v:.4f}"))
    for nc in gs.get("not_concentrated", []):
        s = ctx[nc["query"]].summary
        checks.append((f"not concentrated in one {ctx[nc['query']].dimension}", abs(s["top_share"]) < nc["max_share"],
                       f"top={s['top_member']} share={fmt(s['top_share'], 'share')}"))
    if hyp:
        checks.append(("hypothesis verdict matches expectation", hyp["verdict"] == hyp["expected_verdict"],
                       f"verdict={hyp['verdict']}"))
    validation = [{"check": c, "passed": bool(p), "detail": dt} for c, p, dt in checks]

    record = {"case_id": case["case_id"], "snapshot_id": case["snapshot_id"], "split": case["split"],
              "anomaly_type": gs["root_cause_type"], "question": case["question"], "gold": gold, "expected_output": expected_output,
              "sql": sqls, "injections_hidden": case.get("injections", []), "validation": validation}
    return sanitize(record)


# ============================================================================ writers
class LitDumper(yaml.SafeDumper):
    pass


def _str_rep(dumper, s):
    if "\n" in s:
        s = "\n".join(line.rstrip() for line in s.split("\n"))
        return dumper.represent_scalar("tag:yaml.org,2002:str", s, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", s)


LitDumper.add_representer(str, _str_rep)


def ydump(o) -> str:
    return yaml.dump(o, Dumper=LitDumper, allow_unicode=True, sort_keys=False, width=140)


def case_md(rec) -> str:
    g = rec["gold"]
    out = [f"# {rec['case_id']} · {rec['snapshot_id']} · {rec['split']}", "", f"**Question:** {rec['question']}",
           "", "## Gold labels", "",
           "| Field | Value |", "|---|---|",
           f"| anomaly_exists | {g['anomaly_exists']} |", f"| metric | {g['metric']} |",
           f"| scope | {json.dumps(g['scope'], ensure_ascii=False)} |",
           f"| comparison_period → current_period | {g['comparison_period_range']} → {g['current_period_range']} |",
           f"| comparison_period_value | {g['comparison_period_value']} |",
           f"| current_period_value | {g['current_period_value']} |",
           f"| baseline_8p_mean | {g['baseline_8p_mean']} |",
           f"| change_vs_comparison | {fmt(g['change_vs_comparison'], 'pct')} |",
           f"| change_vs_baseline | {fmt(g['change_vs_baseline'], 'pct')} |",
           f"| root_cause_type | {g['root_cause_type']} |"]
    if g.get("main_driver"):
        md_ = g["main_driver"]
        out.append(f"| main_driver | {md_['dimension']} = {md_['value']} |")
    if g.get("hypothesis_check"):
        h = g["hypothesis_check"]
        out.append(f"| hypothesis_check | {h['hypothesis']} → **{h['verdict']}** |")
    out += ["", "## Expected output", "", rec["expected_output"], "", "## SQL & results", ""]
    for s in rec["sql"]:
        out += [f"### {s['name']}", "", s.get("purpose", ""), "", "```sql", s["query"], "```", "", s["result_md"], ""]
    out += ["## Validation", "", "| check | passed | detail |", "|---|:---:|---|"]
    out += [f"| {v['check']} | {'✅' if v['passed'] else '❌'} | {v['detail']} |" for v in rec["validation"]]
    return "\n".join(out) + "\n"


NOISE_PAIRS = [
    ("revenue", None), ("revenue", "country"), ("revenue", "traffic_source"), ("revenue", "department"),
    ("revenue", "category"), ("orders", None), ("orders", "country"), ("orders", "traffic_source"),
    ("aov", None), ("aov", "country"), ("return_rate", None), ("return_rate", "country"), ("return_rate", "category"),
    ("cancel_rate", None), ("cancel_rate", "country"), ("avg_ship_days", None), ("avg_ship_days", "distribution_center"),
    ("sessions", None), ("sessions", "country"), ("sessions", "session_source"), ("conversion_rate", None),
    ("conversion_rate", "country"), ("conversion_rate", "session_source"), ("conversion_rate", "browser"),
]


def noise_report(base_con, cur, cmp) -> str:
    lines = ["# Base noise report (clean base, no injection)", "",
             f"Change of the current week {iso_week(cur)} vs its 8-week mean (anomaly threshold ±{THR:.0%}). "
             "\"Large member\" = current-week share >= 3%.",
             "Small members (e.g. Poland, Belgium, small categories) have small samples; single-week moves above 5% are "
             "normal noise for them, so attribution should rely on contribution shares.", "",
             "| Metric | Dimension | Max deviation among large members | Large members beyond 5% | Small members beyond 5% |",
             "|---|---|---:|---|---:|"]
    for metric, dim in NOISE_PAIRS:
        if dim is None:
            r = Series(base_con, "n", metric, {}, cur, cmp).row
            flag = "⚠️" if r["anomaly_exists"] else ""
            lines.append(f"| {metric} | (site-wide) | {fmt(r['change_vs_baseline'], 'pct')} {flag} | | |")
            continue
        b = Breakdown(base_con, "n", metric, {}, dim, cur, cmp)
        df = b.df
        share = df.current_share if b.additive else df.current_weight
        big = df[share >= 0.03]
        small = df[share < 0.03]
        mx = big.change_vs_baseline.abs().max() if len(big) else np.nan
        big_flag = [f"{m} {fmt(c, 'pct')}" for m, c in zip(big.member, big.change_vs_baseline) if abs(c) > THR]
        n_small = int((small.change_vs_baseline.abs() > THR).sum())
        lines.append(f"| {metric} | {dim} | {fmt(mx, 'share')} | {', '.join(big_flag) or '—'} | {n_small} / {len(small)} |")
    return "\n".join(lines) + "\n"


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="case ids to build")
    ap.add_argument("--plain", action="store_true", help="write snapshots as plain .csv")
    ap.add_argument("--skip-base-write", action="store_true")
    ap.add_argument("--no-pack", action="store_true", help="do not refresh data/packed (base + deltas) after the build")
    a = ap.parse_args()

    # case definitions live in one file per split; each case's `split` must match its file
    all_cases, defaults = [], None
    for sp in SPLITS:
        cfg = yaml.safe_load((CFG / f"cases_{sp}.yaml").read_text(encoding="utf-8"))
        assert defaults is None or cfg["defaults"] == defaults, f"cases_{sp}.yaml: defaults differ"
        defaults = cfg["defaults"]
        for c in cfg["cases"]:
            assert c.get("split") == sp, f"{c['case_id']}: split={c.get('split')!r} but defined in cases_{sp}.yaml"
        all_cases += cfg["cases"]
    all_cases.sort(key=lambda c: int(re.sub(r"\D", "", c["case_id"])))
    ids = [c["case_id"] for c in all_cases]
    assert len(ids) == len(set(ids)), "duplicate case ids across split files"
    cur, cmp = pd.Timestamp(defaults["current_week"]), pd.Timestamp(defaults["comparison_week"])
    # every anomaly type needs >= 5 cases
    by_type = {}
    for c in all_cases:
        by_type.setdefault(c["gold_spec"]["root_cause_type"], []).append(c["case_id"])
    short = {t: ids for t, ids in by_type.items() if len(ids) < 5}
    assert not short, f"anomaly types with fewer than 5 cases: {short}"
    cases = [c for c in all_cases if not a.only or c["case_id"] in a.only]

    t0 = time.time()
    base = synth.generate_base()
    print(f"[base] generated in {time.time() - t0:.1f}s")
    base_dir = DATA / "base"
    if not a.skip_base_write or not (base_dir / "events.csv").exists():
        write_snapshot(base.export_tables(), base_dir, gzip=False)
    base_con = connect(base_dir)
    for sp in SPLITS:
        (GOLD / sp / "cases").mkdir(parents=True, exist_ok=True)
    (GOLD / "base_noise_report.md").write_text(noise_report(base_con, cur, cmp), encoding="utf-8")

    records = []
    for i, case in enumerate(cases, start=1):
        t1 = time.time()
        seed = synth.SEED + int(re.sub(r"\D", "", case["case_id"]) or i)
        snap = synth.apply_injections(base, case.get("injections") or [], seed)
        sdir = DATA / "snapshots" / case["snapshot_id"]
        write_snapshot(snap.export_tables(), sdir, gzip=not a.plain)
        con = connect(sdir)
        rec = build_case(case, con, base_con, defaults)
        con.close()
        cdir = GOLD / case["split"] / "cases"
        (cdir / f"{case['case_id']}.yaml").write_text(ydump(rec), encoding="utf-8")
        (cdir / f"{case['case_id']}.md").write_text(case_md(rec), encoding="utf-8")
        records.append(rec)
        ok = all(v["passed"] for v in rec["validation"])
        g = rec["gold"]
        print(f"[{case['case_id']}] {'OK ' if ok else 'FAIL'} anomaly={g['anomaly_exists']!s:5} "
              f"vs8={fmt(g['change_vs_baseline'], 'pct'):>7} wow={fmt(g['change_vs_comparison'], 'pct'):>7} "
              f"driver={(g['main_driver'] or {}).get('value')} ({time.time() - t1:.1f}s)")
        for v in rec["validation"]:
            if not v["passed"]:
                print(f"      ✗ {v['check']}: {v['detail']}")

    if not a.only:
        # remove outputs of cases that no longer exist
        keep_snaps = {c["snapshot_id"] for c in all_cases}
        for p in (DATA / "snapshots").iterdir():
            if p.is_dir() and p.name not in keep_snaps:
                shutil.rmtree(p)
        for sp in SPLITS:
            keep_ids = {c["case_id"] for c in all_cases if c["split"] == sp}
            for p in (GOLD / sp / "cases").iterdir():
                if p.stem not in keep_ids:
                    p.unlink()
        # outputs of the old combined layout (train and test mixed in one place)
        if (GOLD / "cases").is_dir():
            shutil.rmtree(GOLD / "cases")
        for name in ("gold_cases.jsonl", "cases_public.jsonl", "summary.md", "validation_report.md"):
            (GOLD / name).unlink(missing_ok=True)

        def dump_jsonl(path, rows):
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                for row in rows:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")

        public = lambda rec: {"case_id": rec["case_id"], "snapshot_id": rec["snapshot_id"], "split": rec["split"],
                              "question": rec["question"]}
        for sp in SPLITS:
            dump_jsonl(GOLD / sp / "gold_cases.jsonl", [r for r in records if r["split"] == sp])
            dump_jsonl(GOLD / sp / "cases_public.jsonl", [public(r) for r in records if r["split"] == sp])

        types = sorted({r["anomaly_type"] for r in records}, key=lambda t: [r["anomaly_type"] for r in records].index(t))
        split_md = ["# Train / test split", "",
                    f"Stratified by anomaly type (root_cause_type): {len(records)} cases, "
                    f"{sum(r['split'] == 'train' for r in records)} train / {sum(r['split'] == 'test' for r in records)} test "
                    f"({sum(r['split'] == 'test' for r in records) / len(records):.1%} test).", "",
                    "| anomaly type | cases | train | test |", "|---|---:|---|---|"]
        for t in types:
            rs = [r for r in records if r["anomaly_type"] == t]
            split_md.append(f"| {t} | {len(rs)} | {', '.join(r['case_id'] for r in rs if r['split'] == 'train')} | "
                            f"{', '.join(r['case_id'] for r in rs if r['split'] == 'test')} |")
        (GOLD / "split.md").write_text("\n".join(split_md) + "\n", encoding="utf-8")

        for sp in SPLITS:
            summ = [f"# Gold cases summary ({sp})", "",
                    "| case | question | anomaly | metric | scope | WoW | vs 8-week mean | root_cause_type | main_driver | hypothesis |",
                    "|---|---|:---:|---|---|---:|---:|---|---|---|"]
            val = [f"# Validation report ({sp})", ""]
            for rec in (r for r in records if r["split"] == sp):
                g = rec["gold"]
                drv = g["main_driver"]
                hyp = g["hypothesis_check"]
                summ.append(f"| {rec['case_id']} | {rec['question']} | {g['anomaly_exists']} | {g['metric']} | "
                            f"{scope_label(g['scope'] if isinstance(g['scope'], dict) else {})} | {fmt(g['change_vs_comparison'], 'pct')} | "
                            f"{fmt(g['change_vs_baseline'], 'pct')} | {g['root_cause_type']} | "
                            f"{(drv['dimension'] + ' = ' + str(drv['value'])) if drv else '—'} | "
                            f"{(hyp['hypothesis'] + ' → ' + hyp['verdict']) if hyp else '—'} |")
                val += [f"## {rec['case_id']}", "", "| check | passed | detail |", "|---|:---:|---|"]
                val += [f"| {v['check']} | {'✅' if v['passed'] else '❌'} | {v['detail']} |" for v in rec["validation"]]
                val.append("")
            (GOLD / sp / "summary.md").write_text("\n".join(summ) + "\n", encoding="utf-8")
            (GOLD / sp / "validation_report.md").write_text("\n".join(val), encoding="utf-8")
    n_fail = sum(not all(v["passed"] for v in r["validation"]) for r in records)
    print(f"done in {time.time() - t0:.1f}s; cases={len(records)} failed={n_fail}")
    if not a.no_pack:
        # keep the committed compact copy (data/packed: base + per-snapshot deltas) in sync with the snapshots
        import delta
        delta.pack(only=None if not a.only else [c["snapshot_id"] for c in cases])
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
