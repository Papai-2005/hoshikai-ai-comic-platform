
from openai import AsyncOpenAI
from google import genai
from google.genai import types
from anthropic import AsyncAnthropic

from app.ai.base import AIProvider
from app.ai.schemas.generation import (
    TextGenerationRequest,
    TextGenerationResponse,
)


class OpenAITextProvider(AIProvider):
    provider_name = "openai"

    def __init__(self, api_key: str, timeout: int = 60):
        self.client = AsyncOpenAI(
            api_key=api_key,
            timeout=timeout,
        )

    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        response = await self.client.chat.completions.create(
            model=request.model,
            messages=[
                {
                    "role": message.role,
                    "content": message.content,
                }
                for message in request.messages
            ],
            temperature=request.temperature,
            max_tokens=request.max_output_tokens,
            response_format={"type": "json_object"},
        )

        choice = response.choices[0]
        usage = response.usage

        return TextGenerationResponse(
            content=choice.message.content or "",
            provider=self.provider_name,
            model=response.model,
            input_tokens=usage.prompt_tokens if usage else None,
            output_tokens=usage.completion_tokens if usage else None,
            finish_reason=choice.finish_reason,
        )


class GeminiTextProvider(AIProvider):
    provider_name = "gemini"

    def __init__(self, api_key: str, timeout: int = 60):
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=timeout * 1000,
            ),
        )

    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        system_messages = [
            message.content
            for message in request.messages
            if message.role == "system"
        ]

        contents = [
            types.Content(
                role="model" if message.role == "assistant" else "user",
                parts=[types.Part(text=message.content)],
            )
            for message in request.messages
            if message.role != "system"
        ]

        response = await self.client.aio.models.generate_content(
            model=request.model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction="\n\n".join(system_messages) or None,
                temperature=request.temperature,
                max_output_tokens=request.max_output_tokens,
                response_mime_type="application/json",
            ),
        )

        usage = response.usage_metadata

        return TextGenerationResponse(
            content=response.text or "",
            provider=self.provider_name,
            model=request.model or "",
            input_tokens=(
                usage.prompt_token_count if usage else None
            ),
            output_tokens=(
                usage.candidates_token_count if usage else None
            ),
            finish_reason=(
                str(response.candidates[0].finish_reason)
                if response.candidates
                else None
            ),
        )


class AnthropicTextProvider(AIProvider):
    provider_name = "anthropic"

    def __init__(self, api_key: str, timeout: int = 60):
        self.client = AsyncAnthropic(
            api_key=api_key,
            timeout=timeout,
        )

    async def generate_text(
        self,
        request: TextGenerationRequest,
    ) -> TextGenerationResponse:
        system_messages = [
            message.content
            for message in request.messages
            if message.role == "system"
        ]

        messages = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in request.messages
            if message.role != "system"
        ]

        response = await self.client.messages.create(
            model=request.model,
            max_tokens=request.max_output_tokens,
            temperature=request.temperature,
            system="\n\n".join(system_messages),
            messages=messages,
        )

        content = "".join(
            block.text
            for block in response.content
            if getattr(block, "type", None) == "text"
        )

        return TextGenerationResponse(
            content=content,
            provider=self.provider_name,
            model=response.model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            finish_reason=response.stop_reason,
        )
