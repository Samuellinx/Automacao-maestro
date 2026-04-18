from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from config import AgentRuntimeConfig


class LLMClientError(RuntimeError):
    """Raised when the LLM request fails."""


@dataclass
class ResponsesClient:
    config: AgentRuntimeConfig

    def _headers(self) -> dict[str, str]:
        if not self.config.api_key:
            raise LLMClientError(
                "OPENAI_API_KEY nao configurada. Defina a variavel de ambiente antes de usar os workflows com IA."
            )

        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }

    def _send(self, payload: dict) -> dict:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url=f"{self.config.base_url.rstrip('/')}/responses",
            data=body,
            headers=self._headers(),
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.config.request_timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise LLMClientError(
                f"Erro HTTP {exc.code} ao chamar Responses API: {error_body}"
            ) from exc
        except urllib.error.URLError as exc:
            raise LLMClientError(f"Falha de rede ao chamar Responses API: {exc}") from exc

    @staticmethod
    def _extract_text(response_data: dict) -> str:
        for item in response_data.get("output", []):
            if item.get("type") != "message":
                continue
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    return content.get("text", "")
        raise LLMClientError("A resposta da API nao trouxe output_text.")

    def complete_json(
        self,
        *,
        schema_name: str,
        schema: dict,
        system_prompt: str,
        user_prompt: str,
    ) -> dict:
        payload = {
            "model": self.config.model,
            "input": [
                {
                    "role": "system",
                    "content": [{"type": "input_text", "text": system_prompt}],
                },
                {
                    "role": "user",
                    "content": [{"type": "input_text", "text": user_prompt}],
                },
            ],
            "max_output_tokens": self.config.max_output_tokens,
            "text": {
                "verbosity": "medium",
                "format": {
                    "type": "json_schema",
                    "name": schema_name,
                    "schema": schema,
                    "strict": True,
                },
            },
            "truncation": "auto",
        }
        response_data = self._send(payload)
        response_text = self._extract_text(response_data)
        return json.loads(response_text)

