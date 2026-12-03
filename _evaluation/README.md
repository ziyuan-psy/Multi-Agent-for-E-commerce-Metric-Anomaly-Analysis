# Historical evaluation provenance

This directory contains recorded metadata, not a model-run entry point. The current offline tool is
[`scripts/score_saved_outputs.py`](../scripts/score_saved_outputs.py).

| File | Meaning |
|---|---|
| `protocol.json` | Original frozen commit, case order, environment, numeric budgets, source/database hashes and initial scoring rules |
| `execution_started.json`, `batch_processes.json` | One-shot execution record and batch return codes; a nonzero batch return means some cases failed acceptance |
| `integrity_after.json` | Original post-run source/database integrity checks |
| `content_scoring_protocol.json` | Original record of the post-run component rubric |
| `legacy_report_hashes.json` | Historical byte hashes of the original archived report files |
| `saved_output_manifest.json` | Repository-relative input inventory used by the portable scorer; hashes normalize CRLF to LF only |

Historical metadata can contain the original Windows paths, Python executable and DuckDB hashes. Those are records
of the experiment, not paths or files needed to rescore. The scorer uses the checked-in `runs/`, `gold/`, legacy reports
and these metadata files; it does not load a database, read `.env`, unpack a snapshot, invoke an agent or contact a service.

No private credentials, virtual environment, DuckDB files, unpacked data or archive files belong here.
