"""Opt-in, signed Lambda URL calls. No credentials or endpoint addresses in source."""
import json
import os
import re
import http.client
import ssl
from service import router, referral, civic

REGION = "ap-south-1"
NAMES = ("Match", "Route", "Refer")


def hostname(name):
    url = os.environ.get("SAHAARA_" + name.upper() + "_URL", "")
    match = re.fullmatch(r"https://([a-z0-9]{20,40}\.lambda-url\.ap-south-1\.on\.aws)/?", url)
    if not match:
        raise ValueError("Missing or invalid Mumbai Lambda URL.")
    return match[1]


def payload(name, event):
    # Explicitly reject additional data before signing. No private free text, IDs or pins.
    if name not in NAMES or not isinstance(event, dict) or event.get("area") not in router.AREAS:
        raise ValueError("Invalid routing event.")
    if name == "Match":
        if (set(event) != {"area", "kind", "qty", "partners"} or event["area"] not in router.LOCAL
                or event["kind"] not in router.KINDS or type(event["qty"]) is not int
                or not 1 <= event["qty"] <= router.MAX_QUANTITY or not isinstance(event["partners"], list)):
            raise ValueError("Invalid match.")
        for row in event["partners"]:
            if (not isinstance(row, dict) or set(row) != {"id", "area", "stock", "kind"}
                    or row["area"] not in router.LOCAL or row["kind"] not in router.KINDS
                    or any(type(row[k]) is not int or row[k] < 0 for k in ("id", "stock"))):
                raise ValueError("Invalid stock record.")
    else:
        policy = civic.handler if name == "Route" else referral.handler
        if not policy(event, None).get("desk"):
            raise ValueError("Invalid desk request.")
    return json.dumps(event, separators=(",", ":"), allow_nan=False).encode()


def post(host, body):
    import boto3
    from botocore.auth import SigV4Auth
    from botocore.awsrequest import AWSRequest
    session = boto3.Session(region_name=REGION)
    credentials = session.get_credentials().get_frozen_credentials()
    if not credentials.token:
        raise ValueError("Use temporary AWS credentials.")
    request = AWSRequest(method="POST", url="https://" + host + "/", data=body,
                         headers={"Content-Type": "application/json"})
    SigV4Auth(credentials, "lambda", REGION).add_auth(request)
    conn = http.client.HTTPSConnection(host, timeout=8, context=ssl.create_default_context())
    try:
        conn.request("POST", "/", body, dict(request.headers))
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("Lambda rejected the request.")
        raw = response.read(8193)
        if len(raw) > 8192:
            raise ValueError("Response too large.")
        return json.loads(raw)
    finally:
        conn.close()


def invoke(name, event, expected):
    try:
        hosts = {n: hostname(n) for n in NAMES}
        if len(set(hosts.values())) != 3:
            raise ValueError("Use three different functions.")
        result = post(hosts[name], payload(name, event))
        if json.dumps(result, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("Decision mismatch.")
        return result
    except Exception:
        raise ValueError("Cloud decision unverified. Check the AWS settings. Case stays open.") from None
