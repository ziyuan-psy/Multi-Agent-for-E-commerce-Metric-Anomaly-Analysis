"""Human review queue for reusable investigation patterns.

A successful model result is only a candidate. Approval requires a new,
human-written general pattern; the model's case conclusion is never promoted.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
from uuid import uuid4

import yaml


def _candidate_path(directory: Path, candidate_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{12}", candidate_id):
        raise ValueError("Candidate ID must be 12 hexadecimal characters.")
    return directory / f"{candidate_id}.json"


def _write_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def create_candidate(directory: Path, *, case_id: str, snapshot_id: str,
                     question: str, target: dict, prediction: dict, trace: list[dict],
                     source_run: Path, as_of_date: str) -> dict:
    """Queue a checked train result for human consideration, with SQL provenance."""
    directory.mkdir(parents=True, exist_ok=True)
    candidate_id = uuid4().hex[:12]
    record = {"id": candidate_id, "status": "pending", "created_at": datetime.now(timezone.utc).isoformat(),
              "case_id": case_id, "snapshot_id": snapshot_id, "as_of_date": as_of_date,
              "question": question, "metric": target.get("metric"), "country": target.get("country"),
              "source_run": str(source_run), "draft_conclusion": prediction.get("conclusion", ""),
              "draft_cause": prediction.get("root_cause_type"),
              "evidence_ids": [q["evidence_id"] for q in trace if q.get("ok") and q.get("evidence_id")],
              "note": "Model conclusion is not ground truth. Inspect source_run/queries.json before approval."}
    _write_json(_candidate_path(directory, candidate_id), record)
    return record


def load_candidate(directory: Path, candidate_id: str) -> dict:
    path = _candidate_path(directory, candidate_id)
    if not path.is_file():
        raise FileNotFoundError(f"Unknown memory candidate: {candidate_id}")
    return json.loads(path.read_text(encoding="utf-8"))


def list_candidates(directory: Path) -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(directory.glob("*.json"))] if directory.is_dir() else []


def approve_candidate(directory: Path, candidate_id: str, approved_path: Path, *,
                      text: str, valid_until: str, reviewer: str,
                      scope: str = "snapshot") -> dict:
    candidate = load_candidate(directory, candidate_id)
    if candidate["status"] != "pending":
        raise ValueError("Only pending candidates can be approved.")
    if scope not in ("snapshot", "metric-country", "metric", "global"):
        raise ValueError("Choose snapshot, metric-country, metric, or global scope.")
    if not text.strip() or not reviewer.strip():
        raise ValueError("Approval requires human-written text and reviewer name.")
    end = date.fromisoformat(valid_until)
    start = date.fromisoformat(candidate["as_of_date"])
    if end < start:
        raise ValueError("Expiry cannot precede the source snapshot date.")
    data = yaml.safe_load(approved_path.read_text(encoding="utf-8")) if approved_path.is_file() else {}
    data = data or {}
    patterns = data.setdefault("patterns", [])
    if any(item.get("source_candidate_id") == candidate_id for item in patterns):
        raise ValueError("This candidate already appears in approved memory.")
    pattern = {"text": text.strip(), "approved": True, "valid_from": start.isoformat(),
               "valid_until": end.isoformat(), "source_candidate_id": candidate_id,
               "source_evidence_ids": candidate["evidence_ids"], "reviewed_by": reviewer.strip(),
               "reviewed_at": datetime.now(timezone.utc).isoformat()}
    if scope in ("snapshot", "metric-country", "metric"):
        pattern["metric"] = candidate["metric"]
    if scope in ("snapshot", "metric-country") and candidate["country"]:
        pattern["country"] = candidate["country"]
    if scope == "snapshot":
        pattern["snapshot_id"] = candidate["snapshot_id"]
    patterns.append(pattern)
    temporary = approved_path.with_suffix(".tmp")
    temporary.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    temporary.replace(approved_path)
    candidate.update(status="approved", reviewer=reviewer.strip(), reviewed_at=pattern["reviewed_at"],
                     approved_text=pattern["text"], approved_scope=scope)
    _write_json(_candidate_path(directory, candidate_id), candidate)
    return pattern


def reject_candidate(directory: Path, candidate_id: str, *, reviewer: str, reason: str) -> dict:
    candidate = load_candidate(directory, candidate_id)
    if candidate["status"] != "pending":
        raise ValueError("Only pending candidates can be rejected.")
    if not reviewer.strip() or not reason.strip():
        raise ValueError("Rejection requires reviewer and reason.")
    candidate.update(status="rejected", reviewer=reviewer.strip(), reason=reason.strip(),
                     reviewed_at=datetime.now(timezone.utc).isoformat())
    _write_json(_candidate_path(directory, candidate_id), candidate)
    return candidate
