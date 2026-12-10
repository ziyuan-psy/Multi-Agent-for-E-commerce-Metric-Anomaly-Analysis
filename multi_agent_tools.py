"""Local read-only tools for the isolated two-agent Investigator."""
from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path
from threading import Timer

import duckdb
import sqlglot
from sqlglot import exp
import yaml

MAX_TOOL_CALLS = max(0, min(15, int(os.environ.get("DEMO_TOOL_LIMIT", "15"))))
PRIVATE_COLUMNS = {
    "first_name", "last_name", "email", "street_address", "postal_code",
    "ip_address", "user_geom", "distribution_center_geom", "latitude", "longitude",
}


class BudgetExceeded(RuntimeError):
    pass


class QueryTools:
    def __init__(self, database: Path, enable_cache: bool = False):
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
        self._sql_cache = {} if enable_cache else None  # No change to existing baselines.

    def _reserve(self):
        if self.calls >= MAX_TOOL_CALLS:
            raise BudgetExceeded("Tool-call budget reached; return partial findings.")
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
                "browser_session_query_template": session_query.replace("s.session_source", "s.browser"),
                "revenue_attribution_query_template": revenue_query}

    def _revenue_query(self, query, tool, country, department):
        info = self._schema_info()
        country = info["glossary"]["countries"]["aliases"].get(country, country)
        parameters = [country] if country else []
        if not country:
            query = query.replace("u.country = ?", "TRUE")
        if department:
            if "JOIN products p" not in query:
                query = query.replace("JOIN users u ON u.id = oi.user_id",
                                      "JOIN users u ON u.id = oi.user_id JOIN products p ON p.id = oi.product_id")
            query = query.replace("WHERE ", "WHERE p.department = ? AND ", 1)
            parameters.insert(0, department)
        result = self._execute_sql(query, tool, parameters)
        scope = {"scope_country": country or None, "scope_department": department or None}
        result.update(scope)
        self.trace[-1].update(scope)
        return result

    def get_revenue(self, country: str = "", department: str = "") -> dict:
        """Query overall and channel revenue with the same eight-week baseline.

        Args:
            country: Country from the original question, using the glossary.
            department: Product department (Men or Women); empty means all departments.

        Code executes the supplied template. Baselines exclude the current week
        and divide the eight complete weeks by eight. Counts as one tool call.
        """
        info = self._schema_info()
        query = info["revenue_attribution_query_template"].replace("'{country}'", "?")
        result = self._revenue_query(query, "get_revenue", country, department)
        if result["ok"] and result["rows"]:
            row = result["rows"][0]
            baseline = row["baseline_8p_mean"]
            if baseline > 0:
                change = row["current_value"] / baseline - 1
                result["headline_check"] = {"metric": "revenue", "change_vs_eight_week_mean": change,
                                            "threshold": .05, "anomaly_exists": abs(change) > .05}
                self.trace[-1]["headline_check"] = result["headline_check"]
        return result

    def get_revenue_decomposition(self, country: str = "", department: str = "") -> dict:
        """Explain revenue as orders x units_per_order x avg_unit_price.

        Args:
            country: Country from the original question, using the glossary.
            department: Product department (Men or Women); empty means all departments.

        Returns nine weekly rows and code-computed current/comparison/eight-week
        means. Non-cancelled item rows define orders, units and revenue consistently.
        Read factor_changes and dominant_component before selecting the mechanism.
        Counts as one call in the same fifteen-call budget.
        """
        info = self._schema_info()
        periods = info["periods"]
        query = f"""WITH weekly AS (
  SELECT DATE_TRUNC('week', oi.created_at) AS week_start,
         COUNT(DISTINCT CASE WHEN oi.status <> 'Cancelled' THEN oi.order_id END) AS orders,
         COUNT(CASE WHEN oi.status <> 'Cancelled' THEN 1 END) AS units,
         SUM(CASE WHEN oi.status <> 'Cancelled' THEN oi.sale_price ELSE 0 END) AS revenue
  FROM order_items oi JOIN users u ON u.id = oi.user_id
  WHERE u.country = ? AND oi.created_at >= TIMESTAMP '{periods['baseline']['start']}'
    AND oi.created_at < TIMESTAMP '{periods['current_period']['end_exclusive']}'
  GROUP BY 1
)
SELECT *, units * 1.0 / NULLIF(orders, 0) AS units_per_order,
       revenue / NULLIF(units, 0) AS avg_unit_price,
       revenue / NULLIF(orders, 0) AS aov
FROM weekly ORDER BY week_start"""
        result = self._revenue_query(query, "get_revenue_decomposition", country, department)
        if result["ok"] and result["rows"]:
            rows = {row["week_start"][:10]: row for row in result["rows"]}
            current = rows.get(periods["current_period"]["start"])
            comparison = rows.get(periods["comparison_period"]["start"])
            baseline = [row for week, row in rows.items() if periods["baseline"]["start"] <= week < periods["current_period"]["start"]]
            if (len(baseline) == 8 and current and comparison
                    and all(row["orders"] > 0 and row["units"] > 0 for row in result["rows"])):
                summary = {metric: {"current": current[metric], "comparison": comparison[metric],
                                   "baseline": sum(row[metric] for row in baseline) / 8}
                           for metric in ("revenue", "orders", "units", "units_per_order", "avg_unit_price", "aov")}
                # Ratios of baseline totals keep the multiplicative identity exact.
                reference = {"orders": summary["orders"]["baseline"],
                             "units_per_order": sum(row["units"] for row in baseline) / sum(row["orders"] for row in baseline),
                             "avg_unit_price": sum(row["revenue"] for row in baseline) / sum(row["units"] for row in baseline)}
                changes = {metric: current[metric] / value - 1 for metric, value in reference.items() if value > 0}
                if len(changes) == 3:
                    choose = min if current["revenue"] < summary["revenue"]["baseline"] else max
                    result.update(period_summary=summary, identity_reference=reference, factor_changes=changes,
                                  dominant_component=choose(changes, key=changes.get))
                    self.trace[-1].update({key: result[key] for key in ("period_summary", "identity_reference", "factor_changes", "dominant_component")})
        return result

    def get_category_revenue(self, country: str = "", department: str = "") -> dict:
        """Query category revenue, non-cancelled units and average selling price.

        Uses the original country/department and the same eight prior weeks.
        Revenue and units baselines divide eight-week totals by eight; the price
        baseline averages weekly revenue / units. Rank by revenue_delta, then
        inspect that category's own price change to distinguish price from volume.
        Returns all categories in one read-only call within the fifteen-call budget.
        """
        periods = self._schema_info()["periods"]
        query = f"""WITH weekly AS (
  SELECT DATE_TRUNC('week', oi.created_at) AS week_start, p.category,
    SUM(CASE WHEN oi.status <> 'Cancelled' THEN oi.sale_price ELSE 0 END) AS revenue,
    COUNT(CASE WHEN oi.status <> 'Cancelled' THEN 1 END) AS units
  FROM order_items oi JOIN users u ON u.id = oi.user_id JOIN products p ON p.id = oi.product_id
  WHERE u.country = ? AND oi.created_at >= TIMESTAMP '{periods['baseline']['start']}'
    AND oi.created_at < TIMESTAMP '{periods['current_period']['end_exclusive']}'
  GROUP BY 1, 2
), categories AS (
  SELECT category,
    COALESCE(SUM(revenue) FILTER (WHERE week_start = TIMESTAMP '{periods['current_period']['start']}'), 0) AS current_revenue,
    COALESCE(SUM(revenue) FILTER (WHERE week_start = TIMESTAMP '{periods['comparison_period']['start']}'), 0) AS comparison_revenue,
    COALESCE(SUM(revenue) FILTER (WHERE week_start < TIMESTAMP '{periods['current_period']['start']}'), 0) / 8.0 AS baseline_revenue,
    COALESCE(SUM(units) FILTER (WHERE week_start = TIMESTAMP '{periods['current_period']['start']}'), 0) AS current_units,
    COALESCE(SUM(units) FILTER (WHERE week_start = TIMESTAMP '{periods['comparison_period']['start']}'), 0) AS comparison_units,
    COALESCE(SUM(units) FILTER (WHERE week_start < TIMESTAMP '{periods['current_period']['start']}'), 0) / 8.0 AS baseline_units,
    AVG(revenue / NULLIF(units, 0)) FILTER (WHERE week_start < TIMESTAMP '{periods['current_period']['start']}') AS baseline_avg_unit_price,
    COUNT(*) FILTER (WHERE week_start < TIMESTAMP '{periods['current_period']['start']}' AND units > 0) AS baseline_price_weeks
  FROM weekly GROUP BY category
), prices AS (
  SELECT *, current_revenue / NULLIF(current_units, 0) AS current_avg_unit_price,
    comparison_revenue / NULLIF(comparison_units, 0) AS comparison_avg_unit_price,
    current_revenue - baseline_revenue AS revenue_delta
  FROM categories
)
SELECT *, current_avg_unit_price / NULLIF(baseline_avg_unit_price, 0) - 1 AS price_change_vs_baseline,
  current_units / NULLIF(baseline_units, 0) - 1 AS units_change_vs_baseline
FROM prices ORDER BY revenue_delta, category"""
        return self._revenue_query(query, "get_category_revenue", country, department)

    def get_return_rates(self, dimension: str = "overall", country: str = "",
                         department: str = "") -> dict:
        """Query return rates for the overall population, categories or countries.

        Returns are Returned items divided by non-Cancelled items, by item week.
        Baselines average the eight prior weekly rates, excluding the current week.
        Each call executes one read-only query and shares the fifteen-call budget.
        """
        return self._get_rates("return_rate", dimension, country, department)

    def get_conversion_rates(self, dimension: str = "overall", country: str = "") -> dict:
        """Query overall, session-source or browser conversion and traffic weights.

        Deduplicates events into sessions before counting purchase sessions.
        Empty country means all countries. Baselines average eight prior weeks.
        Channel rate_effect measures own-rate change; mix_effect measures changed
        traffic weights. Each call consumes one slot in the fifteen-call budget.
        """
        return self._get_rates("conversion_rate", dimension, country)

    def get_shipping_times(self, dimension: str = "overall", country: str = "") -> dict:
        """Query average shipping days overall or by distribution_center.

        Uses the dictionary's order-item timestamps and second differences / 86400.
        Baselines average the eight complete weekly values before the current week.
        Empty country covers the whole site. One read-only call shares the tool budget.
        """
        return self._get_rates("avg_ship_days", dimension, country)

    def get_orders(self, country: str = "") -> dict:
        """Query non-cancelled orders in the original country, or site-wide when empty.

        Returns nine weekly counts with current/comparison/eight-prior-week headline
        values. The dictionary fixes order grain, status and creation timestamps.
        One read-only query consumes one tool call; week-over-week is descriptive.
        """
        return self._get_counts("orders", country)

    def get_units(self, country: str = "") -> dict:
        """Query non-cancelled sold item counts in the original population."""
        return self._get_counts("units", country)

    def get_session_counts(self, country: str = "") -> dict:
        """Query distinct weekly sessions in the original country population."""
        return self._get_counts("sessions", country)

    def _get_counts(self, metric: str, country: str) -> dict:
        if metric not in ("orders", "units", "sessions"):
            raise ValueError("Unsupported count metric.")
        info = self._schema_info()
        dictionary = yaml.safe_load((Path(__file__).parent / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        definition = dictionary["metrics"][metric]
        grain, periods = info["grains"][definition["grain"]], info["periods"]
        country = info["glossary"]["countries"]["aliases"].get(country, country)
        start = date.fromisoformat(periods["baseline"]["start"])
        weeks = ", ".join(f"(DATE '{start + timedelta(weeks=i)}')" for i in range(9))
        query = f"""WITH weekly AS (
  SELECT DATE_TRUNC('week', {grain['time_column']}) AS week_start,
    {definition['numerator']} AS {metric}
  FROM {grain['from']}
  WHERE {grain['time_column']} >= TIMESTAMP '{periods['baseline']['start']}'
    AND {grain['time_column']} < TIMESTAMP '{periods['current_period']['end_exclusive']}'
    {'AND u.country = ?' if country else ''}
  GROUP BY 1
), weeks(week_start) AS (VALUES {weeks}), grid AS (
  SELECT w.week_start, COALESCE(x.{metric}, 0) AS {metric} FROM weeks w LEFT JOIN weekly x USING (week_start)
)
SELECT week_start, {metric},
  MAX({metric}) FILTER (WHERE week_start = DATE '{periods['current_period']['start']}') OVER () AS current_value,
  MAX({metric}) FILTER (WHERE week_start = DATE '{periods['comparison_period']['start']}') OVER () AS comparison_value,
  AVG({metric}) FILTER (WHERE week_start < DATE '{periods['current_period']['start']}') OVER () AS baseline_8p_mean
FROM grid ORDER BY week_start"""
        result = self._execute_sql(query, "get_session_counts" if metric == "sessions" else f"get_{metric}",
                                   [country] if country else [])
        metadata = {"metric": metric, "scope_country": country or None, "dimension": "overall"}
        if result["ok"] and result["rows"] and result["rows"][0]["baseline_8p_mean"] > 0:
            row = result["rows"][0]
            change = row["current_value"] / row["baseline_8p_mean"] - 1
            threshold = dictionary["anomaly_definition"]["threshold"]
            metadata["headline_check"] = {"metric": metric, "change_vs_eight_week_mean": change,
                                          "threshold": threshold, "anomaly_exists": abs(change) > threshold}
        result.update(metadata)
        self.trace[-1].update(metadata)
        return result

    def get_cancel_rates(self, dimension: str = "overall", country: str = "",
                         traffic_source: str = "") -> dict:
        """Query order cancellation rates overall or by country.

        Counts Cancelled orders / all orders, bucketed by orders.created_at.
        Baselines average eight complete prior weekly rates. Empty country covers
        the whole site. Each read-only query consumes one tool call.
        """
        return self._get_rates("cancel_rate", dimension, country, traffic_source=traffic_source)

    def get_aov(self, country: str = "") -> dict:
        """Query weekly average order value for the original country population."""
        return self._get_rates("aov", "overall", country)

    def get_delivery_times(self, dimension: str = "overall", country: str = "") -> dict:
        """Query delivery days overall or by distribution center."""
        return self._get_rates("avg_delivery_days", dimension, country)

    def _get_rates(self, metric, dimension, country, department="", traffic_source=""):
        conversion = metric == "conversion_rate"
        shipping = metric in ("avg_ship_days", "avg_delivery_days")
        cancellation = metric == "cancel_rate"
        aov = metric == "aov"
        tool = ("get_cancel_rates" if cancellation else
                "get_delivery_times" if metric == "avg_delivery_days" else
                "get_shipping_times" if shipping else "get_aov" if aov else
                "get_conversion_rates" if conversion else "get_return_rates")
        dimensions = (("overall", "country") if cancellation else
                      ("overall", "distribution_center") if shipping else
                      ("overall",) if aov else
                      ("overall", "session_source", "browser") if conversion else
                      ("overall", "category", "country"))
        if dimension not in dimensions:
            self._reserve()
            record = {"tool": tool, "evidence_id": f"Q{self.calls}", "ok": False,
                      "error": "dimension must be " + ", ".join(dimensions) + "."}
            self.trace.append(record)
            return {**record, "remaining_calls": MAX_TOOL_CALLS - self.calls}
        info = self._schema_info()
        country = info["glossary"]["countries"]["aliases"].get(country, country)
        periods = info["periods"]
        start = date.fromisoformat(periods["baseline"]["start"])
        weeks = ", ".join(f"(DATE '{start + timedelta(weeks=i)}')" for i in range(9))
        member = {"overall": "'Overall'", "category": "p.category", "country": "u.country", "session_source": "s.session_source", "browser": "s.browser", "distribution_center": "dc.name"}[dimension]
        joins = " JOIN products p ON p.id = oi.product_id" if dimension == "category" or department else ""
        if country or dimension == "country":
            joins += " JOIN users u ON u.id = oi.user_id"
        country_filter = " AND u.country = ?" if country else ""
        department_filter = " AND p.department = ?" if department else ""
        traffic_filter = " AND u.traffic_source = ?" if traffic_source else ""
        column = "scope" if dimension == "overall" else dimension
        source = "order_items oi" + joins
        time_column = "oi.created_at"
        numerator = "SUM(CASE WHEN oi.status = 'Returned' THEN 1 ELSE 0 END)"
        denominator = "COUNT(CASE WHEN oi.status <> 'Cancelled' THEN 1 END)"
        if conversion:
            source = info["grains"]["session"]["from"]
            time_column, numerator, denominator = "s.session_start", "SUM(s.has_purchase)", "COUNT(*)"
        if shipping or cancellation or aov:
            definition = yaml.safe_load((Path(__file__).parent / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))["metrics"][metric]
            grain = info["grains"][definition["grain"]]
            source, time_column = ("order_items oi" + joins, "oi.created_at") if aov else (grain["from"], grain["time_column"])
            numerator, denominator = definition["numerator"], definition["denominator"]
        coverage = (f", COUNT(*) FILTER (WHERE week_start < DATE '{periods['current_period']['start']}' AND denominator > 0) AS baseline_observed_weeks"
                    if shipping or cancellation else "")
        query = f"""WITH weekly AS (
  SELECT DATE_TRUNC('week', {time_column}) AS week_start, {member} AS member,
         {numerator} AS numerator, {denominator} AS denominator
  FROM {source}
  WHERE {time_column} >= TIMESTAMP '{periods['baseline']['start']}'
    AND {time_column} < TIMESTAMP '{periods['current_period']['end_exclusive']}'{country_filter}{department_filter}{traffic_filter}
  GROUP BY 1, 2
), weeks(week_start) AS (VALUES {weeks}), members AS (
  SELECT DISTINCT member FROM weekly
), grid AS (
  SELECT w.week_start, m.member, COALESCE(x.numerator, 0) AS numerator,
         COALESCE(x.denominator, 0) AS denominator
  FROM weeks w CROSS JOIN members m LEFT JOIN weekly x
    ON x.week_start = w.week_start AND x.member = m.member
), periods AS (
  SELECT member,
    SUM(numerator) FILTER (WHERE week_start = DATE '{periods['current_period']['start']}') AS current_numerator,
    SUM(denominator) FILTER (WHERE week_start = DATE '{periods['current_period']['start']}') AS current_denominator,
    SUM(numerator) FILTER (WHERE week_start = DATE '{periods['comparison_period']['start']}') AS comparison_numerator,
    SUM(denominator) FILTER (WHERE week_start = DATE '{periods['comparison_period']['start']}') AS comparison_denominator,
    AVG(numerator) FILTER (WHERE week_start < DATE '{periods['current_period']['start']}') AS baseline_numerator,
    AVG(denominator) FILTER (WHERE week_start < DATE '{periods['current_period']['start']}') AS baseline_denominator,
    AVG(numerator * 1.0 / NULLIF(denominator, 0)) FILTER
      (WHERE week_start < DATE '{periods['current_period']['start']}') AS baseline_8p_mean{coverage}
  FROM grid GROUP BY member
), rates AS (
  SELECT *, current_numerator * 1.0 / NULLIF(current_denominator, 0) AS current_value,
    comparison_numerator * 1.0 / NULLIF(comparison_denominator, 0) AS comparison_value,
    current_denominator * 1.0 / NULLIF(SUM(current_denominator) OVER (), 0) AS current_weight,
    comparison_denominator * 1.0 / NULLIF(SUM(comparison_denominator) OVER (), 0) AS comparison_weight,
    baseline_denominator / NULLIF(SUM(baseline_denominator) OVER (), 0) AS baseline_weight
  FROM periods
)
SELECT member AS {column}, current_numerator, current_denominator,
  comparison_numerator, comparison_denominator, baseline_numerator, baseline_denominator,
  current_value, comparison_value, baseline_8p_mean{', baseline_observed_weeks' if shipping or cancellation else ''}, current_weight, comparison_weight, baseline_weight,
  current_weight * (current_value - baseline_8p_mean) AS rate_effect,
  (current_weight - baseline_weight) * (baseline_8p_mean - SUM(baseline_weight * baseline_8p_mean) OVER ()) AS mix_effect
FROM rates ORDER BY member"""
        result = self._execute_sql(query, tool, ([country] if country else []) + ([department] if department else [])
                                   + ([traffic_source] if traffic_source else []))
        metadata = {"metric": metric, "scope_country": country or None,
                    "scope_department": department or None,
                    "scope_traffic_source": traffic_source or None, "dimension": dimension}
        result.update(metadata)
        self.trace[-1].update(metadata)
        if result["ok"] and result["rows"]:
            if dimension == "overall":
                row = result["rows"][0]
                if row["baseline_8p_mean"]:
                    change = row["current_value"] / row["baseline_8p_mean"] - 1
                    metadata = {"headline_check": {"metric": metric, "change_vs_eight_week_mean": change,
                                                   "threshold": .05, "anomaly_exists": abs(change) > .05}}
            else:
                rows = [row for row in result["rows"] if row["rate_effect"] is not None and row["mix_effect"] is not None]
                if rows:
                    net = sum(row["rate_effect"] + row["mix_effect"] for row in rows)
                    leader = (max if net >= 0 else min)(rows, key=lambda row: row["rate_effect"] + row["mix_effect"])
                    metadata = {"dominant_member": leader[column],
                                "effect_basis": "Rate and mix effects use current weights and an eight-week weighted-rate reference."}
                    if conversion:
                        rate, mix = (sum(row[key] for row in rows) for key in ("rate_effect", "mix_effect"))
                        metadata.update(rate_effect=rate, mix_effect=mix,
                                        mechanism="mix_shift" if abs(mix) > abs(rate) else "funnel_conversion_drop",
                                        own_rate_declines=[row[column] for row in rows if row["baseline_8p_mean"] > 0
                                                           and row["current_value"] / row["baseline_8p_mean"] - 1 < -.05])
            result.update(metadata)
            self.trace[-1].update(metadata)
        return result

    def get_sessions(self, country: str = "", dimension: str = "session_source") -> dict:
        """Query weekly sessions, purchase sessions and conversion by channel or browser.

        Args:
            country: Country name, e.g. Brazil or Brasil; empty or 'all countries' means site-wide.
            dimension: session_source (acquisition channel, default) or browser.

        Executes the validated session template in code; counts as one tool call.
        """
        if dimension not in ("session_source", "browser"):
            self._reserve()
            record = {"tool": "get_sessions", "evidence_id": f"Q{self.calls}", "ok": False,
                      "error": "dimension must be session_source or browser."}
            self.trace.append(record)
            return {**record, "remaining_calls": MAX_TOOL_CALLS - self.calls}
        info = self._schema_info()
        if country.strip().casefold() == "all countries":
            country = ""
        country = info["glossary"]["countries"]["aliases"].get(country, country)
        template = "browser_session_query_template" if dimension == "browser" else "session_query_template"
        query = info[template].replace("'{country}'", "?")
        if not country:
            query = query.replace("u.country = ?", "TRUE")
        result = self._execute_sql(query, "get_sessions", [country] if country else [])
        result["scope_country"] = country or None
        self.trace[-1]["scope_country"] = country or None
        if result["ok"] and result["rows"]:
            periods = info["periods"]
            summary = []
            for member in sorted({row[dimension] for row in result["rows"]}):
                rows = {row["week_start"][:10]: row for row in result["rows"] if row[dimension] == member}
                current = rows.get(periods["current_period"]["start"], {})
                comparison = rows.get(periods["comparison_period"]["start"], {})
                baseline = [row for week, row in rows.items()
                            if periods["baseline"]["start"] <= week < periods["current_period"]["start"]]
                item = {dimension: member}
                for measure in ("sessions", "conversion_rate"):
                    mean = sum(row[measure] for row in baseline) / 8 if len(baseline) == 8 else None
                    item.update({f"current_{measure}": current.get(measure),
                                 f"comparison_{measure}": comparison.get(measure), f"baseline_{measure}": mean,
                                 f"{measure}_change_vs_baseline": current[measure] / mean - 1 if mean and measure in current else None})
                summary.append(item)
            result["period_summary"] = summary
            self.trace[-1]["period_summary"] = summary
        return result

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
        cache_key = (query, json.dumps(parameters, sort_keys=True, default=str))
        if self._sql_cache is not None and cache_key in self._sql_cache:
            cached = deepcopy(self._sql_cache[cache_key])
            record.update({key: cached[key] for key in ("ok", "rows", "truncated")})
            record["cached_from"] = cached["evidence_id"]
            self.trace.append(record)
            return {**record, "remaining_calls": MAX_TOOL_CALLS - self.calls}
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
            if self._sql_cache is not None:
                self._sql_cache[cache_key] = deepcopy(record)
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
