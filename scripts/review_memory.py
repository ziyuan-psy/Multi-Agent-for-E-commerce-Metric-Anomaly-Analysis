"""List, inspect, approve, or reject local investigation-memory candidates."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from memory_review import approve_candidate, list_candidates, load_candidate, reject_candidate  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list")
    show = commands.add_parser("show")
    show.add_argument("id")
    approve = commands.add_parser("approve")
    approve.add_argument("id")
    approve.add_argument("--text", required=True, help="Human-written reusable pattern; do not copy the case conclusion.")
    approve.add_argument("--until", required=True, help="Expiry date in YYYY-MM-DD format.")
    approve.add_argument("--reviewer", required=True)
    approve.add_argument("--scope", choices=("snapshot", "metric-country", "metric", "global"), default="snapshot")
    reject = commands.add_parser("reject")
    reject.add_argument("id")
    reject.add_argument("--reason", required=True)
    reject.add_argument("--reviewer", required=True)
    args = parser.parse_args()
    directory = ROOT / "runs/memory/candidates"
    if args.action == "list":
        records = list_candidates(directory)
        if not records:
            print("No memory candidates yet. Successful two-agent train runs create them.")
        for record in records:
            print(f"{record['id']}  {record['status']:<8}  {record['case_id']:<7}  "
                  f"{record['metric'] or 'unknown'}  {record['country'] or 'all countries'}")
        return 0
    try:
        if args.action == "show":
            print(json.dumps(load_candidate(directory, args.id), ensure_ascii=False, indent=2))
        elif args.action == "approve":
            pattern = approve_candidate(directory, args.id, ROOT / "config/approved_memory.yaml",
                text=args.text, valid_until=args.until, reviewer=args.reviewer, scope=args.scope)
            print(json.dumps({"status": "approved", "text": pattern["text"],
                              "valid_until": pattern["valid_until"]}, ensure_ascii=False))
        else:
            record = reject_candidate(directory, args.id, reviewer=args.reviewer, reason=args.reason)
            print(json.dumps({"status": record["status"], "id": record["id"]}))
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
