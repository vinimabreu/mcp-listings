"""Tests for the query layer. No MCP, no network, no key.

    python -m tests.test_tools     # direct
    pytest                          # if installed
"""

from app import data

L = data.load_listings()


def test_dataset_loads():
    assert len(L) == 75
    assert all("mls_id" in x and "list_price" in x for x in L)


def test_search_filters_city_and_status():
    res = data.search_listings(L, city="Maricopa", status="active")
    assert res, "expected active Maricopa listings"
    assert all(x["city"] == "Maricopa" and x["status"] == "active" for x in res)


def test_search_price_range_is_filtered_and_sorted():
    res = data.search_listings(L, max_price=500000, status="active")
    assert all(x["list_price"] <= 500000 for x in res)
    prices = [x["list_price"] for x in res]
    assert prices == sorted(prices)


def test_get_listing_hit_and_miss():
    one = L[0]
    assert data.get_listing(L, one["mls_id"]) == one
    assert data.get_listing(L, one["mls_id"].lower()) == one  # case-insensitive
    assert data.get_listing(L, "NOPE") is None


def test_market_stats_shape_and_ratio():
    s = data.market_stats(L, "Maricopa")
    assert s["active_inventory"] >= 0 and s["sold_count"] >= 0
    if s["list_to_sale_ratio"] is not None:
        assert 0.8 < s["list_to_sale_ratio"] < 1.2
    assert data.market_stats(L, "Nowhere")["error"]


def test_comparable_sales_radius_and_order():
    comps = data.comparable_sales(L, 33.0581, -112.0476, radius_miles=5, months_back=12)
    assert all(c["status"] == "sold" for c in comps)
    assert all(c["distance_miles"] <= 5 for c in comps)
    dists = [c["distance_miles"] for c in comps]
    assert dists == sorted(dists)


def test_price_trends_buckets():
    t = data.price_trends(L, "Phoenix", months=6)
    assert len(t) == 6
    assert all({"month", "newly_listed", "sold", "median_sold_price"} <= set(b) for b in t)
    assert [b["month"] for b in t] == sorted(b["month"] for b in t)


def _run():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"\n{len(fns)} tests passed")


if __name__ == "__main__":
    _run()
