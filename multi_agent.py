"""Two-agent Investigator + independent Verifier, sharing the existing SQL budget."""
import argparse
import asyncio
import json
from pathlib import Path
from uuid import uuid4

import yaml

from investigation_support import clarify_in_terminal
from multi_reporting import question_target
from multi_investigator import ROOT, investigate
from multi_security import mutation_request_reason


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--case")
    source.add_argument("--question", help="Investigate a new question without opening case labels or gold.")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--prior-context", type=Path, help="Checked context from this investigation only.")
    parser.add_argument("--interactive", action="store_true",
                        help="Ask for a missing KPI/scope in this terminal before running.")
    args = parser.parse_args()
    if args.question and not args.database:
        parser.error("--question requires --database")
    if args.interactive and not args.question:
        parser.error("--interactive requires --question")
    question = args.question
    if args.interactive and mutation_request_reason(question) is None:
        dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        question = clarify_in_terminal(question, dictionary,
            str(calendar["periods"]["current_period"]["end"]), question_target)
        if question is None:
            parser.exit(2, "Clarification canceled; no investigation started.\n")
        print(f"Investigating: {question}", flush=True)
    case_id = args.case or ("manual" if args.question else "C06")
    database = args.database or ROOT / f"snap{case_id[1:]}.duckdb"
    output = args.output or ROOT / "runs" / case_id / uuid4().hex[:8]
    prior_context = json.loads(args.prior_context.read_text(encoding="utf-8")) if args.prior_context else None
    raise SystemExit(asyncio.run(investigate(case_id, database.resolve(), output.resolve(),
                                              split=args.split, verifier_enabled=True, question=question,
                                              prior_context=prior_context)))
