import os

from fastapi import Header, HTTPException

# Falls back to a hardcoded key when the env var isn't set so local dev "just works".
DEFAULT_API_KEY = "dev-secret-123"


def get_api_key():
    key = os.environ.get("API_KEY")
    if not key:
        key = DEFAULT_API_KEY
    return key


def require_api_key(x_api_key=Header(default=None)):
    expected = get_api_key()
    if x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key
