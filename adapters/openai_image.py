"""OpenAI image generation adapter (DALL-E via /v1/images/generations)."""

import base64
from typing import Optional

import requests

from .base import ApiAdapter, GenerateResult
from ..utils.config import get_api_key

OPENAI_IMAGE_URL = "https://api.openai.com/v1/images/generations"


class OpenAIImageAdapter(ApiAdapter):
    """Generate sprite frames via OpenAI image API."""

    def __init__(self, api_key: Optional[str] = None):
        self._api_key = api_key or get_api_key("openai")
        if not self._api_key:
            raise ValueError(
                "OpenAI API key not configured. "
                "Set key via sprite_gen.utils.config: "
                "set_api_key('openai', 'sk-...')"
            )

    @property
    def name(self) -> str:
        return "openai"

    @property
    def prompt_lang(self) -> str:
        return "en"

    def health_check(self) -> bool:
        """Verify API key by listing models (lightweight call)."""
        try:
            resp = requests.get(
                "https://api.openai.com/v1/models",
                headers={"Authorization": f"Bearer {self._api_key}"},
                timeout=10,
            )
            return resp.status_code == 200
        except requests.RequestException:
            return False

    def generate(self, prompt: str, size: int = 48) -> GenerateResult:
        """Generate one image. Note: DALL-E minimum output is 1024x1024.

        We pass size info in the prompt but the actual image will be 1024x1024.
        Post-processing handles the downscale.
        """
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024",
            "quality": "standard",
            "response_format": "b64_json",
        }

        try:
            resp = requests.post(
                OPENAI_IMAGE_URL,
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
