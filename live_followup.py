"""Evidence-backed country contribution follow-up for a checked revenue thread."""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
from pathlib import Path
import time

from dotenv import dotenv_values

from multi_agent_tools import QueryTools, MAX_TOOL_CALLS

ROOT = Path(__file__).resolve().parent

COUNTRY_SQL = """WITH weekly AS (
 SELECT DATE_TRUNC('week', oi.created_at) AS week_start, u.country,
        SUM(oi.sale_price) AS revenue
 FROM order_items oi JOIN users u ON u.id = oi.user_id
 WHERE oi.status <> 'Cancelled'
   AND oi.created_at >= TIMESTAMP '2026-09-07'
   AND oi.created_at < TIMESTAMP '2026-11-09'
 GROUP BY 1, 2
), countries AS (
 SELECT country,
        COALESCE(SUM(revenue) FILTER (WHERE week_start = TIMESTAMP '2026-11-02'), 0) AS current_revenue,
        COALESCE(SUM(revenue) FILTER (WHERE week_start < TIMESTAMP '2026-11-02'), 0) / 8.0 AS baseline_revenue
 FROM weekly GROUP BY country
)
SELECT country, current_revenue, baseline_revenue,
       current_revenue - baseline_revenue AS revenue_delta
FROM countries ORDER BY revenue_delta ASC"""

VERIFY_FORMAT = {"type": "json_schema", "json_schema": {"name": "followup_review", "strict": True,
    "schema": {"type": "object", "additionalProperties": False,
        "properties": {"decision": {"type": "string", "enum": ["pass", "revise"]},
                       "issue": {"type": "string"}}, "required": ["decision", "issue"]}}}


async def verify(question: str, draft: str, query: dict, headline: dict, output: Path) -> tuple[dict, dict]:
    from google.adk import Agent
    from google.adk.agents.run_config import RunConfig
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
    from request_logging import LoggedLiteLLMClient

    settings = dotenv_values(ROOT / ".env")
    key = os.environ.get("OPENAI_API_KEY") or settings.get("OPENAI_API_KEY")
    model_name = os.environ.get("OPENAI_MODEL") or settings.get("OPENAI_MODEL") or "@30875-fall26-openai/gpt-5-nano"
    if not key:
        raise ValueError("Model key is missing.")
    model = LiteLlm(model=model_name, api_key=key, custom_llm_provider="openai",
        llm_client=LoggedLiteLLMClient(output / "requests.jsonl", key),
        api_base="https://api.portkey.ai/v1", num_retries=0, timeout=120,
        _skip_mcp_handler=True, max_completion_tokens=4096, reasoning_effort="low",
        response_format=VERIFY_FORMAT,
        allowed_openai_params=["reasoning_effort", "max_completion_tokens", "response_format"])
    agent = Agent(name="followup_verifier", model=model,
        instruction="You are the independent Verifier. Review only the user's question, the prior checked KPI total, "
                    "the new aggregate SQL and rows, and the drafted answer. Check that the country has the largest "
                    "same-direction contribution to the total eight-week-baseline revenue change, arithmetic is correct, "
                    "and the answer makes no unsupported operational-cause claim. No gold, labels, memory, or database tools. "
                    "Return pass with empty issue when supported; otherwise revise with one concrete issue.", tools=[])
    service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="followup_verifier", session_service=service)
    session = await service.create_session(app_name="followup_verifier", user_id="analyst")
    message = json.dumps({"question": question, "checked_total": headline, "query": query,
                          "draft_answer": draft}, ensure_ascii=False)
    stream = runner.run_async(user_id="analyst", session_id=session.id,
        new_message=types.Content(role="user", parts=[types.Part(text=message)]),
        run_config=RunConfig(max_llm_calls=1))
    reply = ""
    stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    try:
        async for event in stream:
            if event.usage_metadata:
                stats["model_calls"] += 1
                stats["input_tokens"] += event.usage_metadata.prompt_token_count or 0
                stats["output_tokens"] += event.usage_metadata.candidates_token_count or 0
                stats["total_tokens"] += event.usage_metadata.total_token_count or 0
            if event.is_final_response():
                reply = "\n".join(part.text for part in event.content.parts or [] if part.text and not part.thought)
    finally:
        await stream.aclose()
    try:
        review = json.loads(reply.strip().removeprefix("```json").removesuffix("```").strip())
    except json.JSONDecodeError:
        review = {"decision": "revise", "issue": "Verifier returned no usable decision."}
    if review.get("decision") not in ("pass", "revise"):
        raise ValueError("Verifier returned no decision.")
    return review, stats


async def run(database: Path, question: str, context: dict, output: Path) -> int:
    started = time.perf_counter()
    output.mkdir(parents=True, exist_ok=True)
    stats = {"tool_calls": 0, "model_calls": 0, "input_tokens": 0, "output_tokens": 0,
             "total_tokens": 0, "max_tool_calls": MAX_TOOL_CALLS}
    result = {"question": question, "status": "failed_checks", "checks": [], "stats": stats,
              "prediction": None, "verifier_reviews": []}
    tools = None
    try:
        if context.get("original_metric") != "revenue":
            raise ValueError("This follow-up requires a checked revenue investigation.")
        headline = next((row for row in context.get("checked_facts", [])
                         if row.get("scope") == "Overall question population" and row.get("metric") == "revenue"), None)
        if not headline:
            raise ValueError("The prior checked revenue total is unavailable.")
        tools = QueryTools(database)
        query = tools.run_sql(COUNTRY_SQL)
        if not query.get("ok") or not query.get("rows"):
            raise ValueError(query.get("error") or "Country revenue query returned no rows.")
        rows = query["rows"]
        current = sum(row["current_revenue"] for row in rows)
        baseline = sum(row["baseline_revenue"] for row in rows)
        if not (math.isclose(current, headline["current"], abs_tol=0.02) and
                math.isclose(baseline, headline["baseline"], abs_tol=0.02)):
            raise ValueError("Country totals do not reconcile with the checked headline.")
        total_delta = current - baseline
        if math.isclose(total_delta, 0, abs_tol=0.02):
            raise ValueError("No country can explain a near-zero total change.")
        candidates = [row for row in rows if row["revenue_delta"] * total_delta > 0]
        winner = max(candidates, key=lambda row: abs(row["revenue_delta"]))
        share = winner["revenue_delta"] / total_delta * 100
        direction = "decreased" if winner["revenue_delta"] < 0 else "increased"
        answer = (f"{winner['country']} had the largest same-direction contribution to the "
                  f"{'decline' if total_delta < 0 else 'increase'}: its revenue {direction} by "
                  f"${abs(winner['revenue_delta']):,.2f} versus its eight-week mean, or {share:.1f}% of the "
                  f"net site-wide change [Q1]. This identifies the largest country contribution, "
                  "not the underlying operational trigger.")
        review, usage = await verify(question, answer, {"sql": COUNTRY_SQL, "rows": rows}, headline, output)
        stats.update(usage)
        result["verifier_reviews"] = [review]
        if review["decision"] != "pass":
            raise ValueError("Verifier: " + review.get("issue", "Answer needs revision."))
        result.update(status="completed", answer=answer)
        return_code = 0
    except Exception as error:
        result["checks"] = [str(error)[:400]]
        return_code = 1
    finally:
        stats["tool_calls"] = tools.calls if tools else 0
        if stats["model_calls"] == 0 and (output / "requests.jsonl").is_file():
            events = [json.loads(line) for line in (output / "requests.jsonl").read_text(encoding="utf-8").splitlines()]
            stats["model_calls"] = sum(event.get("event") == "request_start" for event in events)
            for event in events:
                if event.get("usage"):
                    stats["input_tokens"] += event["usage"].get("prompt_tokens", 0)
                    stats["output_tokens"] += event["usage"].get("completion_tokens", 0)
                    stats["total_tokens"] += event["usage"].get("total_tokens", 0)
        stats["seconds"] = round(time.perf_counter() - started, 2)
        country_facts = ([{"scope": "Country " + row["country"], "metric": "revenue", "unit": "money",
                           "current": row["current_revenue"], "baseline": row["baseline_revenue"],
                           "comparison": None, "evidence_id": "Q1"} for row in query["rows"]]
                         if tools and 'query' in locals() and query.get("ok") else [])
        for filename, content in (("queries.json", tools.trace if tools else []),
                                  ("report_facts.json", country_facts), ("result.json", result)):
            (output / filename).write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if tools:
            tools.con.close()
    print(json.dumps({"status": result["status"], **stats, "output": str(output)}))
    return return_code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--prior-context", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.database, args.question,
                                     json.loads(args.prior_context.read_text(encoding="utf-8")), args.output)))
