import json

# Keys in the location object that are NOT nearby places
LOCATION_META_KEYS = {"eircode", "origin"}

def lambda_handler(event, context):
    data = event
    if isinstance(event, dict) and "body" in event:
        data = json.loads(event["body"]) if isinstance(event["body"], str) else event["body"]

    expenses, location = {}, {}
    for item in data:
        if "monthly_expenses" in item:
            expenses = item
        elif "eircode" in item:
            location = item

    # Everything else in the location object is a nearby place, whatever it's called
    nearby = {
        key: value
        for key, value in location.items()
        if key not in LOCATION_META_KEYS
    }

    merged = {
        "eircode": location.get("eircode"),
        "origin": location.get("origin"),
        "currency": expenses.get("currency"),
        "monthly_expenses": {
            **{k: round(v, 2) for k, v in expenses.get("monthly_expenses", {}).items()},
            "total": expenses.get("total"),
        },
        "nearby": nearby,
    }

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",  # restrict to your domain in production
        },
        "body": json.dumps(merged),
    }