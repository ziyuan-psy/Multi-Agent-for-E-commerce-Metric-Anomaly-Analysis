"""Per-request diagnostics around ADK's existing client; no request changes."""
import asyncio
from datetime import datetime, timezone
import json
import time

from google.adk.models.lite_llm import LiteLLMClient


ID_HEADERS = {"x-request-id", "request-id", "x-portkey-request-id",
              "x-portkey-trace-id", "x-correlation-id", "x-ms-request-id",
              "x-litellm-call-id", "traceparent", "cf-ray"}


def request_ids(value):
    """Keep only identifier headers, never authorization or API-key headers."""
    hidden = getattr(value, "_hidden_params", {}) or {}
    ids = {}
    for headers in (getattr(value, "headers", None),
                    getattr(value, "_response_headers", None),
                    hidden.get("additional_headers"), hidden.get("headers")):
        for key, item in (headers or {}).items():
            name = key.lower().removeprefix("llm_provider-")
            if name in ID_HEADERS:
                ids[name] = item
    for name in ("request_id", "_request_id"):
        if getattr(value, name, None):
            ids[name] = getattr(value, name)
    return ids


def error_responses(error):
    """Retain HTTP bodies even when LiteLLM wraps the original SDK exception."""
    responses, seen = [], set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        response = getattr(error, "response", None)
        if response is not None:
            try:
                body = response.text
            except Exception:  # A timeout can have no readable response body.
                body = getattr(error, "body", None)
            responses.append({"error_type": type(error).__name__,
                              "http_status": response.status_code,
                              "request_ids": request_ids(response) | request_ids(error),
                              "raw_error_response": body})
        error = error.__cause__ or error.__context__
    return responses


class LoggedLiteLLMClient(LiteLLMClient):
    def __init__(self, path, api_key):
        self.path, self.api_key, self.calls = path, api_key, 0

    def write(self, record):
        record["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
        line = json.dumps(record, ensure_ascii=False, default=str)
        # No prompts, request headers or hidden reasoning text are logged.
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(line.replace(self.api_key, "[REDACTED]") + "\n")

    async def acompletion(self, *args, **kwargs):
        self.calls += 1
        number, started = self.calls, time.perf_counter()
        self.write({"event": "request_start", "request_number": number,
                    "model": kwargs.get("model"),
                    **{key: kwargs.get(key) for key in
                       ("reasoning_effort", "max_completion_tokens", "timeout", "num_retries")}})
        try:
            response = await super().acompletion(*args, **kwargs)
        except BaseException as error:
            self.write({"event": "request_end", "request_number": number,
                        "seconds": round(time.perf_counter() - started, 3),
                        "outcome": "cancelled" if isinstance(error, asyncio.CancelledError) else "error",
                        "error_type": type(error).__name__, "error": str(error),
                        "request_ids": request_ids(error),
                        "http_responses": error_responses(error)})
            raise
        usage = getattr(response, "usage", None)
        choices = getattr(response, "choices", [])
        self.write({"event": "request_end", "request_number": number,
                    "seconds": round(time.perf_counter() - started, 3), "outcome": "response",
                    "response_id": getattr(response, "id", None),
                    "request_ids": request_ids(response),
                    "finish_reasons": [choice.finish_reason for choice in choices],
                    "visible_text_chars": sum(len(choice.message.content or "") for choice in choices),
                    "tool_calls": sum(len(choice.message.tool_calls or []) for choice in choices),
                    "usage": usage.model_dump() if hasattr(usage, "model_dump") else usage})
        return response
