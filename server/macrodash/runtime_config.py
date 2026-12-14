"""Environment-driven settings with explicit production guardrails."""
from dataclasses import dataclass
from urllib.parse import urlsplit

DEV_KEY = "django-insecure-local-development-only"
LOCAL_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173")
PROD_ORIGINS = ("https://macrodash.xyz", "https://www.macrodash.xyz")


@dataclass(frozen=True)
class RuntimeConfig:
    debug: bool
    secret_key: str
    hosts: tuple
    origins: tuple


def load_config(env):
    raw = env.get("DEBUG", "true").strip().lower()
    if raw not in {"true", "false", "1", "0"}:
        raise ValueError("DEBUG must be true, false, 1 or 0")
    debug = raw in {"true", "1"}
    secret = env.get("SECRET_KEY", "").strip() or (DEV_KEY if debug else "")
    if not debug and (len(secret) < 50 or secret.startswith("django-insecure") or
                      "change" in secret.lower() or "your-secret" in secret.lower()):
        raise ValueError("Production requires a unique SECRET_KEY of at least 50 characters")
    hosts = tuple(x.strip() for x in env.get(
        "ALLOWED_HOSTS", "localhost,127.0.0.1,testserver" if debug else "macrodash.xyz,.macrodash.xyz"
    ).split(",") if x.strip())
    if not hosts or "*" in hosts:
        raise ValueError("ALLOWED_HOSTS must explicitly name hosts")
    origins = tuple(x.strip() for x in env.get(
        "CORS_ALLOWED_ORIGINS", ",".join(LOCAL_ORIGINS + PROD_ORIGINS if debug else PROD_ORIGINS)
    ).split(",") if x.strip())
    for origin in origins:
        u = urlsplit(origin)
        if u.scheme not in ({"http", "https"} if debug else {"https"}) or not u.hostname or u.path or u.query or u.fragment or u.username or u.password or "*" in origin:
            raise ValueError("CORS_ALLOWED_ORIGINS must contain explicit origins")
    return RuntimeConfig(debug, secret, hosts, origins)
