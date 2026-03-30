"""OAuth2 authentication for Apple Ads API.

Handles JWT client secret generation (ES256), access token requests,
and token caching.
"""

import json
import os
import time
from pathlib import Path

import jwt
import requests
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PublicFormat,
    load_pem_private_key,
)

TOKEN_URL = "https://appleid.apple.com/auth/oauth2/token"
AUDIENCE = "https://appleid.apple.com"
MAX_SECRET_LIFETIME = 86400 * 180  # 180 days

CONFIG_DIR = Path.home() / ".apple-ads"
CONFIG_FILE = CONFIG_DIR / "config.json"
TOKEN_CACHE_FILE = CONFIG_DIR / "token.json"


def get_config_dir() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(config: dict) -> None:
    get_config_dir()
    CONFIG_FILE.write_text(json.dumps(config, indent=2))
    CONFIG_FILE.chmod(0o600)


def get_credential(name: str, config: dict | None = None) -> str | None:
    """Get a credential from env var or config file. Env vars take precedence."""
    env_key = f"APPLE_ADS_{name.upper()}"
    val = os.environ.get(env_key)
    if val:
        return val
    if config is None:
        config = load_config()
    return config.get(name)


def resolve_credentials() -> dict:
    """Resolve all required credentials from env vars or config."""
    config = load_config()
    creds = {}
    for key in ("client_id", "team_id", "key_id", "private_key_path", "org_id"):
        creds[key] = get_credential(key, config)
    return creds


def generate_keypair(output_dir: str = ".") -> tuple[str, str]:
    """Generate an EC P-256 keypair for Apple Ads API authentication."""
    private_key = ec.generate_private_key(ec.SECP256R1())
    priv_path = Path(output_dir) / "private-key.pem"
    pub_path = Path(output_dir) / "public-key.pem"

    from cryptography.hazmat.primitives.serialization import PrivateFormat

    priv_pem = private_key.private_bytes(Encoding.PEM, PrivateFormat.TraditionalOpenSSL, NoEncryption())
    pub_pem = private_key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)

    priv_path.write_bytes(priv_pem)
    priv_path.chmod(0o600)
    pub_path.write_bytes(pub_pem)

    return str(priv_path.resolve()), str(pub_path.resolve())


def create_client_secret(
    client_id: str,
    team_id: str,
    key_id: str,
    private_key_path: str,
    lifetime: int = MAX_SECRET_LIFETIME,
) -> str:
    """Create a JWT client secret signed with the private key (ES256)."""
    private_key_pem = Path(private_key_path).read_bytes()
    private_key = load_pem_private_key(private_key_pem, password=None)

    now = int(time.time())
    headers = {"alg": "ES256", "kid": key_id}
    payload = {
        "sub": client_id,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + lifetime,
        "iss": team_id,
    }
    return jwt.encode(payload, private_key, algorithm="ES256", headers=headers)


def request_access_token(client_id: str, client_secret: str) -> dict:
    """Exchange client credentials for an access token."""
    resp = requests.post(
        TOKEN_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": "searchadsorg",
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def get_cached_token() -> str | None:
    """Return a cached access token if it exists and is not expired."""
    if not TOKEN_CACHE_FILE.exists():
        return None
    data = json.loads(TOKEN_CACHE_FILE.read_text())
    if data.get("expires_at", 0) > time.time() + 60:
        return data["access_token"]
    return None


def cache_token(token_data: dict) -> None:
    """Cache an access token with its expiry time."""
    get_config_dir()
    token_data["expires_at"] = time.time() + token_data.get("expires_in", 3600)
    TOKEN_CACHE_FILE.write_text(json.dumps(token_data, indent=2))
    TOKEN_CACHE_FILE.chmod(0o600)


def get_access_token(force_refresh: bool = False) -> str:
    """Get a valid access token, using cache when possible."""
    if not force_refresh:
        cached = get_cached_token()
        if cached:
            return cached

    creds = resolve_credentials()
    missing = [k for k in ("client_id", "team_id", "key_id", "private_key_path") if not creds.get(k)]
    if missing:
        raise ValueError(
            f"Missing credentials: {', '.join(missing)}. "
            "Set via env vars (APPLE_ADS_CLIENT_ID, etc.) or run: apple-ads auth init"
        )

    client_secret = create_client_secret(
        creds["client_id"],
        creds["team_id"],
        creds["key_id"],
        creds["private_key_path"],
    )
    token_data = request_access_token(creds["client_id"], client_secret)
    cache_token(token_data)
    return token_data["access_token"]
