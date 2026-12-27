import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.responses import json_response
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"


def fetch_chargers():
    """Downloads every charger in Serbia from Open Charge Map, as a list of dicts."""
    params = urllib.parse.urlencode({
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 200,
        "compact": "true",
        "verbose": "false",
    })
    request = urllib.request.Request(
        f"{OCM_URL}?{params}",
        headers={"User-Agent": "ev-chargers"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def to_item(charger):
    """One OCM charger (see docs/ocm-primer.json) -> one item for our DynamoDB table."""
    address = charger.get("AddressInfo") or {}
    latitude = address.get("Latitude")
    longitude = address.get("Longitude")
 
    item = {
        "chargerId": str(charger["ID"]),
        "town": town_from_address(address),
        "townRaw": address.get("Town"),
        "title": address.get("Title"),
        "addressLine1": address.get("AddressLine1"),
        "postcode": address.get("Postcode"),
        "latitude": None if latitude is None else Decimal(str(latitude)),
        "longitude": None if longitude is None else Decimal(str(longitude)),
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified"),
    }
    # Missing values are left out; the page shows them as "N/A".
    # This also avoids an empty string as the index key (town).
    return {key: value for key, value in item.items() if value not in (None, "")}


def sync():
    """Downloads the chargers and writes them all into the table. Returns how many were written."""
    items = [to_item(charger) for charger in fetch_chargers()]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print(f"Written {len(items)} chargers")
    return len(items)


def handler(event, context):
    """Started by the schedule (every 30 minutes) or by hand: npm run invoke -- syncChargers."""
    return {"written": sync()}


def refresh_handler(event, context):
    """Started by the button on the page: POST /refresh. Answers like an API, with a status code."""
    try:
        return json_response(200, {"written": sync()})
    except Exception as error:  # OCM down, wrong key, ...
        print(f"Refresh failed: {error}")
        return json_response(502, {"error": f"Open Charge Map nije odgovorio ({error})"})