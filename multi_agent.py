"""Two-agent Investigator + independent Verifier, sharing the existing SQL budget."""
import argparse
import asyncio
from pathlib import Path
from uuid import uuid4

from single_agent import ROOT, investigate


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="C06")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    database = args.database or ROOT / f"snap{args.case[1:]}.duckdb"
    output = args.output or ROOT / "runs" / args.case / uuid4().hex[:8]
    raise SystemExit(asyncio.run(investigate(args.case, database.resolve(), output.resolve(),
                                              split=args.split, verifier_enabled=True)))
