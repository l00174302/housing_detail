import json


## sample data for costs
def lambda_handler(event, context):
    ebill = 1863.32 / 12 ## taken from https://www.electricireland.ie/residential/help/detail/estimated-annual-bill
    rent = 1695 ## taken from https://irelandinsights.ie/rent-prices-ireland-by-county
    data = {
        "monthly_expenses": {
            "electricity_bill": ebill,
            "rent": rent,
        },
        "currency": "EUR",
        "total": round(ebill + rent, 2),
    }

    return data