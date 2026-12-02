import re


EIRCODE_PATTERN = re.compile(r"^[AC-FHKNPRTV-Y][0-9][0-9AC-FHKNPRTV-Y]{3} ?[0-9AC-FHKNPRTV-Y]{4}$", re.IGNORECASE)


def is_valid_eircode(value):
    """Return True when value is a well-formed Irish Eircode."""
    if not isinstance(value, str):
        return False
    return bool(EIRCODE_PATTERN.fullmatch(value.strip().upper()))


def is_valid_address(value):
    """Perform basic validation of an Irish postal address."""
    if not isinstance(value, str):
        return False

    address = value.strip()
    if len(address) < 10 or len(address) > 300:
        return False

    # An address should contain a mix of an address marker and a location name.
    has_number_or_street = bool(re.search(r"\d|\b(street|road|avenue|lane|drive|court|park|way|place|close|terrace|estate|square)\b", address, re.I))
    return has_number_or_street and bool(re.search(r"[A-Za-z]", address))


def lambda_handler(event, context):
    eircode = event.get("eircode")
    address = event.get("address")

    eircode_valid = is_valid_eircode(eircode) if eircode is not None else None
    address_valid = is_valid_address(address) if address is not None else None

    if eircode is not None:
        valid = eircode_valid
        received = eircode
    elif address is not None:
        valid = address_valid
        received = address
    else:
        return {
            "statusCode": 400,
            "body": "Provide either 'eircode' or 'address'"
        }

    return {
        "statusCode": 200 if valid else 400,
        "body": {
            "received": received,
            "valid": valid,
            "eircode_valid": eircode_valid,
            "address_valid": address_valid
        }
    }
