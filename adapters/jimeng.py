"""即梦 (Jimeng / ByteDance) image generation adapter.

⚠️ NOTE: The API endpoint and model name are PLACEHOLDERS.
Confirm against actual 即梦 API documentation and update:
  - JIMENG_IMAGE_URL
  - model name in generate()
  - response parsing path in generate()
"""

import base64
from typing import Optional

import requests

from .base import ApiAdapter, GenerateResult
from ..utils.config import get_api_key

# TODO: Replace with actual 即梦 API endpoint from documentation
JIMENG_IMAGE_URL = "https://visual.volcengineapi.com/v1/images/generations"


class JimengAdapter(ApiAdapter):
    """Generate sprite frames via 即梦 API."""

    def __init__(self, api_key: Optional[str] = None):
        self._api_key = api_key or get_api_key("jimeng")
        if not self._api_key:
            raise ValueError(
                "即梦 API key not configured. "
                "Set key via sprite_gen.utils.config: "
                "set_api_key('jimeng', 'your-key')"
            )

    @property
    def name(self) -> str:
        return "jimeng"

    @property
    def prompt_lang(self) -> str:
        return "cn"

    def health_check(self) -> bool:
        """Verify API key is valid."""
        try:
            resp = requests.post(
                JIMENG_IMAGE_URL,
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json={"prompt": "test", "n": 1, "size": "256x256"},
                timeout=30,
            )
            # 401/403 = bad key, other errors = maybe network
            return resp.status_code not in (401, 403)
        except requests.RequestException:
            return False

    def generate(self, prompt: str, size: int = 48) -> GenerateResult:
        """Generate one image via 即梦 API.

        Note: The exact request/response format depends on 即梦's actual API.
        Update JIMENG_IMAGE_URL and payload after reviewing API docs.
        """
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "jimeng-v1",       # TODO: confirm actual model name
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024",        # TODO: confirm actual capabilities
            "response_format": "b64_json",
        }

        try:
            resp = requests.post(
                JIMENG_IMAGE_URL,
                headers=headers,
                json=payload,
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            b64_data = data["data"][0]["b64_json"]
            image_bytes = base64.b64decode(b64_data)
            return GenerateResult(
                image_bytes=image_bytes,
                prompt_used=prompt,
                api_name=self.name,
            )
        except requests.RequestException as e:
            return GenerateResult(
                image_bytes=b"",
                prompt_used=prompt,
                api_name=self.name,
                error=str(e),
            )
        except (KeyError, IndexError, base64.binascii.Error) as e:
            return GenerateResult(
                image_bytes=b"",
                prompt_used=prompt,
                api_name=self.name,
                error=f"Response parse error: {e}",
            )
