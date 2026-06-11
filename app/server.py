"""The MCP server. Each tool is a thin, typed wrapper over app/data.py.

    python -m app.server                     # stdio (Claude Desktop, MCP Inspector)
    MCP_TRANSPORT=http python -m app.server   # remote Streamable HTTP on 127.0.0.1:8000

The type hints and docstrings on each tool become the JSON schema Claude sees,
so the model knows what each tool does and what arguments to pass. Swap
app/data.py for a real MLS or REST client and none of these definitions change.
"""

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from . import data

mcp = FastMCP("listings")
_LISTINGS = data.load_listings()


@mcp.tool()
def search_listings(city: str | None = None, zip_code: str | None = None,
                    min_price: int | None = None, max_price: int | None = None,
                    property_type: str | None = None, status: str = "active",
                    min_beds: int | None = None, limit: int = 25) -> list[dict]:
    """Search listings by city, zip, price range, property type, status and minimum beds.

    property_type is one of: single_family, condo, townhouse.
    status is one of: active, pending, sold.
    Returns matching listings sorted by list price, lowest first.
    """
    return data.search_listings(_LISTINGS, city=city, zipcode=zip_code, min_price=min_price,
                                max_price=max_price, property_type=property_type, status=status,
                                min_beds=min_beds, limit=limit)


@mcp.tool()
def get_listing(mls_id: str) -> dict | None:
    """Look up a single listing by its MLS id, for example AZ1003."""
    return data.get_listing(_LISTINGS, mls_id)


@mcp.tool()
def market_stats(area: str) -> dict:
    """Market statistics for a city or zip: active inventory, sold count, median list and
    sold price, average days on market, and the median list-to-sale price ratio."""
    return data.market_stats(_LISTINGS, area)


@mcp.tool()
def comparable_sales(lat: float, lng: float, radius_miles: float = 2.0,
                     months_back: int = 6, limit: int = 10) -> list[dict]:
    """Recent comparable sales near a point. Returns sold listings within radius_miles of
    (lat, lng) that closed within the last months_back months, nearest first, each annotated
    with its distance in miles."""
    return data.comparable_sales(_LISTINGS, lat, lng, radius_miles=radius_miles,
                                 months_back=months_back, limit=limit)


@mcp.tool()
def price_trends(area: str, months: int = 6) -> list[dict]:
    """Monthly market trend for a city or zip over the last N months: how many listings were
    newly listed, how many sold, and the median sold price in each month."""
    return data.price_trends(_LISTINGS, area, months=months)


def main() -> None:
    if os.environ.get("MCP_TRANSPORT") == "http":
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
