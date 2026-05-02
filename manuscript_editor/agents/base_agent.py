"""Base agent providing shared AsyncAnthropic client and call helpers."""

import os
import anthropic
from ..config import (
    MODEL,
    ANALYSIS_MAX_TOKENS,
    ANALYSIS_EFFORT,
    EDITING_MAX_TOKENS,
    EDITING_EFFORT,
    CACHE_TTL,
)


class BaseAgent:
    """Shared client and helpers for all pipeline agents."""

    _client: anthropic.AsyncAnthropic | None = None

    @classmethod
    def _get_client(cls) -> anthropic.AsyncAnthropic:
        if cls._client is None:
            cls._client = anthropic.AsyncAnthropic(
                api_key=os.environ["ANTHROPIC_API_KEY"]
            )
        return cls._client

    @classmethod
    def _manuscript_block(cls, manuscript_text: str) -> dict:
        """Wrap manuscript text in a cacheable user content block."""
        return {
            "type": "text",
            "text": manuscript_text,
            "cache_control": {"type": "ephemeral", "ttl": CACHE_TTL},
        }

    async def call_analysis(
        self,
        system_prompt: str,
        manuscript_text: str,
        instructions: str,
    ) -> str:
        """Single non-streaming call for analysis agents (~8K output)."""
        client = self._get_client()
        response = await client.messages.create(
            model=MODEL,
            max_tokens=ANALYSIS_MAX_TOKENS,
            thinking={"type": "adaptive"},
            output_config={"effort": ANALYSIS_EFFORT},
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        self._manuscript_block(manuscript_text),
                        {"type": "text", "text": instructions},
                    ],
                }
            ],
        )
        return _extract_text(response)

    async def call_editing_stream(
        self,
        system_prompt: str,
        content: str,
        instructions: str,
    ) -> str:
        """Streaming call for editing agents (up to 32K output)."""
        client = self._get_client()
        collected: list[str] = []
        async with client.messages.stream(
            model=MODEL,
            max_tokens=EDITING_MAX_TOKENS,
            thinking={"type": "adaptive"},
            output_config={"effort": EDITING_EFFORT},
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        self._manuscript_block(content),
                        {"type": "text", "text": instructions},
                    ],
                }
            ],
        ) as stream:
            async for text in stream.text_stream:
                collected.append(text)
        return "".join(collected)

    async def call_synthesis(
        self,
        system_prompt: str,
        content: str,
        max_tokens: int,
    ) -> str:
        """Non-streaming call for synthesis/report agents."""
        client = self._get_client()
        response = await client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            thinking={"type": "adaptive"},
            output_config={"effort": ANALYSIS_EFFORT},
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": content,
                }
            ],
        )
        return _extract_text(response)


def _extract_text(response: anthropic.types.Message) -> str:
    """Pull plain text from a Messages API response (skip thinking blocks)."""
    parts = [
        block.text
        for block in response.content
        if block.type == "text"
    ]
    return "\n".join(parts).strip()
