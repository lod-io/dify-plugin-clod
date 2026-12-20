"""Shared settings for the CLoD model provider plugin."""

CLOD_API_BASE_URL = "https://api.clod.io/v1"
PLUGIN_VERSION = "0.1.0"
USER_AGENT = f"dify-clod-plugin/{PLUGIN_VERSION}"


def with_clod_endpoint(credentials: dict) -> dict:
    """Return a copy of the credentials pinned to the fixed CLoD API endpoint.

    The endpoint is never taken from stored credentials, so the API key is only
    ever sent to api.clod.io.
    """
    creds = dict(credentials)
    creds["endpoint_url"] = CLOD_API_BASE_URL
    headers = creds.get("extra_headers")
    headers = dict(headers) if isinstance(headers, dict) else {}
    headers["User-Agent"] = USER_AGENT
    creds["extra_headers"] = headers
    return creds
