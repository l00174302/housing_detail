import json
import os
import urllib.request
import urllib.parse
import urllib.error

KEY = os.environ["GOOGLE_API_KEY"]
MODES = ["WALK", "DRIVE"]  # each mode adds 1 request

CATEGORIES = {
    "grocery_store": ["supermarket", "grocery_store"],
    "petrol_station": ["gas_station"],
    "public_transport": ["bus_station", "train_station", "light_rail_station", "transit_station"],
}

HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "http://localhost:5173",
    "Access-Control-Allow-Headers": "content-type",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
}


def respond(status, body, direct=False):
    # direct=True: return the plain dict (console tests, Step Functions)
    if direct:
        return body
    return {"statusCode": status, "headers": HEADERS, "body": json.dumps(body)}


def get_json(url):
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read().decode())


def post_json(url, headers, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print("Google API error:", e.code, e.read().decode())
        raise


def geocode(eircode):
    params = urllib.parse.urlencode({
        "address": eircode,
        "components": "country:IE",
        "key": KEY,
    })
    r = get_json(f"https://maps.googleapis.com/maps/api/geocode/json?{params}")

    if not r.get("results"):
        print("Geocode status:", r.get("status"), r.get("error_message"))
        return None
    loc = r["results"][0]["geometry"]["location"]
    return {"latitude": loc["lat"], "longitude": loc["lng"]}


def nearest(origin, types):
    r = post_json(
        "https://places.googleapis.com/v1/places:searchNearby",
        {
            "X-Goog-Api-Key": KEY,
            "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location",
        },
        {
            "includedTypes": types,
            "maxResultCount": 1,
            "rankPreference": "DISTANCE",
            "locationRestriction": {"circle": {"center": origin, "radius": 5000.0}},
        },
    )
    p = (r.get("places") or [None])[0]
    if not p:
        return None
    return {
        "name": p["displayName"]["text"],
        "address": p.get("formattedAddress"),
        "location": p["location"],
    }


def matrix(origin, dests, mode):
    wp = lambda p: {"waypoint": {"location": {"latLng": p}}}
    rows = post_json(
        "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix",
        {
            "X-Goog-Api-Key": KEY,
            "X-Goog-FieldMask": "originIndex,destinationIndex,duration,distanceMeters,condition",
        },
        {
            "origins": [wp(origin)],
            "destinations": [wp(d) for d in dests],
            "travelMode": mode,
        },
    )
    out = [None] * len(dests)
    for r in rows:
        if r.get("condition") == "ROUTE_EXISTS":
            out[r["destinationIndex"]] = {
                "distance_m": r["distanceMeters"],
                "duration_min": round(int(r["duration"].rstrip("s")) / 60, 1),
            }
    return out


def lambda_handler(event, context):
    # True when the input has no API Gateway "body" wrapper
    direct = "body" not in event
    try:
        print("Event:", json.dumps(event))

        method = (event.get("httpMethod")
                  or event.get("requestContext", {}).get("http", {}).get("method"))
        if method == "OPTIONS":
            return respond(200, {})

        # Accept both API Gateway events and direct input like {"eircode": "..."}
        raw = event.get("body")
        if raw is None:
            payload = event
        else:
            payload = json.loads(raw) if isinstance(raw, str) else raw
        eircode = payload.get("eircode")

        if not eircode:
            return respond(400, {"error": "Missing 'eircode' in request body"}, direct)

        origin = geocode(eircode)
        if not origin:
            return respond(404, {"error": f"Could not geocode {eircode}"}, direct)

        result = {"eircode": eircode, "origin": origin}
        for name, types in CATEGORIES.items():
            result[name] = nearest(origin, types)

        found = [k for k in CATEGORIES if result[k]]
        dests = [result[k]["location"] for k in found]
        if dests:
            for mode in MODES:
                for k, t in zip(found, matrix(origin, dests, mode)):
                    result[k][mode.lower()] = t  # None if no route

        return respond(200, result, direct)

    except Exception as e:
        print("Error:", repr(e))
        return respond(500, {"error": "Internal error, check the Lambda logs"}, direct)