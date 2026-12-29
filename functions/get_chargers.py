from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    town = normalize_town(params.get("town"))

    if town:
        result = table.query(
            IndexName="TownIndex",
            KeyConditionExpression="town = :town",
            ExpressionAttributeValues={":town": town},
        )
    else:
        result = table.scan()

    chargers = result["Items"]
    return json_response(200, {"count": len(chargers), "chargers": chargers})