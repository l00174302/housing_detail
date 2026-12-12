import json, os, requests

KEY = os.environ["GOOGLE_API_KEY"]
MODES = ["WALK", "DRIVE"]  # edit to taste, each mode adds 1 request

CATEGORIES = {
    "grocery_store": ["supermarket", "grocery_store"],
    "petrol_station": ["gas_station"],
    "public_transport": ["bus_station", "train_station", "light_rail_station", "transit_station"],
}

def geocode(eircode):
    r = requests.get(
        "https://maps.googleapis.com/maps/api/geocode/json",
        params={"address": eircode, "components": "country:IE", "key": KEY},
    ).json()
    if not r.get("results"):
        return None
    loc = r["results"][0]["geometry"]["location"]
    return {"latitude": loc["lat"], "longitude": loc["lng"]}

def nearest(origin, types):
    r = requests.post(
        "https://places.googleapis.com/v1/places:searchNearby",
        headers={
            "X-Goog-Api-Key": KEY,
            "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location",
        },
        json={
            "includedTypes": types,
            "maxResultCount": 1,
            "rankPreference": "DISTANCE",
            "locationRestriction": {"circle": {"center": origin, "radius": 5000.0}},
        },
    ).json()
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
    rows = requests.post(
        "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix",
        headers={
            "X-Goog-Api-Key": KEY,
            "X-Goog-FieldMask": "originIndex,destinationIndex,duration,distanceMeters,condition",
        },
        json={"origins": [wp(origin)], "destinations": [wp(d) for d in dests], "travelMode": mode},
    ).json()
    out = [None] * len(dests)
    for r in rows:
        if r.get("condition") == "ROUTE_EXISTS":
            out[r["destinationIndex"]] = {
                "distance_m": r["distanceMeters"],
                "duration_min": round(int(r["duration"].rstrip("s")) / 60, 1),
            }
    return out

def handler(event, context):
    eircode = json.loads(event["body"])["eircode"]

    origin = geocode(eircode)
    if not origin:
        return {"statusCode": 404, "body": json.dumps({"error": f"Could not geocode {eircode}"})}

    result = {"eircode": eircode, "origin": origin}
    for name, types in CATEGORIES.items():
        result[name] = nearest(origin, types)

    found = [k for k in CATEGORIES if result[k]]
    dests = [result[k]["location"] for k in found]
    if dests:
        for mode in MODES:
            for k, t in zip(found, matrix(origin, dests, mode)):
                result[k][mode.lower()] = t  # None if no route

    return {"statusCode": 200, "body": json.dumps(result)}