"""Synthetic TheLook-schema generator + anomaly injection primitives.

Why synthetic facts instead of a raw TheLook export?
  The public TheLook fact tables grow 3-5% week over week and a single country's
  weekly revenue swings by more than 5% from noise alone, so the project's anomaly
  rule ("current period deviates > 5% from the mean of the last 8 periods") would
  fire almost every week. We keep TheLook's schema, dimension data (real products,
  distribution centers, geo, names) and business conventions, but regenerate the
  fact tables (orders / order_items / inventory_items / events / users) with a
  quiet, controlled baseline. Anomalies are then injected on top, so every case
  has a known ground truth.

Low-noise trick: categorical attributes are assigned with golden-ratio
(low-discrepancy) sequences over rows sorted by the key analysis dimensions, so
every contiguous slice (a country, a channel, a category...) receives almost
exactly the intended share. Rates and averages therefore stay stable at the
slice level instead of carrying binomial noise.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF_DIR = ROOT / "reference"

# ----------------------------------------------------------------------------
# Calendar
# ----------------------------------------------------------------------------
SEED = 20261111
WEEK0 = pd.Timestamp("2026-07-20")            # Monday, ISO 2026-W30
N_WEEKS = 16                                  # 2026-W30 .. 2026-W45
WEEKS = [WEEK0 + pd.Timedelta(weeks=i) for i in range(N_WEEKS)]
CURRENT_WEEK = pd.Timestamp("2026-11-02")     # "this week" / last_week   (2026-W45)
COMPARISON_WEEK = pd.Timestamp("2026-10-26")  # "last week" / previous_week (2026-W44)
DATA_END = WEEKS[-1] + pd.Timedelta(days=7)   # 2026-11-09 00:00 (exclusive)
HOUR = pd.Timedelta(hours=1)
DAY = pd.Timedelta(days=1)

# ----------------------------------------------------------------------------
# Baseline business parameters (calibrated to TheLook proportions)
# ----------------------------------------------------------------------------
BASE_WEEKLY_ORDERS = 2400
WEEKLY_GROWTH = 0.002          # +0.2%/week -> current week sits ~+0.9% above its 8-week mean
WEEK_NOISE_SD = 0.004
CELL_NOISE_SD = 0.008          # per (week, country, channel)

COUNTRY_SHARE = {
    "China": 0.338, "United States": 0.226, "Brasil": 0.147, "South Korea": 0.053,
    "France": 0.048, "United Kingdom": 0.045, "Germany": 0.042, "Spain": 0.040,
    "Japan": 0.024, "Australia": 0.022, "Belgium": 0.012, "Poland": 0.003,
}
CHANNEL_MIX_DEFAULT = {"Search": .62, "Organic": .15, "Facebook": .10, "Email": .08, "Display": .05}
CHANNEL_MIX = {
    "Brasil": {"Search": .45, "Facebook": .25, "Organic": .14, "Email": .09, "Display": .07},
    "United States": {"Search": .60, "Organic": .15, "Facebook": .11, "Email": .09, "Display": .05},
    "China": {"Search": .66, "Organic": .17, "Facebook": .05, "Email": .07, "Display": .05},
}
# users.traffic_source (acquisition channel) -> events.traffic_source (session source)
SESSION_SOURCE = {"Search": "Adwords", "Organic": "Organic", "Facebook": "Facebook",
                  "Email": "Email", "Display": "YouTube"}
# purchase sessions / all sessions, by session source
SESSION_CVR = {"Adwords": .30, "Organic": .35, "Email": .40, "Facebook": .25, "YouTube": .12}
ABANDON_SHARE = 0.40           # share of non-purchase sessions that reach the cart
BROWSER_MIX = {"Chrome": .50, "Safari": .20, "Firefox": .20, "IE": .05, "Other": .05}
NUM_ITEMS_MIX = {1: .70, 2: .20, 3: .05, 4: .05}
CANCEL_RATE = 0.12             # order level, share of all orders
RETURN_RATE = 0.08             # share of non-cancelled orders
HANDLING_HOURS = 72            # created -> shipped ~ U(0, 72h), mean 1.5 days
TRANSIT_HOURS = 120            # shipped -> delivered ~ U(0, 120h), mean 2.5 days
RETURN_LAG_HOURS = 72          # delivered -> returned ~ U(0, 72h)
N_USERS = 20000
UNSOLD_INVENTORY_SHARE = 0.15

# Known business-calendar effects that live in the shared base (see business_calendar.yaml)
CALENDAR_EFFECTS = [
    {"name": "China Double-11 pre-sale", "country": "China", "week": "2026-10-26", "factor": 1.08},
]

# low-discrepancy steps (different irrationals so sequences do not lock together)
A_PHI = (math.sqrt(5) - 1) / 2
A_SQ2 = math.sqrt(2) - 1
A_SQ3 = math.sqrt(3) - 1
A_SQ7 = math.sqrt(7) - 2
A_E = math.e - 2
A_PI = math.pi - 3

ORDER_COLS = ["order_id", "user_id", "status", "gender", "created_at", "returned_at",
              "shipped_at", "delivered_at", "num_of_item"]
ITEM_COLS = ["id", "order_id", "user_id", "product_id", "inventory_item_id", "status",
             "created_at", "shipped_at", "delivered_at", "returned_at", "sale_price"]
INV_COLS = ["id", "product_id", "created_at", "sold_at", "cost", "product_category",
            "product_name", "product_brand", "product_retail_price", "product_department",
            "product_sku", "product_distribution_center_id"]
EVENT_COLS = ["id", "user_id", "sequence_number", "session_id", "created_at", "ip_address",
              "city", "state", "postal_code", "browser", "traffic_source", "uri", "event_type"]
USER_COLS = ["id", "first_name", "last_name", "email", "age", "gender", "state",
             "street_address", "postal_code", "city", "country", "latitude", "longitude",
             "traffic_source", "created_at", "user_geom"]
PRODUCT_COLS = ["id", "cost", "category", "name", "brand", "retail_price", "department",
                "sku", "distribution_center_id"]
DC_COLS = ["id", "name", "latitude", "longitude", "distribution_center_geom"]


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def channel_mix(country: str) -> dict:
    return CHANNEL_MIX.get(country, CHANNEL_MIX_DEFAULT)


def calendar_factor(country: str, week: pd.Timestamp) -> float:
    f = 1.0
    for ev in CALENDAR_EFFECTS:
        if ev["country"] == country and pd.Timestamp(ev["week"]) == week:
            f *= ev["factor"]
    return f


def golden_u(df: pd.DataFrame, group_cols: list, sort_cols: list, rng, alpha=A_PHI,
             antithetic: bool = False) -> np.ndarray:
    """Low-discrepancy u in [0,1) per row: rows are sorted by group+sort keys and
    each group walks frac(offset + alpha*k). Any contiguous run of the sort order
    receives a near-exact share of every label interval. antithetic=True pairs
    draws as (u, 1-u), which cancels most of the error when u feeds a monotone
    quantile function (e.g. price-sorted product lists)."""
    n = len(df)
    if n == 0:
        return np.zeros(0)
    keys = pd.DataFrame({f"k{i}": df[c].to_numpy() for i, c in enumerate(group_cols + sort_cols)})
    keys["_r"] = rng.random(n)
    keys["_pos"] = np.arange(n)
    keys = keys.sort_values(list(keys.columns[:-1]), kind="mergesort")
    gk = [f"k{i}" for i in range(len(group_cols))]
    if gk:
        g = keys.groupby(gk, sort=False)
        rank = g.cumcount().to_numpy()
        code = g.ngroup().to_numpy()
    else:
        rank = np.arange(n)
        code = np.zeros(n, dtype=int)
    offs = rng.random(code.max() + 1)[code]
    if antithetic:
        u = (offs + alpha * (rank // 2)) % 1.0
        u = np.where(rank % 2 == 1, 1.0 - u - 1e-12, u)
    else:
        u = (offs + alpha * rank) % 1.0
    out = np.empty(n)
    out[keys["_pos"].to_numpy()] = u
    return out


def labels_from_u(u: np.ndarray, mix: dict) -> np.ndarray:
    labels = list(mix.keys())
    cum = np.cumsum(list(mix.values()), dtype=float)
    cum /= cum[-1]
    idx = np.minimum(np.searchsorted(cum, u, side="right"), len(labels) - 1)
    return np.asarray(labels, dtype=object)[idx]


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s).lower())


def floor_s(ts: pd.Series) -> pd.Series:
    return ts.dt.floor("s")


def rand_ips(rng, n: int) -> np.ndarray:
    a = rng.integers(1, 224, n); b = rng.integers(0, 256, n)
    c = rng.integers(0, 256, n); d = rng.integers(1, 255, n)
    return np.array([f"{w}.{x}.{y}.{z}" for w, x, y, z in zip(a, b, c, d)], dtype=object)


def rand_session_ids(rng, n: int) -> np.ndarray:
    raw = rng.integers(0, 2**63 - 1, size=(n, 2), dtype=np.int64)
    out = []
    for hi, lo in raw:
        h = f"{int(hi):016x}{int(lo):016x}"
        h = h[:12] + "4" + h[13:16] + "89ab"[int(h[16], 16) % 4] + h[17:]
        out.append(f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}")
    return np.array(out, dtype=object)


def in_week_time(week: pd.Timestamp, u: np.ndarray, margin=HOUR) -> pd.Series:
    span = (pd.Timedelta(days=7) - 2 * margin).total_seconds()
    return pd.Series(pd.to_datetime(week) + margin + pd.to_timedelta(np.floor(u * span), unit="s"))


# ----------------------------------------------------------------------------
# reference data
# ----------------------------------------------------------------------------
@dataclass
class Reference:
    products: pd.DataFrame
    dcs: pd.DataFrame
    geo: pd.DataFrame
    names: dict
    cat_mix: pd.DataFrame


def load_reference() -> Reference:
    products = pd.read_csv(REF_DIR / "products_sample.csv", dtype={"sku": str})
    dcs = pd.read_csv(REF_DIR / "distribution_centers.csv")
    dcs["distribution_center_geom"] = [f"POINT({lo:.4f} {la:.4f})" for la, lo in zip(dcs.latitude, dcs.longitude)]
    geo = pd.read_csv(REF_DIR / "geo.csv", dtype={"postal_code": str})
    names = json.loads((REF_DIR / "names.json").read_text(encoding="utf-8"))
    cat_mix = pd.read_csv(REF_DIR / "category_mix.csv")
    cat_mix = cat_mix[cat_mix.set_index(["department", "category"]).index.isin(
        products.set_index(["department", "category"]).index.unique())]
    return Reference(products, dcs, geo, names, cat_mix)


# ----------------------------------------------------------------------------
# Snapshot container
# ----------------------------------------------------------------------------
@dataclass
class Snapshot:
    users: pd.DataFrame
    products: pd.DataFrame
    dcs: pd.DataFrame
    orders: pd.DataFrame       # + _week _country _channel _browser _session_id
    items: pd.DataFrame        # + _week _country _channel _department _category _dc
    inventory: pd.DataFrame
    events: pd.DataFrame       # + _item_id
    sessions: pd.DataFrame     # internal: session_id user_id week country channel gender browser kind order_id
    log: list

    def copy(self) -> "Snapshot":
        return Snapshot(*(getattr(self, f).copy() for f in
                          ["users", "products", "dcs", "orders", "items", "inventory", "events", "sessions"]),
                        log=list(self.log))

    # --------------------------------------------------------------- export
    def export_tables(self) -> dict[str, pd.DataFrame]:
        ev = self.events.sort_values(["id"])
        return {
            "distribution_centers": self.dcs[DC_COLS].sort_values("id").reset_index(drop=True),
            "products": self.products[PRODUCT_COLS].sort_values("id").reset_index(drop=True),
            "users": self.users[USER_COLS].sort_values("id").reset_index(drop=True),
            "orders": self.orders[ORDER_COLS].sort_values("order_id").reset_index(drop=True),
            "order_items": self.items[ITEM_COLS].sort_values("id").reset_index(drop=True),
            "inventory_items": self.inventory[INV_COLS].sort_values("id").reset_index(drop=True),
            "events": ev[EVENT_COLS].reset_index(drop=True),
        }


# ----------------------------------------------------------------------------
# Base generation
# ----------------------------------------------------------------------------
def gen_users(rng, ref: Reference) -> pd.DataFrame:
    parts = []
    uid = 1
    for country, cs in COUNTRY_SHARE.items():
        g = ref.geo[ref.geo.country == country].reset_index(drop=True)
        gw = (g.weight / g.weight.sum()).to_numpy()
        for ch, chs in channel_mix(country).items():
            n = max(60, int(round(N_USERS * cs * chs)))
            u = (rng.random() + A_PHI * np.arange(n)) % 1.0
            gender = np.where(u < 0.5, "F", "M")
            first = np.where(gender == "F", rng.choice(ref.names["first_F"], n), rng.choice(ref.names["first_M"], n))
            last = rng.choice(ref.names["last"], n)
            gi = rng.choice(len(g), n, p=gw)
            lat = g.latitude.to_numpy()[gi] + rng.normal(0, 0.02, n)
            lon = g.longitude.to_numpy()[gi] + rng.normal(0, 0.02, n)
            created = pd.Timestamp("2024-01-01") + pd.to_timedelta(
                rng.integers(0, int((pd.Timestamp("2026-07-15") - pd.Timestamp("2024-01-01")).total_seconds()), n), unit="s")
            tld = rng.choice(["com", "net", "org"], n)
            suffix = rng.choice(["Street", "Avenue", "Road", "Lane", "Way", "Drive", "Court", "Spring", "Park"], n)
            parts.append(pd.DataFrame({
                "id": np.arange(uid, uid + n), "first_name": first, "last_name": last,
                "email": [f"{a}{b}@example.{t}".lower() for a, b, t in zip(first, last, tld)],
                "age": rng.integers(12, 71, n), "gender": gender,
                "state": g.state.to_numpy()[gi],
                "street_address": [f"{k} {s} {x}" for k, s, x in zip(rng.integers(1, 9999, n), rng.choice(ref.names["last"], n), suffix)],
                "postal_code": g.postal_code.to_numpy()[gi], "city": g.city.to_numpy()[gi],
                "country": country, "latitude": lat.round(6), "longitude": lon.round(6),
                "traffic_source": ch, "created_at": created,
            }))
            uid += n
    users = pd.concat(parts, ignore_index=True)
    users["user_geom"] = [f"POINT({lo:.6f} {la:.6f})" for la, lo in zip(users.latitude, users.longitude)]
    return users


def td(x, unit: str) -> np.ndarray:
    """numpy timedelta64 array (positional arithmetic, no index alignment surprises)."""
    return pd.to_timedelta(np.asarray(x, dtype=float), unit=unit).to_numpy()


def _key(k):
    return k if isinstance(k, tuple) else (k,)


def _pick_users(rng, users: pd.DataFrame, keys: pd.DataFrame, by: list) -> np.ndarray:
    """For each row of keys pick a random user id whose columns `by` match."""
    pools = {_key(k): np.asarray(v) for k, v in users.groupby(by)["id"]}
    out = np.empty(len(keys), dtype=np.int64)
    for k, idx in keys.reset_index(drop=True).groupby(by).indices.items():
        out[idx] = rng.choice(pools[_key(k)], len(idx))
    return out


def build_events_for_sessions(rng, sess: pd.DataFrame, items_by_order: dict, products: pd.DataFrame,
                              users: pd.DataFrame, start_event_id: int) -> pd.DataFrame:
    """sess columns: session_id user_id browser channel kind order_id start(Timestamp) end(Timestamp|NaT)"""
    prod = products.set_index("id")
    prod_by_dept = {d: g.index.to_numpy() for d, g in prod.groupby("department")}
    dept_uri = {pid: f"/department/{r.department.lower()}/category/{slug(r.category)}/brand/{slug(r.brand)}"
                for pid, r in prod.iterrows()}
    uinfo = {i: (c, s, p, g) for i, c, s, p, g in
             zip(users.id, users.city, users.state, users.postal_code, users.gender)}
    ips = rand_ips(rng, len(sess))
    rows = []
    for i, s in enumerate(sess.itertuples(index=False)):
        city, state, postal, gender = uinfo[s.user_id]
        dept = "Women" if gender == "F" else "Men"
        steps = []  # (uri, event_type, item_id)
        if s.kind == "purchase":
            if rng.random() < 0.30:
                steps.append(("/home", "home", None))
            for item_id, pid in items_by_order[s.order_id]:
                steps += [(dept_uri[pid], "department", item_id), (f"/product/{pid}", "product", item_id),
                          ("/cart", "cart", item_id)]
            steps.append(("/purchase", "purchase", None))
        elif s.kind == "abandon":
            if rng.random() < 0.30:
                steps.append(("/home", "home", None))
            pid = int(rng.choice(prod_by_dept[dept]))
            steps += [(dept_uri[pid], "department", None), (f"/product/{pid}", "product", None),
                      ("/cart", "cart", None), ("/cancel", "cancel", None)]
        else:  # browse
            if rng.random() < 0.40:
                steps.append(("/home", "home", None))
            for _ in range(int(rng.integers(1, 3))):
                pid = int(rng.choice(prod_by_dept[dept]))
                steps += [(dept_uri[pid], "department", None), (f"/product/{pid}", "product", None)]
        gaps = rng.integers(20, 200, len(steps))
        gaps[0] = 0
        offs = np.cumsum(gaps)
        if s.kind == "purchase":   # purchase event lands exactly on the order timestamp
            t0 = s.end.value - int(offs[-1]) * 10**9
        else:
            t0 = s.start.value
        src = SESSION_SOURCE[s.channel]
        for seq, ((uri, et, item_id), off) in enumerate(zip(steps, offs), start=1):
            rows.append((s.user_id, seq, s.session_id, t0 + int(off) * 10**9, ips[i],
                         city, state, postal, s.browser, src, uri, et, item_id))
    ev = pd.DataFrame(rows, columns=["user_id", "sequence_number", "session_id", "created_at", "ip_address",
                                     "city", "state", "postal_code", "browser", "traffic_source", "uri",
                                     "event_type", "_item_id"])
    ev["created_at"] = pd.to_datetime(ev["created_at"].astype("int64"), unit="ns")
    ev.insert(0, "id", np.arange(start_event_id, start_event_id + len(ev)))
    ev["_item_id"] = ev["_item_id"].astype("Int64")
    return ev


def generate_base(seed: int = SEED) -> Snapshot:
    rng = np.random.default_rng(seed)
    ref = load_reference()
    products = ref.products.copy()
    users = gen_users(rng, ref)

    # ---------------- order counts per (week, country, channel)
    plan = []
    for wi, wk in enumerate(WEEKS):
        wnoise = rng.normal(0, WEEK_NOISE_SD)
        for country, cs in COUNTRY_SHARE.items():
            cal = calendar_factor(country, wk)
            for ch, chs in channel_mix(country).items():
                exp = BASE_WEEKLY_ORDERS * cs * chs * (1 + WEEKLY_GROWTH) ** wi * cal
                n = int(round(exp * (1 + wnoise + rng.normal(0, CELL_NOISE_SD))))
                plan.append((wk, country, ch, max(n, 0)))
    plan = pd.DataFrame(plan, columns=["_week", "_country", "_channel", "n"])
    orders = plan.loc[plan.index.repeat(plan.n)].drop(columns="n").reset_index(drop=True)
    orders.insert(0, "order_id", np.arange(1, len(orders) + 1))

    u = golden_u(orders, ["_week", "_country", "_channel"], [], rng, A_PHI)
    orders["gender"] = np.where(u < 0.5, "F", "M")
    orders["user_id"] = _pick_users(rng, users.rename(columns={"country": "_country", "traffic_source": "_channel"}),
                                    orders, ["_country", "_channel", "gender"])
    orders["_browser"] = labels_from_u(golden_u(orders, ["_week"], ["_country", "_channel"], rng, A_SQ2), BROWSER_MIX)
    orders["num_of_item"] = labels_from_u(golden_u(orders, ["_week"], ["_country", "_channel", "_browser"], rng, A_SQ7),
                                          NUM_ITEMS_MIX).astype(int)
    orders["created_at"] = pd.NaT
    for wk, idx in orders.groupby("_week").indices.items():
        orders.loc[orders.index[idx], "created_at"] = in_week_time(wk, rng.random(len(idx)), margin=HOUR).to_numpy()
    orders["created_at"] = pd.to_datetime(orders["created_at"])

    # ---------------- order items
    items = orders.loc[orders.index.repeat(orders.num_of_item),
                       ["order_id", "user_id", "gender", "created_at", "_week", "_country", "_channel"]].reset_index(drop=True)
    items.insert(0, "id", np.arange(1, len(items) + 1))
    items["_department"] = np.where(items.gender == "F", "Women", "Men")
    items["_category"] = None
    for dept, idx in items.groupby("_department").indices.items():
        sub = items.iloc[idx]
        mix = ref.cat_mix[ref.cat_mix.department == dept].set_index("category")["order_items"].to_dict()
        uu = golden_u(sub, ["_week"], ["_country", "_channel"], rng, A_SQ2)
        items.loc[items.index[idx], "_category"] = labels_from_u(uu, mix)
    # ---------------- order status (order level, shared by all items as in TheLook)
    first_cat = items.groupby("order_id")["_category"].first()
    orders["_first_cat"] = first_cat.loc[orders.order_id].to_numpy()
    # stage 1: cancellation (order-level rate) stratified by country/channel
    u1 = golden_u(orders, ["_week"], ["_country", "_channel", "_first_cat"], rng, A_SQ3)
    orders["status"] = np.where(u1 < CANCEL_RATE, "Cancelled", "Complete")
    # stage 2: returns among non-cancelled with an exact quota per (week, country), stratified
    # by basket size then category inside each country, so the item-level return rate is
    # near-exact overall and per country, and approximately proportional per category
    keep = orders.status != "Cancelled"
    sub = orders[keep]
    u2 = pd.Series(golden_u(sub, ["_week", "_country"], ["num_of_item", "_first_cat"], rng, A_PI), index=sub.index)
    rk = u2.groupby([sub._week, sub._country]).rank(method="first")
    quota = sub.groupby(["_week", "_country"]).order_id.transform("size") * RETURN_RATE
    orders.loc[keep, "status"] = np.where(rk <= quota.round(), "Returned", "Complete")
    orders = orders.drop(columns="_first_cat")
    items["status"] = orders.set_index("order_id").loc[items.order_id, "status"].to_numpy()

    # ---------------- products (after status so revenue = non-cancelled items is balanced)
    items["_cxl"] = items.status == "Cancelled"
    items["_n"] = orders.set_index("order_id").loc[items.order_id, "num_of_item"].to_numpy()
    items["product_id"] = _assign_products(rng, items, products)
    items = items.drop(columns=["_cxl", "_n"])
    pinfo = products.set_index("id")
    items["sale_price"] = pinfo.loc[items.product_id, "retail_price"].to_numpy().round(2)
    items["_dc"] = pinfo.loc[items.product_id, "distribution_center_id"].to_numpy()

    # ---------------- fulfilment timestamps (item level)
    for c in ["shipped_at", "delivered_at", "returned_at"]:
        items[c] = pd.Series(pd.NaT, index=items.index, dtype="datetime64[ns]")
    nc = items.status != "Cancelled"
    sub = items[nc]
    hand = golden_u(sub, ["_week", "_dc"], ["_country"], rng, A_PHI) * HANDLING_HOURS
    trans = golden_u(sub, ["_week", "_country"], ["_dc"], rng, A_E) * TRANSIT_HOURS
    items.loc[nc, "shipped_at"] = floor_s(sub.created_at + td(hand, "h"))
    items.loc[nc, "delivered_at"] = floor_s(items.loc[nc, "shipped_at"] + td(trans, "h"))
    rt = items.status == "Returned"
    lag = golden_u(items[rt], ["_week"], ["_country"], rng, A_PI) * RETURN_LAG_HOURS + 1
    items.loc[rt, "returned_at"] = floor_s(items.loc[rt, "delivered_at"] + td(lag, "h"))
    orders = _sync_order_timestamps(orders, items)

    # ---------------- inventory
    inv = _inventory_for_items(rng, items, products, start_id=1)
    items["inventory_item_id"] = inv["id"].to_numpy()
    n_unsold = int(len(items) * UNSOLD_INVENTORY_SHARE)
    up = products.sample(n_unsold, replace=True, random_state=int(rng.integers(10**9)))
    unsold = pd.DataFrame({
        "id": np.arange(len(inv) + 1, len(inv) + 1 + n_unsold), "product_id": up.id.to_numpy(),
        "created_at": WEEK0 - pd.Timedelta(days=60) + td(
            rng.integers(0, int((DATA_END - WEEK0 + pd.Timedelta(days=59)).total_seconds()), n_unsold), "s"),
        "sold_at": pd.Series(pd.NaT, index=range(n_unsold), dtype="datetime64[ns]")})
    inv = pd.concat([inv, _denorm_inventory(unsold, products)], ignore_index=True)

    # ---------------- sessions
    osess = orders[["order_id", "user_id", "_week", "_country", "_channel", "_browser", "gender", "created_at"]].copy()
    osess["session_id"] = rand_session_ids(rng, len(osess))
    orders["_session_id"] = osess["session_id"].to_numpy()
    psess = pd.DataFrame({"session_id": osess.session_id, "user_id": osess.user_id, "week": osess._week,
                          "country": osess._country, "channel": osess._channel, "browser": osess._browser,
                          "kind": "purchase", "order_id": osess.order_id, "start": pd.NaT, "end": osess.created_at})
    # non-purchase sessions per (week, country, channel)
    cnt = orders.groupby(["_week", "_country", "_channel"]).size().reset_index(name="n_orders")
    cnt["n_np"] = [int(round(n * (1 / SESSION_CVR[SESSION_SOURCE[ch]] - 1))) for n, ch in zip(cnt.n_orders, cnt._channel)]
    np_s = cnt.loc[cnt.index.repeat(cnt.n_np), ["_week", "_country", "_channel"]].reset_index(drop=True)
    np_s.columns = ["week", "country", "channel"]
    np_s["user_id"] = _pick_users(rng, users, pd.DataFrame({"country": np_s.country, "traffic_source": np_s.channel}),
                                  ["country", "traffic_source"])
    np_s["browser"] = labels_from_u(golden_u(np_s, ["week"], ["country", "channel"], rng, A_SQ2), BROWSER_MIX)
    np_s["kind"] = np.where(golden_u(np_s, ["week"], ["country", "channel", "browser"], rng, A_SQ3) < ABANDON_SHARE,
                            "abandon", "browse")
    np_s["session_id"] = rand_session_ids(rng, len(np_s))
    np_s["order_id"] = pd.NA
    np_s["start"] = pd.NaT
    for wk, idx in np_s.groupby("week").indices.items():
        np_s.loc[np_s.index[idx], "start"] = in_week_time(wk, rng.random(len(idx)), margin=HOUR).to_numpy()
    np_s["start"] = pd.to_datetime(np_s["start"])
    np_s["end"] = pd.NaT
    sessions = pd.concat([psess, np_s[psess.columns]], ignore_index=True)
    sessions["order_id"] = sessions["order_id"].astype("Int64")

    items_by_order = {oid: list(zip(g.id, g.product_id)) for oid, g in items.groupby("order_id")}
    events = build_events_for_sessions(rng, sessions, items_by_order, products, users, start_event_id=1)
    gender = users.set_index("id").gender
    sessions["gender"] = gender.loc[sessions.user_id].to_numpy()
    sessions = sessions.drop(columns=["start", "end"])

    return Snapshot(users=users, products=products, dcs=ref.dcs, orders=orders, items=items,
                    inventory=inv, events=events, sessions=sessions, log=[])


def _assign_products(rng, items: pd.DataFrame, products: pd.DataFrame, tol: float = 0.002,
                     max_passes: int = 12) -> np.ndarray:
    """1) low-discrepancy draw over each category's price-sorted product list;
    2) price balancing: inside every (week, country, channel, cancelled?) cell, step
       items to an adjacent price point of the SAME category until the cell's revenue
       is within `tol` of its expectation = n_orders x E[units/order] x E[price | dept].
       Heavy-tailed prices plus small-cell category/basket mix otherwise make a
       country x channel cell swing by 10-25% week to week."""
    plists = {}
    for key, g in products.groupby(["department", "category"]):
        g = g.sort_values(["retail_price", "id"])
        plists[key] = (g.id.to_numpy(), g.retail_price.to_numpy())
    cm = load_reference().cat_mix
    e_dept = {d: float(np.average([plists[(d, c)][1].mean() for c in g.category], weights=g.order_items))
              for d, g in cm.groupby("department")}
    e_units = sum(k * v for k, v in NUM_ITEMS_MIX.items())
    pidx = np.zeros(len(items), dtype=int)
    for key, idx in items.groupby(["_department", "_category"]).indices.items():
        k = len(plists[key][0])
        uu = golden_u(items.iloc[idx], ["_week"], ["_country", "_channel"], rng, A_PHI)
        pidx[idx] = np.minimum((uu * k).astype(int), k - 1)
    keys = list(zip(items._department, items._category))
    plist_of = [plists[k][1] for k in keys]
    exp_of = np.array([e_units / n * e_dept[d] for d, n in zip(items._department, items._n)])
    for cell in items.groupby(["_week", "_country", "_channel", "_cxl"]).indices.values():
        target = exp_of[cell].sum()
        cur = sum(plist_of[i][pidx[i]] for i in cell)
        for _ in range(max_passes):
            if abs(target - cur) <= tol * target:
                break
            for i in rng.permutation(cell):
                gap = target - cur
                if abs(gap) <= tol * target:
                    break
                j = pidx[i] + (1 if gap > 0 else -1)
                pl = plist_of[i]
                if 0 <= j < len(pl):
                    d = pl[j] - pl[pidx[i]]
                    if abs(gap - d) < abs(gap):
                        pidx[i] = j
                        cur += d
    return np.array([plists[k][0][p] for k, p in zip(keys, pidx)])


def _denorm_inventory(inv: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    p = products.set_index("id").loc[inv.product_id]
    inv = inv.copy()
    inv["cost"] = p.cost.to_numpy().round(4)
    inv["product_category"] = p.category.to_numpy()
    inv["product_name"] = p.name.to_numpy()
    inv["product_brand"] = p.brand.to_numpy()
    inv["product_retail_price"] = p.retail_price.to_numpy().round(2)
    inv["product_department"] = p.department.to_numpy()
    inv["product_sku"] = p.sku.to_numpy()
    inv["product_distribution_center_id"] = p.distribution_center_id.to_numpy()
    return inv


def _inventory_for_items(rng, items: pd.DataFrame, products: pd.DataFrame, start_id: int) -> pd.DataFrame:
    n = len(items)
    inv = pd.DataFrame({
        "id": np.arange(start_id, start_id + n), "product_id": items.product_id.to_numpy(),
        "created_at": floor_s(items.created_at.reset_index(drop=True) - td(5 + rng.random(n) * 85, "D")),
        "sold_at": items.created_at.where(items.status != "Cancelled").reset_index(drop=True)})
    return _denorm_inventory(inv, products)


def _sync_order_timestamps(orders: pd.DataFrame, items: pd.DataFrame, order_ids=None) -> pd.DataFrame:
    sel = items if order_ids is None else items[items.order_id.isin(order_ids)]
    agg = sel.groupby("order_id").agg(shipped_at=("shipped_at", "max"), delivered_at=("delivered_at", "max"),
                                      returned_at=("returned_at", "max"), num_of_item=("id", "size"))
    o = orders.set_index("order_id")
    idx = agg.index.intersection(o.index)
    for c in ["shipped_at", "delivered_at", "returned_at"]:
        if c not in o.columns:
            o[c] = pd.Series(pd.NaT, index=o.index, dtype="datetime64[ns]")
        o.loc[idx, c] = agg.loc[idx, c]
    o.loc[idx, "num_of_item"] = agg.loc[idx, "num_of_item"]
    return o.reset_index()


# ----------------------------------------------------------------------------
# Injection primitives (all keep referential integrity across the 7 tables)
# ----------------------------------------------------------------------------
SESSION_FILTER_COLS = {"country": "country", "traffic_source": "channel", "browser": "browser",
                       "session_source": "channel"}
ITEM_FILTER_COLS = {"country": "_country", "traffic_source": "_channel", "department": "_department",
                    "category": "_category", "distribution_center_id": "_dc"}
ORDER_FILTER_COLS = {"country": "_country", "traffic_source": "_channel", "browser": "_browser"}


def _mask(df, filters: dict, colmap: dict):
    m = pd.Series(True, index=df.index)
    for k, v in (filters or {}).items():
        col = colmap[k]
        if k == "session_source":
            inv = {s: c for c, s in SESSION_SOURCE.items()}
            v = inv.get(v, v)
        vals = v if isinstance(v, list) else [v]
        m &= df[col].isin(vals)
    return m


def _remove_orders(snap: Snapshot, order_ids, drop_sessions=True):
    order_ids = pd.Index(order_ids)
    rm_items = snap.items[snap.items.order_id.isin(order_ids)]
    snap.inventory.loc[snap.inventory.id.isin(rm_items.inventory_item_id), "sold_at"] = pd.NaT
    snap.items = snap.items[~snap.items.order_id.isin(order_ids)]
    sids = snap.orders.loc[snap.orders.order_id.isin(order_ids), "_session_id"]
    snap.orders = snap.orders[~snap.orders.order_id.isin(order_ids)]
    if drop_sessions:
        snap.events = snap.events[~snap.events.session_id.isin(sids)]
        snap.sessions = snap.sessions[~snap.sessions.session_id.isin(sids)]
    return sids


def _remove_sessions(snap: Snapshot, session_ids):
    s = snap.sessions[snap.sessions.session_id.isin(session_ids)]
    oids = s.order_id.dropna().astype(int)
    _remove_orders(snap, oids, drop_sessions=False)
    snap.events = snap.events[~snap.events.session_id.isin(session_ids)]
    snap.sessions = snap.sessions[~snap.sessions.session_id.isin(session_ids)]


def _clone_sessions(snap: Snapshot, src: pd.DataFrame, extra: float, rng, week: pd.Timestamp):
    """Add round(len(src)*extra) cloned sessions (and their orders/items/inventory/events)."""
    if len(src) == 0 or extra <= 0:
        return 0
    whole, frac = int(math.floor(extra)), extra - math.floor(extra)
    picks = [src] * whole
    if frac > 0:
        u = golden_u(src, [], ["kind", "country", "browser"], rng, A_PHI)
        picks.append(src[u < frac])
    src = pd.concat(picks, ignore_index=True)
    n = len(src)
    # new users from the same (country, channel, gender) pool
    users = snap.users.rename(columns={"country": "_c", "traffic_source": "_ch"})
    keys = pd.DataFrame({"_c": src.country.to_numpy(), "_ch": src.channel.to_numpy(), "gender": src.gender.to_numpy()})
    new_user = _pick_users(rng, users, keys, ["_c", "_ch", "gender"])
    new_sid = rand_session_ids(rng, n)
    ev = snap.events
    span = ev[ev.session_id.isin(src.session_id)].groupby("session_id").created_at.agg(["min", "max"])
    t_min = span.loc[src.session_id, "min"].to_numpy()
    dur = (span.loc[src.session_id, "max"].to_numpy() - t_min)
    room = (pd.Timedelta(days=7) - 2 * HOUR - pd.to_timedelta(dur)).total_seconds().to_numpy()
    new_start = (week + HOUR).to_datetime64() + td(np.floor(rng.random(n) * np.maximum(room, 0)), "s")
    delta = pd.Series(new_start - t_min.astype("datetime64[ns]"))
    smap = pd.DataFrame({"session_id": src.session_id.to_numpy(), "new_sid": new_sid, "new_user": new_user,
                         "delta": delta.to_numpy(), "clone_no": np.arange(n)})

    # orders / items / inventory
    psrc = smap.merge(snap.sessions[["session_id", "order_id"]].drop_duplicates("session_id"), on="session_id")
    psrc = psrc[psrc.order_id.notna()].copy()
    psrc["order_id"] = psrc.order_id.astype(int)
    next_oid = int(snap.orders.order_id.max()) + 1
    psrc["new_oid"] = np.arange(next_oid, next_oid + len(psrc))
    o = snap.orders.set_index("order_id").loc[psrc.order_id].reset_index()
    o["order_id"] = psrc.new_oid.to_numpy()
    o["user_id"] = psrc.new_user.to_numpy()
    o["_session_id"] = psrc.new_sid.to_numpy()
    d = psrc.delta.to_numpy()
    for c in ["created_at", "shipped_at", "delivered_at", "returned_at"]:
        o[c] = o[c] + d
    o["_week"] = week
    it = snap.items.merge(psrc[["order_id", "new_oid", "new_user", "delta", "clone_no"]], on="order_id")
    it = it.sort_values(["clone_no", "id"]).reset_index(drop=True)
    next_iid = int(snap.items.id.max()) + 1
    item_map = pd.DataFrame({"old": it.id.to_numpy(), "clone_no": it.clone_no.to_numpy(),
                             "new": np.arange(next_iid, next_iid + len(it))})
    old_inv = it.inventory_item_id.to_numpy()
    it["id"] = item_map.new.to_numpy()
    it["order_id"] = it.new_oid
    it["user_id"] = it.new_user
    dd = it.delta.to_numpy()
    for c in ["created_at", "shipped_at", "delivered_at", "returned_at"]:
        it[c] = it[c] + dd
    it["_week"] = week
    inv_src = snap.inventory.set_index("id").loc[old_inv].reset_index()
    next_inv = int(snap.inventory.id.max()) + 1
    inv_src["id"] = np.arange(next_inv, next_inv + len(inv_src))
    inv_src["created_at"] = inv_src.created_at + dd
    inv_src["sold_at"] = it.created_at.where(it.status != "Cancelled").to_numpy()
    it["inventory_item_id"] = inv_src.id.to_numpy()
    it = it.drop(columns=["new_oid", "new_user", "delta", "clone_no"])

    # events
    e = ev.merge(smap, on="session_id")
    e = e.sort_values(["clone_no", "sequence_number"]).reset_index(drop=True)
    uinfo = snap.users.set_index("id")[["city", "state", "postal_code"]].loc[e.new_user]
    e["user_id"] = e.new_user
    e["city"], e["state"], e["postal_code"] = uinfo.city.to_numpy(), uinfo.state.to_numpy(), uinfo.postal_code.to_numpy()
    e["session_id"] = e.new_sid
    e["created_at"] = e.created_at + e.delta.to_numpy()
    ip_map = dict(zip(new_sid, rand_ips(rng, n)))
    e["ip_address"] = e.session_id.map(ip_map)
    im = item_map.set_index(["clone_no", "old"]).new
    has_item = e._item_id.notna()
    e.loc[has_item, "_item_id"] = im.loc[list(zip(e.loc[has_item, "clone_no"], e.loc[has_item, "_item_id"].astype(int)))].to_numpy()
    next_eid = int(ev.id.max()) + 1
    e["id"] = np.arange(next_eid, next_eid + len(e))
    e = e[ev.columns]

    s_new = src.copy()
    s_new["session_id"] = new_sid
    s_new["user_id"] = new_user
    oid_map = dict(zip(psrc.new_sid, psrc.new_oid))
    s_new["order_id"] = pd.array([oid_map.get(s, pd.NA) for s in new_sid], dtype="Int64")
    s_new["week"] = week

    snap.orders = pd.concat([snap.orders, o[snap.orders.columns]], ignore_index=True)
    snap.items = pd.concat([snap.items, it[snap.items.columns]], ignore_index=True)
    snap.inventory = pd.concat([snap.inventory, inv_src[snap.inventory.columns]], ignore_index=True)
    snap.events = pd.concat([snap.events, e], ignore_index=True)
    snap.sessions = pd.concat([snap.sessions, s_new[snap.sessions.columns]], ignore_index=True)
    return n


def inj_traffic_change(snap: Snapshot, rng, week, filters, factor):
    """Scale ALL sessions (purchasing and not) of a slice -> orders move with traffic, CVR unchanged."""
    wk = pd.Timestamp(week)
    s = snap.sessions
    tgt = s[(s.week == wk) & _mask(s, filters, SESSION_FILTER_COLS)]
    if factor < 1:
        u = golden_u(tgt, [], ["kind", "country", "channel", "browser"], rng, A_PHI)
        _remove_sessions(snap, tgt.session_id[u < (1 - factor)])
    else:
        _clone_sessions(snap, tgt, factor - 1, rng, wk)


def inj_nonpurchase_session_change(snap: Snapshot, rng, week, filters, factor):
    """Scale only non-purchasing sessions -> CVR moves, orders unchanged."""
    wk = pd.Timestamp(week)
    s = snap.sessions
    tgt = s[(s.week == wk) & (s.kind != "purchase") & _mask(s, filters, SESSION_FILTER_COLS)]
    if factor < 1:
        u = golden_u(tgt, [], ["kind", "country", "channel", "browser"], rng, A_PHI)
        _remove_sessions(snap, tgt.session_id[u < (1 - factor)])
    else:
        _clone_sessions(snap, tgt, factor - 1, rng, wk)


def inj_conversion_change(snap: Snapshot, rng, week, filters, factor):
    """A share (1-factor) of purchase sessions in the slice fail at checkout: the order
    disappears, the session keeps its cart events and ends with a 'cancel' event."""
    wk = pd.Timestamp(week)
    s = snap.sessions
    tgt = s[(s.week == wk) & (s.kind == "purchase") & _mask(s, filters, SESSION_FILTER_COLS)]
    u = golden_u(tgt, [], ["country", "channel"], rng, A_PHI)
    hit = tgt[u < (1 - factor)]
    _remove_orders(snap, hit.order_id.astype(int), drop_sessions=False)
    ev = snap.events
    pm = ev.session_id.isin(hit.session_id) & (ev.event_type == "purchase")
    ev.loc[pm, "uri"] = "/cancel"
    ev.loc[pm, "event_type"] = "cancel"
    sm = snap.sessions.session_id.isin(hit.session_id)
    snap.sessions.loc[sm, "kind"] = "abandon"
    snap.sessions.loc[sm, "order_id"] = pd.NA


def inj_return_rate_target(snap: Snapshot, rng, week, filters, target):
    """Flip whole orders (TheLook keeps one status per order) containing items of the slice
    to 'Returned' until the slice's item return rate reaches `target`."""
    wk = pd.Timestamp(week)
    it = snap.items
    sl = it[(it._week == wk) & (it.status != "Cancelled") & _mask(it, filters, ITEM_FILTER_COLS)]
    need = int(round(target * len(sl))) - int((sl.status == "Returned").sum())
    cand = sl[sl.status == "Complete"].groupby("order_id").agg(n=("id", "size"), c=("_country", "first")).reset_index()
    n_all = it[it.order_id.isin(cand.order_id)].groupby("order_id").size()
    cand["other"] = n_all.loc[cand.order_id].to_numpy() - cand.n   # items outside the slice
    cand["u"] = golden_u(cand, [], ["c"], rng, A_PHI)
    cand = cand.sort_values(["other", "u"])   # prefer orders made only of slice items (less spill-over)
    chosen = cand.order_id[cand.n.cumsum() <= max(need, 0)]
    m = it.order_id.isin(chosen)
    lag = td(1 + rng.random(int(m.sum())) * RETURN_LAG_HOURS, "h")
    it.loc[m, "status"] = "Returned"
    it.loc[m, "returned_at"] = floor_s(it.loc[m, "delivered_at"] + lag)
    snap.orders.loc[snap.orders.order_id.isin(chosen), "status"] = "Returned"
    snap.orders = _sync_order_timestamps(snap.orders, it, chosen)


def inj_cancel_rate_target(snap: Snapshot, rng, week, filters, target):
    wk = pd.Timestamp(week)
    o = snap.orders
    sl = o[(o._week == wk) & _mask(o, filters, ORDER_FILTER_COLS)]
    need = int(round(target * len(sl))) - int((sl.status == "Cancelled").sum())
    cand = sl[sl.status != "Cancelled"].copy()
    cand["u"] = golden_u(cand, [], ["_channel", "_browser"], rng, A_PHI)
    chosen = cand.sort_values("u").order_id.iloc[:max(need, 0)]
    mi = snap.items.order_id.isin(chosen)
    snap.items.loc[mi, "status"] = "Cancelled"
    snap.items.loc[mi, ["shipped_at", "delivered_at", "returned_at"]] = pd.NaT
    snap.inventory.loc[snap.inventory.id.isin(snap.items.loc[mi, "inventory_item_id"]), "sold_at"] = pd.NaT
    mo = snap.orders.order_id.isin(chosen)
    snap.orders.loc[mo, "status"] = "Cancelled"
    snap.orders.loc[mo, ["shipped_at", "delivered_at", "returned_at"]] = pd.NaT


def inj_basket_size_change(snap: Snapshot, rng, week, filters, share):
    """A share of multi-item orders in the slice shrink to a single item. Which item is
    kept is chosen greedily so that the removed items' average price matches the slice's
    average unit price -> basket size falls, price per unit stays flat."""
    wk = pd.Timestamp(week)
    o = snap.orders
    sl = o[(o._week == wk) & (o.num_of_item >= 2) & _mask(o, filters, ORDER_FILTER_COLS)]
    u = golden_u(sl, [], ["_channel", "_browser"], rng, A_PHI)
    chosen = sl.order_id[u < share]
    allit = snap.items
    sl_items = allit[(allit.status != "Cancelled") & _mask(allit, filters, ITEM_FILTER_COLS)]
    cur_items = sl_items[sl_items._week == wk]
    base_items = sl_items[(sl_items._week < wk) & (sl_items._week >= wk - pd.Timedelta(weeks=8))]
    b = base_items.groupby("_week").sale_price.mean().mean()          # baseline unit price
    a, U = cur_items.sale_price.mean(), len(cur_items)
    it = allit[allit.order_id.isin(chosen)].sort_values("id")
    u_rm = int((it[it.status != "Cancelled"].groupby("order_id").size() - 1).sum())
    # removed items' target average so that the remaining items land on the baseline unit price
    avg = (a * U - b * (U - u_rm)) / u_rm if u_rm else a
    keep, gap = [], 0.0
    groups = list(it.groupby("order_id", sort=False))
    for gi in rng.permutation(len(groups)):
        _, g = groups[gi]
        ids, prices = g.id.to_numpy(), g.sale_price.to_numpy()
        if (g.status == "Cancelled").all():
            keep.append(ids[0])
            continue
        dev = (prices.sum() - prices) - (len(prices) - 1) * avg   # option j: keep item j
        j = int(np.argmin(np.abs(gap + dev)))
        gap += dev[j]
        keep.append(ids[j])
    drop_ids = it.id[~it.id.isin(keep)]
    snap.inventory.loc[snap.inventory.id.isin(it[it.id.isin(drop_ids)].inventory_item_id), "sold_at"] = pd.NaT
    snap.items = snap.items[~snap.items.id.isin(drop_ids)]
    ev = snap.events[~snap.events._item_id.isin(drop_ids)].copy()
    sids = o.loc[o.order_id.isin(chosen), "_session_id"]
    m = ev.session_id.isin(sids)
    ev.loc[m, "sequence_number"] = ev[m].sort_values(["session_id", "sequence_number"]).groupby("session_id").cumcount().reindex(ev[m].index) + 1
    snap.events = ev
    snap.orders = _sync_order_timestamps(snap.orders, snap.items, chosen)


def inj_price_change(snap: Snapshot, rng, week, filters, factor):
    wk = pd.Timestamp(week)
    it = snap.items
    m = (it._week == wk) & _mask(it, filters, ITEM_FILTER_COLS)
    it.loc[m, "sale_price"] = (it.loc[m, "sale_price"] * factor).round(2)


def inj_shipping_delay(snap: Snapshot, rng, week, filters, extra_hours):
    wk = pd.Timestamp(week)
    it = snap.items
    m = (it._week == wk) & it.shipped_at.notna() & _mask(it, filters, ITEM_FILTER_COLS)
    d = pd.Timedelta(hours=extra_hours)
    for c in ["shipped_at", "delivered_at", "returned_at"]:
        it.loc[m, c] = it.loc[m, c] + d
    snap.orders = _sync_order_timestamps(snap.orders, it, it.loc[m, "order_id"].unique())


INJECTIONS = {
    "traffic_change": inj_traffic_change,
    "nonpurchase_session_change": inj_nonpurchase_session_change,
    "conversion_change": inj_conversion_change,
    "return_rate_target": inj_return_rate_target,
    "cancel_rate_target": inj_cancel_rate_target,
    "basket_size_change": inj_basket_size_change,
    "price_change": inj_price_change,
    "shipping_delay": inj_shipping_delay,
}


def apply_injections(base: Snapshot, injections: list, seed: int) -> Snapshot:
    snap = base.copy()
    rng = np.random.default_rng(seed)
    for inj in injections or []:
        params = {k: v for k, v in inj.items() if k != "op"}
        INJECTIONS[inj["op"]](snap, rng, **params)
        snap.log.append(inj)
    return snap
