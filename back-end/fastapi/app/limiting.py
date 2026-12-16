import json
from hashlib import sha256
from slowapi import Limiter
from app.client_ip import client_ip

def login_rate_key(request) -> str:
    email = "unknown"
    body = getattr(request, "_body", b"")
    if body:
        try:
            payload = json.loads(body.decode("utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("email"), str):
                email = payload["email"].strip().lower()
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
    return f"{client_ip(request)}:{email}"

def machine_rate_key(request) -> str:
    """Rate-limit machine traffic by a one-way digest of its non-secret key prefix."""
    authorization = request.headers.get("authorization", "")
    scheme, separator, credential = authorization.partition(" ")
    if scheme.lower() != "bearer" or not separator or not credential.startswith("cdis_live_"):
        return client_ip(request)
    return "machine:" + sha256(credential[:20].encode("utf-8")).hexdigest()


limiter = Limiter(key_func=client_ip, default_limits=["100/15minutes"])
