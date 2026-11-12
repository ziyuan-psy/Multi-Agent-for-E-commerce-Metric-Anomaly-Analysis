"""Referential / logical integrity checks for the base and every snapshot.

    py scripts/check_integrity.py            # all snapshots + base
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from load_snapshot import connect, lp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

CHECKS = {
    "order_items.order_id -> orders": "SELECT COUNT(*) FROM order_items oi LEFT JOIN orders o USING (order_id) WHERE o.order_id IS NULL",
    "order_items.user_id -> users": "SELECT COUNT(*) FROM order_items oi LEFT JOIN users u ON u.id = oi.user_id WHERE u.id IS NULL",
    "order_items.product_id -> products": "SELECT COUNT(*) FROM order_items oi LEFT JOIN products p ON p.id = oi.product_id WHERE p.id IS NULL",
    "order_items.inventory_item_id -> inventory_items": "SELECT COUNT(*) FROM order_items oi LEFT JOIN inventory_items ii ON ii.id = oi.inventory_item_id WHERE ii.id IS NULL",
    "inventory_item used once": "SELECT COUNT(*) FROM (SELECT inventory_item_id FROM order_items GROUP BY 1 HAVING COUNT(*) > 1)",
    "orders.user_id -> users": "SELECT COUNT(*) FROM orders o LEFT JOIN users u ON u.id = o.user_id WHERE u.id IS NULL",
    "events.user_id -> users": "SELECT COUNT(*) FROM events e LEFT JOIN users u ON u.id = e.user_id WHERE u.id IS NULL",
    "products.dc -> distribution_centers": "SELECT COUNT(*) FROM products p LEFT JOIN distribution_centers d ON d.id = p.distribution_center_id WHERE d.id IS NULL",
    "orders.num_of_item = #items": "SELECT COUNT(*) FROM orders o JOIN (SELECT order_id, COUNT(*) n FROM order_items GROUP BY 1) x USING (order_id) WHERE x.n <> o.num_of_item",
    "orders without items": "SELECT COUNT(*) FROM orders o LEFT JOIN order_items oi USING (order_id) WHERE oi.id IS NULL",
    "item status = order status": "SELECT COUNT(*) FROM order_items oi JOIN orders o USING (order_id) WHERE oi.status <> o.status",
    "item created_at = order created_at": "SELECT COUNT(*) FROM order_items oi JOIN orders o USING (order_id) WHERE oi.created_at <> o.created_at",
    "gender matches department": "SELECT COUNT(*) FROM order_items oi JOIN users u ON u.id = oi.user_id JOIN products p ON p.id = oi.product_id WHERE (u.gender = 'F') <> (p.department = 'Women')",
    "timestamps ordered": "SELECT COUNT(*) FROM order_items WHERE shipped_at < created_at OR delivered_at < shipped_at OR returned_at < delivered_at",
    "status vs timestamps": """SELECT COUNT(*) FROM order_items WHERE
        (status = 'Cancelled' AND (shipped_at IS NOT NULL OR delivered_at IS NOT NULL OR returned_at IS NOT NULL))
     OR (status = 'Complete' AND (delivered_at IS NULL OR returned_at IS NOT NULL))
     OR (status = 'Returned' AND returned_at IS NULL)""",
    "sold inventory only for non-cancelled items": "SELECT COUNT(*) FROM order_items oi JOIN inventory_items ii ON ii.id = oi.inventory_item_id WHERE (oi.status = 'Cancelled') = (ii.sold_at IS NOT NULL)",
    "users created before first event": "SELECT COUNT(*) FROM events e JOIN users u ON u.id = e.user_id WHERE u.created_at > e.created_at",
    "orders inside data window": "SELECT COUNT(*) FROM orders WHERE created_at < TIMESTAMP '2026-07-20' OR created_at >= TIMESTAMP '2026-11-09'",
    "sessions inside data window": "SELECT COUNT(*) FROM events WHERE created_at < TIMESTAMP '2026-07-20' OR created_at >= TIMESTAMP '2026-11-09'",
    "one purchase event per order (count match)": "SELECT ABS((SELECT COUNT(*) FROM events WHERE event_type = 'purchase') - (SELECT COUNT(*) FROM orders))",
    "purchase sessions have a cart event": "SELECT COUNT(*) FROM (SELECT session_id FROM events GROUP BY 1 HAVING MAX(event_type = 'purchase')::INT = 1 AND MAX(event_type = 'cart')::INT = 0)",
    "unique ids": "SELECT (SELECT COUNT(*) - COUNT(DISTINCT id) FROM events) + (SELECT COUNT(*) - COUNT(DISTINCT id) FROM order_items) + (SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders) + (SELECT COUNT(*) - COUNT(DISTINCT id) FROM inventory_items)",
    "session single user/browser/source": "SELECT COUNT(*) FROM (SELECT session_id FROM events GROUP BY 1 HAVING COUNT(DISTINCT user_id) > 1 OR COUNT(DISTINCT browser) > 1 OR COUNT(DISTINCT traffic_source) > 1)",
}


def main() -> int:
    dirs = [ROOT / "data" / "base"] + sorted(p for p in lp(ROOT / "data" / "snapshots").iterdir() if p.is_dir())
    bad = 0
    print(f"{'snapshot':22s} " + " ".join(f"{i:>2d}" for i in range(1, len(CHECKS) + 1)))
    for d in dirs:
        name = d.name
        con = connect(Path(str(d).replace("\\\\?\\", "")))
        res = [con.execute(q).fetchone()[0] for q in CHECKS.values()]
        con.close()
        bad += sum(1 for r in res if r)
        print(f"{name:22s} " + " ".join(f"{'ok' if r == 0 else '!!':>2s}" for r in res))
        for (k, _), r in zip(CHECKS.items(), res):
            if r:
                print(f"    !! {k}: {r}")
    print("\nchecks:")
    for i, k in enumerate(CHECKS, 1):
        print(f"  {i:2d}. {k}")
    print(f"\nviolations: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
