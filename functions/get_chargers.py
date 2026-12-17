from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town

def read_all_pages(operation, **kwargs):
    """DynamoDB returns at most 1 MB at a time, so keep asking until there is no next page."""
    items = []
    while True:
        page = operation(**kwargs)
        items.extend(page["Items"])
        if "LastEvaluatedKey" not in page:
            return items
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"] 

def handler(event, context):
    params = event.get("queryStringParameters") or {}
    town = normalize_town(params.get("town"))
 
    if town:
        chargers = read_all_pages(
            table.query,
            IndexName="TownIndex",
            KeyConditionExpression=Key("town").eq(town),
        )
    else:
        # No town: the map shows every charger, so here the whole table is what we want.
        chargers = read_all_pages(table.scan)
 
    return json_response(200, {"count": len(chargers), "chargers": chargers})
