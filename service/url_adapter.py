"""Accept AWS Lambda URL payload v2 or the existing direct SAM fixtures."""
import json
if __package__:
    from . import civic, router, referral
else:
    import civic, router, referral


def handle(event, context, policy):
    if not isinstance(event, dict) or "requestContext" not in event:
        return policy(event, context)
    try:
        ctx = event["requestContext"]
        if not ctx.get("authorizer", {}).get("iam", {}).get("userArn"):
            return {"statusCode": 403, "body": "{}"}
        if ctx["http"]["method"] != "POST" or event.get("rawPath") != "/":
            return {"statusCode": 405, "body": "{}"}
        raw = event["body"]
        if event.get("isBase64Encoded") or len(raw) > 16384:
            raise ValueError()
        data = json.loads(raw)
        result = policy(data, context)
        return {"statusCode": 200, "headers": {"content-type": "application/json"},
                "body": json.dumps(result)}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {"statusCode": 400, "body": "{}"}


def match(event, context):
    return handle(event, context, router.handler)


def route(event, context):
    return handle(event, context, civic.handler)


def refer(event, context):
    return handle(event, context, referral.handler)
