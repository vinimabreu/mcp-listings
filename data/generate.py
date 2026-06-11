"""Generate the bundled sample listings dataset (deterministic).

Run once to (re)create listings.json. The data is synthetic, so the repo runs
offline with no API key and no MLS access. The point is to demonstrate the MCP
server pattern, not to ship real listings.

    python data/generate.py
"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

ANCHOR = date(2026, 6, 1)  # the dataset's reference "today"; keeps trends deterministic

# city, zip, center lat, center lng, base price
AREAS = [
    ("Maricopa", "85138", 33.0581, -112.0476, 360000),
    ("Phoenix", "85003", 33.4484, -112.0740, 520000),
    ("Chandler", "85225", 33.3062, -111.8413, 470000),
    ("Gilbert", "85234", 33.3528, -111.7890, 510000),
    ("Mesa", "85201", 33.4152, -111.8315, 420000),
]
TYPES = ["single_family", "condo", "townhouse"]
STREETS = ["Palm", "Saguaro", "Mesquite", "Ocotillo", "Agave", "Coyote", "Sunset", "Canyon", "Ridge", "Vista"]
SUFFIX = ["St", "Ave", "Dr", "Ln", "Way", "Ct"]


def main() -> None:
    random.seed(42)
    listings = []
    mls = 1000
    for city, zipcode, lat0, lng0, base in AREAS:
        for _ in range(15):
            mls += 1
            beds = random.choice([2, 3, 3, 4, 4, 5])
            baths = random.choice([1.5, 2.0, 2.0, 2.5, 3.0, 3.5])
            sqft = int(700 + beds * 350 + random.randint(-150, 400))
            list_price = round((base + (sqft - 1500) * 120 + random.randint(-40000, 60000)) / 1000) * 1000
            list_date = ANCHOR - timedelta(days=random.randint(10, 360))

            roll = random.random()
            sold_date = sold_price = None
            if roll < 0.42:
                status = "sold"
                dom = random.randint(7, 90)
                sold = min(list_date + timedelta(days=dom), ANCHOR)
                dom = (sold - list_date).days
                sold_date = sold.isoformat()
                sold_price = round(list_price * random.uniform(0.95, 1.03) / 1000) * 1000
            elif roll < 0.52:
                status = "pending"
                dom = (ANCHOR - list_date).days
            else:
                status = "active"
                dom = (ANCHOR - list_date).days

            listings.append({
                "mls_id": f"AZ{mls}",
                "address": f"{random.randint(100, 9999)} {random.choice(['E', 'W', 'N', 'S'])} "
                           f"{random.choice(STREETS)} {random.choice(SUFFIX)}",
                "city": city,
                "zip": zipcode,
                "state": "AZ",
                "lat": round(lat0 + random.uniform(-0.04, 0.04), 5),
                "lng": round(lng0 + random.uniform(-0.04, 0.04), 5),
                "list_price": list_price,
                "beds": beds,
                "baths": baths,
                "sqft": sqft,
                "property_type": random.choice(TYPES),
                "status": status,
                "list_date": list_date.isoformat(),
                "sold_date": sold_date,
                "sold_price": sold_price,
                "days_on_market": dom,
            })

    out = Path(__file__).resolve().parent / "listings.json"
    out.write_text(json.dumps(listings, indent=2))
    print(f"wrote {len(listings)} listings to {out}")


if __name__ == "__main__":
    main()
