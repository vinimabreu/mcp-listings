"""The query layer over the listings dataset.

Pure functions, no MCP, no network, no API key, so it is trivially testable and
the MCP server in server.py is a thin wrapper over it. The dataset is synthetic
(see data/generate.py). Swap in a real MLS or REST client here and the tools in
server.py do not change. That separation is the whole point of the pattern.
"""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

ANCHOR = date(2026, 6, 1)  # the dataset's reference "today"
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "listings.json"


def load_listings(path: Path | str = DATA_PATH) -> list[dict]:
    return json.loads(Path(path).read_text())


def _median(values: list) -> float | None:
    xs = sorted(v for v in values if v is not None)
    if not xs:
        return None
    n = len(xs)
    mid = n // 2
    return xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2


def _area_match(listing: dict, area: str) -> bool:
    return listing["zip"] == area or listing["city"].lower() == area.lower()


def search_listings(listings, *, city=None, zipcode=None, min_price=None, max_price=None,
                    property_type=None, status="active", min_beds=None, limit=25):
    out = []
    for l in listings:
        if city and l["city"].lower() != city.lower():
            continue
        if zipcode and l["zip"] != zipcode:
            continue
        if status and l["status"] != status:
            continue
        if property_type and l["property_type"] != property_type:
            continue
        if min_price is not None and l["list_price"] < min_price:
            continue
        if max_price is not None and l["list_price"] > max_price:
            continue
        if min_beds is not None and l["beds"] < min_beds:
            continue
        out.append(l)
    out.sort(key=lambda l: l["list_price"])
    return out[:limit]


def get_listing(listings, mls_id):
    for l in listings:
        if l["mls_id"].lower() == mls_id.lower():
            return l
    return None


def market_stats(listings, area):
    rows = [l for l in listings if _area_match(l, area)]
    if not rows:
        return {"area": area, "error": "no listings found for that city or zip"}
    active = [l for l in rows if l["status"] == "active"]
    sold = [l for l in rows if l["status"] == "sold"]
    ratios = [l["sold_price"] / l["list_price"] for l in sold if l["sold_price"] and l["list_price"]]
    return {
        "area": area,
        "active_inventory": len(active),
        "sold_count": len(sold),
        "median_list_price": _median([l["list_price"] for l in active]) or _median([l["list_price"] for l in rows]),
        "median_sold_price": _median([l["sold_price"] for l in sold]),
        "avg_days_on_market": round(sum(l["days_on_market"] for l in sold) / len(sold)) if sold else None,
        "list_to_sale_ratio": round(_median(ratios), 4) if ratios else None,
    }


def _haversine_miles(lat1, lng1, lat2, lng2):
    r = 3958.8  # earth radius, miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def comparable_sales(listings, lat, lng, radius_miles=2.0, months_back=6, limit=10):
    cutoff = ANCHOR.toordinal() - months_back * 30
    out = []
    for l in listings:
        if l["status"] != "sold" or not l["sold_date"]:
            continue
        if date.fromisoformat(l["sold_date"]).toordinal() < cutoff:
            continue
        dist = _haversine_miles(lat, lng, l["lat"], l["lng"])
        if dist <= radius_miles:
            out.append({**l, "distance_miles": round(dist, 2)})
    out.sort(key=lambda l: l["distance_miles"])
    return out[:limit]


def price_trends(listings, area, months=6):
    rows = [l for l in listings if _area_match(l, area)]
    buckets: dict[str, dict] = {}
    for i in range(months):
        y, m = ANCHOR.year, ANCHOR.month - i
        while m <= 0:
            m += 12
            y -= 1
        key = f"{y:04d}-{m:02d}"
        buckets[key] = {"month": key, "newly_listed": 0, "sold": 0, "median_sold_price": None, "_prices": []}
    for l in rows:
        if l["list_date"][:7] in buckets:
            buckets[l["list_date"][:7]]["newly_listed"] += 1
        if l["status"] == "sold" and l["sold_date"] and l["sold_date"][:7] in buckets:
            b = buckets[l["sold_date"][:7]]
            b["sold"] += 1
            b["_prices"].append(l["sold_price"])
    result = []
    for key in sorted(buckets):
        b = buckets[key]
        b["median_sold_price"] = _median(b.pop("_prices"))
        result.append(b)
    return result
