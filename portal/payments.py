import hashlib
import hmac
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings


PAYSTACK_API_URL = "https://api.paystack.co"


class PaystackConfigurationError(Exception):
    pass


class PaystackRequestError(Exception):
    pass


def paystack_request(path, method="GET", payload=None):
    secret_key = settings.PAYSTACK_SECRET_KEY
    if not secret_key:
        raise PaystackConfigurationError("Paystack is not configured.")

    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{PAYSTACK_API_URL}{path}",
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {secret_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError) as error:
        raise PaystackRequestError("Paystack could not complete the request.") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PaystackRequestError("Paystack returned an invalid response.") from error

    if not isinstance(result, dict) or result.get("status") is not True:
        raise PaystackRequestError("Paystack did not accept the request.")
    data = result.get("data")
    if not isinstance(data, dict):
        raise PaystackRequestError("Paystack returned incomplete transaction data.")
    return data


def valid_paystack_signature(body, signature):
    secret_key = settings.PAYSTACK_SECRET_KEY
    if not secret_key or not signature:
        return False
    expected_signature = hmac.new(
        secret_key.encode("utf-8"),
        body,
        hashlib.sha512,
    ).hexdigest()
    return hmac.compare_digest(expected_signature, signature)
