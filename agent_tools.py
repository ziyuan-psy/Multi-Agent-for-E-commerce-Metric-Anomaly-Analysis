"""Local read-only tools for the Week 7-style single-agent baseline."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from threading import Timer

import duckdb
import sqlglot
from sqlglot import exp
import yaml

MAX_TOOL_CALLS = 15
PRIVATE_COLUMNS = {
    "first_name", "last_name", "email", "street_address", "postal_code",
    "ip_address", "user_geom", "distribution_center_geom", "latitude", "longitude",
}


class BudgetExceeded(RuntimeError):
    pass


class QueryTools:
    def __init__(self, database: Path):
        self.con = duckdb.connect(str(database), read_only=True, config={
            "enable_external_access": False, "threads": 1, "memory_limit": "256MB",
        })
        self.schema = {
            table: {name: kind for name, kind, *_ in self.con.execute(f'DESCRIBE "{table}"').fetchall()
                    if name.lower() not in PRIVATE_COLUMNS}
            for (table,) in self.con.execute("SHOW TABLES").fetchall()
        }
        # Shadow source tables with session-only projections. Even selecting an
        # entire row as a struct cannot expose the removed personal columns.
        catalog = self.con.execute("SELECT current_database()").fetchone()[0]
        for table, columns in self.schema.items():
            projection = ", ".join(f'"{column}"' for column in columns)
            self.con.execute(f'CREATE TEMP VIEW "{table}" AS SELECT {projection} '
                             f'FROM "{catalog}".main."{table}"')
        self.calls = 0
        self.trace = []

    def _reserve(self):
        if self.calls >= MAX_TOOL_CALLS:
            raise BudgetExceeded("15 tool calls reached; return partial findings.")
        self.calls += 1  # Schema calls, SQL errors and rejected SQL all consume a slot.

    def get_schema(self) -> dict:
        """Return available DuckDB tables and non-private column types. Counts as one tool call."""
        self._reserve()
        self.trace.append({"tool": "get_schema", "ok": True})
        return {**self._schema_info(), "remaining_calls": MAX_TOOL_CALLS - self.calls}

    def _schema_info(self):
        dictionary = yaml.safe_load((Path(__file__).parent / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        calendar = yaml.safe_load((Path(__file__).parent / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        periods = {name: {"start": str(period["start"]),
                          "end_exclusive": str(date.fromisoformat(str(period["end"])) + timedelta(days=1))}
                   for name, period in calendar["periods"].items()}
        session_query = f"""SELECT DATE_TRUNC('week', s.session_start) AS week_start,
       s.session_source, COUNT(*) AS sessions,
       SUM(s.has_purchase) AS purchase_sessions,
       SUM(s.has_purchase) * 1.0 / NULLIF(COUNT(*), 0) AS conversion_rate
FROM {dictionary['grains']['session']['from']}
WHERE u.country = '{{country}}'
  AND s.session_start >= TIMESTAMP '{periods['baseline']['start']}'
  AND s.session_start < TIMESTAMP '{periods['current_period']['end_exclusive']}'
GROUP BY 1, 2
ORDER BY 1, 2"""
        revenue_query = f"""WITH weekly AS (
  SELECT DATE_TRUNC('week', oi.created_at) AS week_start, u.traffic_source,
         {dictionary['metrics']['revenue']['numerator']} AS revenue
  FROM order_items oi JOIN users u ON u.id = oi.user_id
  WHERE u.country = '{{country}}'
    AND oi.created_at >= TIMESTAMP '{periods['baseline']['start']}'
    AND oi.created_at < TIMESTAMP '{periods['current_period']['end_exclusive']}'
  GROUP BY 1, 2
), channels AS (
  SELECT traffic_source,
         COALESCE(SUM(revenue) FILTER (WHERE week_start = TIMESTAMP '{periods['current_period']['start']}'), 0) AS current_revenue,
         COALESCE(SUM(revenue) FILTER (WHERE week_start = TIMESTAMP '{periods['comparison_period']['start']}'), 0) AS comparison_revenue,
         COALESCE(SUM(revenue) FILTER (WHERE week_start < TIMESTAMP '{periods['current_period']['start']}'), 0)
           / {len(calendar['periods']['baseline']['weeks'])}.0 AS baseline_revenue
  FROM weekly GROUP BY traffic_source
)
SELECT traffic_source, current_revenue, comparison_revenue, baseline_revenue,
       current_revenue - baseline_revenue AS revenue_delta,
       (current_revenue - baseline_revenue)
         / NULLIF(SUM(current_revenue - baseline_revenue) OVER (), 0) AS contribution_share,
       SUM(current_revenue) OVER () AS current_value,
       SUM(comparison_revenue) OVER () AS comparison_value,
       SUM(baseline_revenue) OVER () AS baseline_8p_mean
FROM channels ORDER BY revenue_delta DESC"""
        return {"ok": True, "tables": self.schema, "glossary": dictionary["glossary"],
                "grains": dictionary["grains"], "periods": periods,
                "session_query_template": session_query,
                "revenue_attribution_query_template": revenue_query}

    def get_sessions(self, country: str) -> dict:
        """Query weekly sessions, purchase sessions and conversion by channel.

        Args:
            country: Country name from the question, e.g. Brazil or Brasil.

        Executes the validated session template in code; counts as one tool call.
        """
        info = self._schema_info()
        country = info["glossary"]["countries"]["aliases"].get(country, country)
        query = info["session_query_template"].replace("'{country}'", "?")
        return self._execute_sql(query, "get_sessions", [country])

    def run_sql(self, query: str) -> dict:
        """Run one aggregate SELECT against the snapshot. Prefer explicit columns.

        Args:
            query: DuckDB SELECT/CTE SQL. No writes, external files, private columns or table functions.

        Returns at most 100 rows and an evidence_id used by the code-filled report.
        """
        return self._execute_sql(query, "run_sql")

    def _execute_sql(self, query, tool, parameters=None):
        self._reserve()
        record = {"tool": tool, "evidence_id": f"Q{self.calls}", "query": query}
        if parameters is not None:
            record["parameters"] = parameters
        timer = Timer(15, self.con.interrupt)
        try:
            statements = self.con.extract_statements(query)
            if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
                raise ValueError("Only one SELECT/CTE statement is allowed.")
            tree = sqlglot.parse_one(query, read="duckdb")
            if tool == "run_sql" and any(table.name.lower() == "events" for table in tree.find_all(exp.Table)):
                raise ValueError("Use get_sessions(country) for session/conversion evidence; its SQL is executed by code.")
            ctes = {node.alias_or_name.lower() for node in tree.find_all(exp.CTE)}
            for table in tree.find_all(exp.Table):
                if not isinstance(table.this, exp.Identifier) or table.db or table.catalog:
                    raise ValueError("Only the supplied snapshot tables and CTEs are allowed.")
                if table.name.lower() not in set(self.schema) | ctes:
                    raise ValueError(f"Unknown table/CTE {table.name!r}. Define it in WITH in this same "
                                     "run_sql call, or use a supplied snapshot table. CTEs do not persist between calls.")
            for column in tree.find_all(exp.Column):
                if column.name.lower() in PRIVATE_COLUMNS:
                    raise ValueError("Private columns are unavailable.")
            timer.start()
            cursor = self.con.execute(query, parameters or [])
            names = [column[0] for column in cursor.description]
            raw = cursor.fetchmany(101)
            rows = [{name: value.isoformat() if isinstance(value, (date, datetime)) else value
                     for name, value in zip(names, row)} for row in raw[:100]]
            record.update(ok=True, rows=rows, truncated=len(raw) > 100)
            if not rows:
                record["hint"] = "No rows matched. Check literal filters against get_schema's glossary; inspect DISTINCT dimension values before retrying."
        except (duckdb.Error, ValueError, sqlglot.errors.ParseError) as error:
            record.update(ok=False, error=str(error))
        finally:
            timer.cancel()
        self.trace.append(record)
        return {**record, "remaining_calls": MAX_TOOL_CALLS - self.calls}

    def close(self):
        self.con.close()
