"""Minimal ReAct investigator, adapted from Week 7 cells 3, 7 and 9.

One ADK Agent, local Python tools, course LiteLLM/Portkey, one in-memory Session.
The solving path never reads gold answers or injection configs.
"""
from __future__ import annotations

import argparse
import asyncio
from importlib.metadata import version
import json
import logging
import math
from pathlib import Path
import time
from uuid import uuid4

from dotenv import dotenv_values
import yaml

from agent_tools import BudgetExceeded, MAX_TOOL_CALLS, QueryTools
from reporting import bind_headline_values, check_report, explanation_errors, render_report, report_facts

ROOT = Path(__file__).resolve().parent
MODEL = "@30875-fall26-openai/gpt-5-nano"
INSTRUCTION = """You are the sole e-commerce metric anomaly investigator.
Use get_schema first, including its glossary and SQL grain templates. Then use a
ReAct loop: query once, inspect the actual result/error, decide the next step.
Use aggregate SQL, fix errors, and stay within 15 total tool calls. Never invent data.
First check the headline against the anomaly threshold. When anomaly_exists=true,
investigate a relevant dimension, identify its main contributor and verify the
mechanism. When anomaly_exists=false, return root_cause_type="no_anomaly" and
main_driver=null; ordinary fluctuations do not require an anomaly cause or driver.
Use no_anomaly_calendar_effect only if the documented calendar explains the
comparison; main_driver remains null. In either branch, still query and test any
explicit user hypothesis. No overall anomaly does not by itself settle that
hypothesis, and it does not make an explicit hypothesis not_applicable. If needed
evidence is still pending and calls remain, continue investigating.
The original question fixes the target metric and overall population throughout
all revisions. Channel/session queries supply mechanism evidence only; they do
not change the target metric or narrow the headline population to the driver.
Follow the dictionary and fixed calendar below, not today's date. Detect an anomaly
using abs(current / mean_of_8_previous_weekly_values - 1) > 5%; WoW is descriptive.
Use get_schema.periods as half-open SQL ranges: timestamp >= start AND timestamp
< end_exclusive. Calendar end dates are inclusive; end_exclusive is the following
midnight. The baseline upper bound equals the current period's start.
Revenue excludes Cancelled items and includes Returned items. Compute the baseline
from eight TOTAL weekly values for the requested scope, not week-by-channel rows.
Return headline columns current_value, comparison_value, baseline_8p_mean. Separate
queries for those numbers are fine. For additive attribution, compare each member
with its eight-week baseline and calculate its share of the total baseline delta.
For revenue by channel, copy get_schema.revenue_attribution_query_template verbatim
and replace ONLY its country placeholder using the glossary. Do not add columns
or rewrite its CTEs. It returns headline totals and all channel deltas in one query.
Rank by revenue_delta = current_revenue - baseline_revenue, never by
current revenue size. For an increase choose the largest positive revenue_delta;
for a decline choose the most negative. Keep all channels in the query result,
including traffic_source, current_revenue, comparison_revenue, baseline_revenue,
revenue_delta, contribution_share. Distinguish baseline deltas from WoW changes.
Before claiming a channel traffic spike/drop, call get_sessions(country) to verify
the driver's sessions and conversion. Code executes the validated template with
bound parameters. Do not write session SQL in run_sql or substitute orders/items
for sessions. get_sessions returns all channels by week for the requested country.
Conversion = purchase_sessions / sessions, not sessions / sessions. Query current,
previous and baseline together when practical. All baseline weeks exist in the data.
Return session evidence columns sessions, purchase_sessions, conversion_rate.
Keep session_source and week_start in session rows; country totals alone cannot
verify a channel cause. Map the selected acquisition channel using
glossary.channels.mapping and inspect its current and comparison weeks. Report
its session counts and conversion rates, and evaluate the user's named channel
separately. Use existing query results instead of repeating correct queries.
The cause mix_shift means a RATIO changed because denominator weights changed while
member rates stayed stable; a growing revenue channel alone is not mix_shift.
Only test a candidate cause explicitly proposed in the ORIGINAL QUESTION. A
general question asking why a metric changed does not propose a hypothesis.
A question asking whether a named channel or entity has a problem IS an explicit
user hypothesis. Keep and test that concern even when the overall metric is not
anomalous. Test the named member's own change against its baseline; being a
smaller contributor than another member does not settle whether it has a problem.
If no explicit user hypothesis is present, return hypothesis_check with
hypothesis="", verdict="not_applicable", evidence="". Never invent a user hypothesis
from your discovered root cause. Otherwise quote the user's exact hypothesis in
hypothesis_check.hypothesis and mark it supported or rejected using the evidence.
Do not infer unobserved campaigns or product defects. State uncertainty if needed.
Return only one JSON object with: conclusion (short English explanation), metric
(exact metric dictionary key), anomaly_exists (boolean), root_cause_type,
main_driver ({dimension, value}, or null; use dictionary dimension identifiers),
hypothesis_check ({hypothesis, verdict, evidence}), uncertainty (string).
Write qualitative prose only in conclusion, hypothesis_check.evidence and
uncertainty: no numerals, amounts, currency symbols or percentages. Code binds the
three overall headline values from query results and fills the report facts with
units; do not put those numeric fields in your JSON or repeat numbers in prose.
Code also generates all calendar and channel-contribution statements. Do not
mention calendar/holiday effects, contribution shares, dominance, largest/smallest
contributors or contribution rankings in prose. Describe the observed mechanism
and test the user's hypothesis qualitatively; code supplies those checked facts.
root_cause_type must be one of: category_return_spike, channel_traffic_spike,
channel_traffic_drop, funnel_conversion_drop, aov_drop_basket_size, price_drop,
fulfillment_delay_dc, country_cancel_spike, mix_shift, no_anomaly,
no_anomaly_calendar_effect. Do not output hidden chain-of-thought.
"""


def check_prediction(prediction, trace):
    """Check key fields against executed results; no gold access or fixed query order."""
    if not isinstance(prediction, dict):
        return ["Final response must be a JSON object."]
    required = {"conclusion", "metric", "anomaly_exists", "current_period_value",
                "comparison_period_value", "baseline_8p_mean", "root_cause_type",
                "main_driver", "hypothesis_check", "uncertainty"}
    if required - prediction.keys():
        return [f"Missing fields: {sorted(required - prediction.keys())}"]
    errors = explanation_errors(prediction)
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    if not isinstance(prediction["metric"], str) or prediction["metric"] not in dictionary["metrics"]:
        errors.append("metric must be an exact metric dictionary key, not a display label.")
    driver = prediction["main_driver"]
    if prediction["anomaly_exists"] is True and driver is None:
        errors.append("An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.")
    if prediction["anomaly_exists"] is False and (driver is not None or prediction["root_cause_type"] not in
            ("no_anomaly", "no_anomaly_calendar_effect")):
        errors.append("The metric is not anomalous: return root_cause_type='no_anomaly' and main_driver=null; "
                      "use no_anomaly_calendar_effect only for a comparison explained by the documented calendar. "
                      "Still assess the user's explicit hypothesis; do not assign an anomaly cause or driver.")
    if driver is not None and (not isinstance(driver, dict)
            or driver.get("dimension") not in dictionary["dimension_labels"]):
        errors.append("main_driver.dimension must use a dictionary dimension identifier.")
    queries = [q for q in trace if q.get("ok") and q.get("rows")]
    hypothesis = prediction["hypothesis_check"]
    if isinstance(hypothesis, dict) and hypothesis.get("hypothesis") and hypothesis.get("verdict") == "not_applicable":
        errors.append("A stated user hypothesis must be tested and supported or rejected, not left not_applicable.")
    if (prediction["anomaly_exists"] is True and prediction["root_cause_type"] == "mix_shift"
            and dictionary["metrics"].get(prediction["metric"], {}).get("type") != "ratio"):
        errors.append("mix_shift in this task concerns ratio denominator weights; investigate the mechanism of the additive metric instead.")
    aliases = {
        "current_period_value": {"current_period_value", "current_value", "current_week_revenue", "current_revenue"},
        "comparison_period_value": {"comparison_period_value", "comparison_value", "previous_week_revenue", "comparison_revenue"},
        "baseline_8p_mean": {"baseline_8p_mean"},
    }
    for field, names in aliases.items():
        got = prediction[field]
        values = [value for q in queries for row in q["rows"] for name, value in row.items()
                  if name in names and type(value) in (float, int)]
        if (type(got) not in (float, int) or not math.isfinite(got)
                or not any(math.isclose(got, value, rel_tol=1e-6, abs_tol=1e-6) for value in values)):
            errors.append(f"{field} needs actual query evidence under an alias in {sorted(names)}.")
    current, baseline = prediction["current_period_value"], prediction["baseline_8p_mean"]
    if type(baseline) in (float, int) and baseline > 0 and type(current) in (float, int):
        if type(prediction["anomaly_exists"]) is not bool or prediction["anomaly_exists"] != (abs(current / baseline - 1) > 0.05):
            errors.append("anomaly_exists must use the 5% change versus the eight-week baseline.")
    else:
        errors.append("Headline requires a positive baseline.")
    if (prediction["metric"] == "revenue" and prediction["anomaly_exists"] is True
            and isinstance(driver, dict) and driver.get("dimension") == "traffic_source"):
        fields = {"traffic_source", "current_revenue"}
        channels = next(([{**row, "baseline_revenue": row.get("baseline_revenue", row.get("baseline_8p_mean"))}
                          for row in q["rows"]] for q in reversed(queries)
                         if all(fields <= row.keys() and ("baseline_revenue" in row or "baseline_8p_mean" in row)
                                for row in q["rows"])), [])
        if not channels:
            errors.append("Main-driver evidence needs the full revenue_attribution_query_template result; rank revenue_delta, not revenue size.")
        elif any(type(row[key]) not in (int, float) or not math.isfinite(row[key])
                 for row in channels for key in ({"current_revenue", "baseline_revenue"}
                                                 | ({"comparison_revenue", "revenue_delta", "contribution_share"} & row.keys()))):
            errors.append("Channel attribution evidence must contain finite numeric values.")
        else:
            deltas = [row["current_revenue"] - row["baseline_revenue"] for row in channels]
            total_delta = sum(deltas)
            totals = [("current_revenue", "current_period_value"), ("baseline_revenue", "baseline_8p_mean")]
            if all("comparison_revenue" in row for row in channels):
                totals.append(("comparison_revenue", "comparison_period_value"))
            complete = all(math.isclose(sum(row[key] for row in channels), prediction[target], rel_tol=1e-6, abs_tol=1e-6)
                           for key, target in totals)
            consistent = total_delta != 0 and all(
                key not in row or math.isclose(row[key], expected, rel_tol=1e-5, abs_tol=1e-5)
                for row, delta in zip(channels, deltas)
                for key, expected in [("revenue_delta", delta), ("contribution_share", delta / total_delta)])
            if not complete or not consistent:
                errors.append("Channel contribution evidence must reconcile with headline totals and current-minus-baseline deltas.")
            else:
                choose = max if current > baseline else min
                leader = choose(channels, key=lambda row: row["current_revenue"] - row["baseline_revenue"])
                if driver.get("value") != leader["traffic_source"]:
                    errors.append(f"Main-driver contribution evidence selects {leader['traffic_source']!r} by revenue_delta, not current revenue size.")
    if prediction["anomaly_exists"] is True and prediction["root_cause_type"] in ("channel_traffic_spike", "channel_traffic_drop"):
        source = (dictionary["glossary"]["channels"]["mapping"].get(driver.get("value"))
                  if isinstance(driver, dict) and driver.get("dimension") == "traffic_source"
                  else driver.get("value") if isinstance(driver, dict) and driver.get("dimension") == "session_source" else None)
        rows = [{**row, "purchase_sessions": row.get("purchase_sessions", row.get("purchases"))}
                for q in queries if "events" in q.get("query", "").lower() for row in q["rows"]]
        rows = [row for row in rows if source is not None and row.get("session_source") == source
                and all(type(row.get(k)) in (int, float)
                for k in ("sessions", "purchase_sessions", "conversion_rate"))]
        calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        weeks = {str(calendar["periods"][name]["start"])
                 for name in ("current_period", "comparison_period")}
        if not weeks <= {str(row.get("week_start", ""))[:10] for row in rows} or any(
                r["sessions"] <= 0 or not 0 <= r["purchase_sessions"] <= r["sessions"] or not math.isclose(
                r["conversion_rate"], r["purchase_sessions"] / r["sessions"],
                rel_tol=1e-5, abs_tol=1e-5) for r in rows):
            errors.append(f"A channel traffic cause needs current/comparison session and conversion evidence from events for session_source={source!r}, with week_start; country totals are insufficient.")
    return errors


def output_format(metric_names):
    """Use the gateway's native JSON schema, avoiding format-only repair calls."""
    fields = {name: {"type": "string"} for name in ("conclusion", "metric", "root_cause_type", "uncertainty")}
    fields["metric"]["enum"] = list(metric_names)
    fields["metric"]["description"] = "The metric asked in the original question; supporting session/conversion queries do not change it."
    fields["root_cause_type"]["description"] = "When anomaly_exists=false, use no_anomaly; use no_anomaly_calendar_effect only for a documented calendar explanation. Do not force an anomaly cause."
    fields["anomaly_exists"] = {"type": "boolean"}
    for name in ("conclusion", "uncertainty"):
        fields[name]["description"] = "Qualitative mechanism explanation only; no numerals, calendar claims, channel-contribution or dominance/ranking statements. Code supplies those checked facts."
    fields["main_driver"] = {"type": ["object", "null"], "properties": {
        "dimension": {"type": "string"}, "value": {"type": "string"}},
        "required": ["dimension", "value"], "additionalProperties": False}
    fields["main_driver"]["description"] = "Must be null when anomaly_exists=false, even if ordinary channel changes or an explicit user hypothesis are examined."
    fields["hypothesis_check"] = {"type": "object", "properties": {
        "hypothesis": {"type": "string"}, "evidence": {"type": "string"},
        "verdict": {"type": "string", "enum": ["supported", "rejected", "not_applicable"]}},
        "required": ["hypothesis", "evidence", "verdict"], "additionalProperties": False}
    fields["hypothesis_check"]["properties"]["evidence"]["description"] = "Explain the named member's own observations qualitatively; no numeric, calendar, contribution or dominance/ranking claims. Code supplies those checked facts."
    fields["hypothesis_check"]["properties"]["hypothesis"]["description"] = "Keep the original user's explicit concern, including a question about a named channel having a problem. Do not clear it when anomaly_exists=false. Empty only if the original question has no hypothesis; never substitute your discovered cause."
    fields["hypothesis_check"]["properties"]["verdict"]["description"] = "An explicit user hypothesis must be supported or rejected, even when anomaly_exists=false. Use not_applicable with empty hypothesis/evidence ONLY when the original question supplies no explicit hypothesis."
    return {"type": "json_schema", "json_schema": {"name": "investigation", "strict": True,
        "schema": {"type": "object", "properties": fields,
                   "required": list(fields), "additionalProperties": False}}}


def markdown_table(rows):
    columns = list(rows[0])
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(columns) + " |",
                      "| " + " | ".join("---" for _ in columns) + " |",
                      *("| " + " | ".join(cell(row[c]) for c in columns) + " |" for row in rows)])


async def investigate(case_id, database, output):
    # Same imports and construction as the instructor's Week 7 notebook.
    import litellm
    from google.adk import Agent
    from google.adk.agents.run_config import RunConfig
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
    from request_logging import LoggedLiteLLMClient

    settings = dotenv_values(ROOT / ".env")  # Project credentials, not unrelated inherited keys.
    api_key = settings.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Set OPENAI_API_KEY in the project .env first.")
    model_name = settings.get("OPENAI_MODEL") or MODEL
    litellm.suppress_debug_info = True
    litellm.set_verbose = False
    for name in ("LiteLLM", "httpx", "google.adk"):
        logging.getLogger(name).setLevel(logging.ERROR)
    public = [json.loads(line) for line in (ROOT / "gold/train/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
    case = next((row for row in public if row["case_id"] == case_id), None)
    if case is None:
        raise ValueError("This baseline currently accepts train cases only.")
    original_question = case["question"]
    task = (f"ORIGINAL QUESTION: {original_question}\n"
            "Keep the original target metric and overall population fixed in every revision. "
            "For a revenue question, metric remains revenue. For a country question, headline values include all its channels. "
            "Code fills current_period_value, comparison_period_value and baseline_8p_mean for that overall target, "
            "not the main_driver slice. Session/conversion queries are supporting evidence only. "
            "Call get_sessions(country) for session evidence; write qualitative explanations without numeric claims. "
            "Code fills all key report numbers and units from the query evidence. "
            "Code also writes calendar and channel contribution/ranking paragraphs. In conclusion, uncertainty "
            "and hypothesis_check.evidence, omit ALL cross-channel comparisons, including 'no channel dominates' "
            "or 'not the primary driver'. Explain the named member against its OWN baseline only. "
            "Keep any explicit hypothesis or named-channel concern from the ORIGINAL QUESTION in hypothesis_check "
            "through every revision, including when anomaly_exists=false. Test it as supported or rejected; "
            "no_anomaly is not a reason to clear it or mark it not_applicable.")
    if not database.is_file():
        raise FileNotFoundError(f"Snapshot database not found: {database}")
    context = "\n\n".join((ROOT / "config" / name).read_text(encoding="utf-8")
                             for name in ("metric_dictionary.yaml", "business_calendar.yaml"))
    calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    tools = QueryTools(database)
    stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
             "usage_available": True}
    events_log = []
    force_tool = False
    started = time.perf_counter()
    output.mkdir(parents=True, exist_ok=True)

    def before_model(callback_context, llm_request):
        nonlocal force_tool
        if stats["model_calls"] >= 18 or stats["total_tokens"] >= 120_000:
            raise BudgetExceeded("Model-call or observed-token budget reached.")
        stats["model_calls"] += 1
        if force_tool:
            llm_request.config.tool_config = types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode="ANY"))
            force_tool = False  # One real action, then inspect its result normally.

    model = LiteLlm(model=model_name, api_key=api_key, custom_llm_provider="openai",
                    llm_client=LoggedLiteLLMClient(output / "requests.jsonl", api_key),
                    api_base="https://api.portkey.ai/v1", num_retries=0, timeout=120,
                    _skip_mcp_handler=True, max_completion_tokens=16384,
                    reasoning_effort="low", parallel_tool_calls=False,
                    response_format=output_format(yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))["metrics"]),
                    allowed_openai_params=["reasoning_effort", "max_completion_tokens", "parallel_tool_calls", "response_format", "tool_choice"])
    # A provider preserves literal YAML/SQL braces (e.g. {time_column}); a plain
    # instruction string would make ADK interpret these as session placeholders.
    agent = Agent(name="investigator", model=model, instruction=lambda ctx: INSTRUCTION + "\n\n" + context + "\n\n" + task,
                  tools=[tools.get_schema, tools.run_sql, tools.get_sessions], before_model_callback=before_model)
    service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="ecommerce_single_agent", session_service=service)
    session = await service.create_session(app_name="ecommerce_single_agent", user_id="analyst")
    message = original_question  # No case ID, gold, injection labels or README enter the prompt.
    prediction, model_prediction, final_text, errors, status = None, None, "", [], "incomplete"
    try:
        async with asyncio.timeout(600):
            for attempt in range(3):  # At most two code-feedback revisions, same agent/session/budget.
                stream = runner.run_async(user_id="analyst", session_id=session.id,
                    new_message=types.Content(role="user", parts=[types.Part(text=message)]),
                    run_config=RunConfig(max_llm_calls=18))
                final_text = ""
                try:
                    async for event in stream:
                        usage = event.usage_metadata
                        if usage:
                            for target, source in [("input_tokens", "prompt_token_count"),
                                                   ("output_tokens", "candidates_token_count"),
                                                   ("total_tokens", "total_token_count")]:
                                stats[target] += getattr(usage, source, 0) or 0
                        elif event.content and event.content.role == "model":
                            stats["usage_available"] = False
                        parts = event.content.parts if event.content else []
                        for part in parts or []:
                            if part.function_call:
                                print(f"[tool] {part.function_call.name}", flush=True)
                            if part.text and not part.thought:
                                events_log.append({"author": event.author, "text": part.text,
                                                   "final": event.is_final_response()})
                        if event.is_final_response():
                            final_text = "\n".join(p.text for p in parts or [] if p.text and not p.thought)
                finally:
                    await stream.aclose()
                try:
                    model_prediction = json.loads(final_text.strip().removeprefix("```json").removesuffix("```").strip())
                    prediction = bind_headline_values(model_prediction, tools.trace)
                    errors = check_prediction(prediction, tools.trace)
                    report_check = check_report(original_question, "draft", prediction, tools.trace, calendar, dictionary)
                    errors += [error for error in report_check["errors"] if error not in errors]
                except (ValueError, TypeError) as error:
                    errors = [f"Invalid final JSON: {error}"]
                if not errors:
                    status = "completed"
                    break
                message = task + "\n\nProgrammatic checks failed: " + "; ".join(errors) + ". Correct the JSON using your query evidence; query again only if needed."
                force_tool = tools.calls < MAX_TOOL_CALLS and any(
                    "evidence" in error or "investigat" in error for error in errors)
                if force_tool:
                    message += " Take the missing investigative action now: get_sessions(country) for session/conversion evidence, run_sql for other evidence, before drafting another answer."
                events_log.append({"code_feedback": message})
                if attempt < 2:
                    print("[check] Revision requested from the same investigator.", flush=True)
            if errors:
                status = "failed_checks"
    except Exception as error:
        status = "stopped"
        errors = [f"{type(error).__name__}: {str(error).replace(api_key, '[REDACTED]')}"]
    finally:
        tools.close()
        stats.update(tool_calls=tools.calls, max_tool_calls=MAX_TOOL_CALLS,
                     seconds=round(time.perf_counter() - started, 2))
        result = {"case_id": case_id, "snapshot_id": case["snapshot_id"], "question": case["question"],
                  "model": model_name, "status": status, "checks": errors, "stats": stats,
                  "prediction": prediction, "model_prediction": model_prediction, "final_text": final_text,
                  "packages": {p: version(p) for p in ("google-adk", "litellm", "duckdb", "sqlglot")}}
        facts = report_facts(prediction, tools.trace, calendar, dictionary) if prediction else []
        (output / "report_facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        report_check = check_report(original_question, status, prediction, tools.trace, calendar, dictionary)
        report = render_report(case["question"], status, prediction or {}, facts, errors, report_check["statements"])
        (output / "report.md").write_text(report.replace(api_key, "[REDACTED]"), encoding="utf-8")
        report_check = check_report(original_question, status, prediction, tools.trace, calendar, dictionary,
                                    report_text=report, runtime_errors=errors)
        result["report_consistency_passed"] = report_check["passed"]
        for name, value in [("result.json", result), ("queries.json", tools.trace), ("events.json", events_log),
                            ("report_check.json", report_check)]:
            (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str).replace(api_key, "[REDACTED]") + "\n", encoding="utf-8")
    print(json.dumps({"status": status, **stats, "output": str(output)}, ensure_ascii=False))
    if errors:
        print("\n".join(errors))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="C06")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    database = args.database or ROOT / f"snap{args.case[1:]}.duckdb"
    output = args.output or ROOT / "runs" / args.case / uuid4().hex[:8]
    raise SystemExit(asyncio.run(investigate(args.case, database.resolve(), output.resolve())))
