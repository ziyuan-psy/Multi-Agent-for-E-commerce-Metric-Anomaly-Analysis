FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEMO_PUBLIC=1 \
    DEMO_DISABLE_MEMORY=1 \
    DEMO_STATE_DIR=/var/data

WORKDIR /app
COPY requirements-agent.txt ./
RUN pip install --no-cache-dir -r requirements-agent.txt

COPY *.py ./
COPY scripts/delta.py scripts/load_snapshot.py ./scripts/
COPY config/metric_dictionary.yaml config/business_calendar.yaml ./config/
COPY gold/train/cases_public.jsonl ./gold/train/
COPY ui_preview/hybrid ./ui_preview/hybrid
COPY data/packed/base ./data/packed/base
COPY data/packed/deltas/snapshot_01 ./data/packed/deltas/snapshot_01
COPY data/packed/deltas/snapshot_13 ./data/packed/deltas/snapshot_13
COPY data/packed/deltas/snapshot_17 ./data/packed/deltas/snapshot_17
COPY data/packed/deltas/snapshot_23 ./data/packed/deltas/snapshot_23
COPY data/packed/deltas/snapshot_27 ./data/packed/deltas/snapshot_27
COPY data/packed/deltas/snapshot_32 ./data/packed/deltas/snapshot_32
COPY data/packed/deltas/snapshot_36 ./data/packed/deltas/snapshot_36
COPY data/packed/deltas/snapshot_41 ./data/packed/deltas/snapshot_41
COPY data/packed/deltas/snapshot_46 ./data/packed/deltas/snapshot_46
COPY data/packed/deltas/snapshot_53 ./data/packed/deltas/snapshot_53

RUN python scripts/delta.py unpack snapshot_01 snapshot_13 snapshot_17 snapshot_23 snapshot_27 snapshot_32 snapshot_36 snapshot_41 snapshot_46 snapshot_53 \
    && python scripts/load_snapshot.py data/snapshots/snapshot_01 --to-duckdb snap01.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_13 --to-duckdb snap13.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_17 --to-duckdb snap17.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_23 --to-duckdb snap23.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_27 --to-duckdb snap27.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_32 --to-duckdb snap32.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_36 --to-duckdb snap36.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_41 --to-duckdb snap41.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_46 --to-duckdb snap46.duckdb \
    && python scripts/load_snapshot.py data/snapshots/snapshot_53 --to-duckdb snap53.duckdb \
    && rm -rf data/base data/snapshots data/packed

EXPOSE 10000
CMD ["python", "ui_server.py"]
