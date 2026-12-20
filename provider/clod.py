import requests
from dify_plugin import ModelProvider
from dify_plugin.errors.model import CredentialsValidateFailedError

from models.clod_common import CLOD_API_BASE_URL, USER_AGENT


class ClodProvider(ModelProvider):
    def validate_provider_credentials(self, credentials: dict) -> None:
        api_key = (credentials.get("api_key") or "").strip()
        if not api_key:
            raise CredentialsValidateFailedError("Enter your CLoD API key.")
        # GET /v1/models returns 200 without a key but 401 for an invalid key,
        # so it checks the key without spending tokens.
        try:
            response = requests.get(
                f"{CLOD_API_BASE_URL}/models",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": USER_AGENT,
                },
                timeout=15,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise CredentialsValidateFailedError(
                "Could not reach the CLoD API at api.clod.io."
            ) from None
        if response.status_code in (401, 403):
            raise CredentialsValidateFailedError(
                "CLoD rejected this API key. Check the key at https://app.clod.io."
            )
        if response.status_code != 200:
            raise CredentialsValidateFailedError(
                f"CLoD API key check failed (HTTP {response.status_code}). Try again later."
            )
