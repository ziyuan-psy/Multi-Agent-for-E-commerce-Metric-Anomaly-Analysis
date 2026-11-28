"""Two-agent Investigator + independent Verifier, sharing the existing SQL budget."""
import argparse
import asyncio
from pathlib import Path
from uuid import uuid4

from single_agent import ROOT, investigate


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--case")
    source.add_argument("--question", help="Investigate a new question without opening case labels or gold.")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.question and not args.database:
        parser.error("--question requires --database")
    case_id = args.case or ("manual" if args.question else "C06")
    database = args.database or ROOT / f"snap{case_id[1:]}.duckdb"
    output = args.output or ROOT / "runs" / case_id / uuid4().hex[:8]
    raise SystemExit(asyncio.run(investigate(case_id, database.resolve(), output.resolve(),
                                              split=args.split, verifier_enabled=True, question=args.question)))
