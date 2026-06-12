"""Abstract base class for API adapters."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class GenerateResult:
    """Result from a single image generation call."""
    image_bytes: bytes
    prompt_used: str
    api_name: str
    error: Optional[str] = None

    @property
    def ok(self) -> bool:
        return self.error is None


class ApiAdapter(ABC):
    """Interface all image generation APIs must implement."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable adapter name, e.g. 'openai' or 'jimeng'."""
        ...

    @property
    @abstractmethod
    def prompt_lang(self) -> str:
        """Language for prompts: 'cn' or 'en'."""
        ...

    @abstractmethod
    def health_check(self) -> bool:
        """Verify the API key is valid and the service is reachable."""
        ...

    @abstractmethod
    def generate(self, prompt: str, size: int) -> GenerateResult:
        """Generate one image from a text prompt.

        Args:
            prompt: The text prompt in the adapter's language.
            size: Target square size in pixels.

        Returns:
            GenerateResult with image_bytes on success, error message on failure.
        """
        ...
