"""Offline request/HTTP-error/cancellation diagnostics; no API calls."""
import asyncio
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx

from request_logging import LiteLLMClient, LoggedLiteLLMClient


class RequestLoggingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "requests.jsonl"
        self.key = "fake-course-secret"
        self.client = LoggedLiteLLMClient(self.path, self.key)
        self.kwargs = dict(model="course-model", messages=[{"content": self.key}],
                           tools=[], reasoning_effort="high", num_retries=0, timeout=120)

    def records(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertNotIn(self.key, content)
        self.assertNotIn("authorization", content.lower())
        return [json.loads(line) for line in content.splitlines()]

    async def test_response_metadata_and_arguments_unchanged(self):
        response = SimpleNamespace(id="completion-id", usage={"completion_tokens": 16384,
            "completion_tokens_details": {"reasoning_tokens": 16384}},
            choices=[SimpleNamespace(finish_reason="length",
                message=SimpleNamespace(content="", tool_calls=[]))],
            _hidden_params={"additional_headers": {"llm_provider-x-portkey-request-id": "portkey-id",
                "request-id": "upstream-id", "authorization": self.key}})
        with patch.object(LiteLLMClient, "acompletion", return_value=response) as call:
            self.assertIs(await self.client.acompletion(**self.kwargs), response)
            call.assert_awaited_once_with(**self.kwargs)
        start, end = self.records()
        self.assertEqual(start["reasoning_effort"], "high")
        self.assertEqual(end["finish_reasons"], ["length"])
        self.assertEqual(end["usage"]["completion_tokens_details"]["reasoning_tokens"], 16384)
        self.assertEqual(end["request_ids"], {"x-portkey-request-id": "portkey-id", "request-id": "upstream-id"})
        self.assertGreaterEqual(end["seconds"], 0)

    async def test_wrapped_http_error_body_ids_and_redaction(self):
        upstream = RuntimeError("upstream failed")
        upstream.response = httpx.Response(500, text='{"error":"' + self.key + '"}',
            headers={"x-request-id": "request-500", "x-portkey-trace-id": "trace-500",
                     "authorization": self.key, "x-portkey-api-key": self.key})
        error = RuntimeError("wrapped: " + self.key)
        error.__cause__ = upstream
        with patch.object(LiteLLMClient, "acompletion", side_effect=error) as call:
            with self.assertRaises(RuntimeError) as caught:
                await self.client.acompletion(**self.kwargs)
        self.assertIs(caught.exception, error)
        call.assert_awaited_once_with(**self.kwargs)
        end = self.records()[-1]
        self.assertEqual(end["outcome"], "error")
        response = end["http_responses"][0]
        self.assertEqual(response["http_status"], 500)
        self.assertEqual(response["request_ids"]["x-request-id"], "request-500")
        self.assertEqual(response["raw_error_response"], '{"error":"[REDACTED]"}')

    async def test_outer_timeout_logs_cancellation_and_still_propagates(self):
        async def pending(**kwargs):
            await asyncio.Event().wait()
        with patch.object(LiteLLMClient, "acompletion", side_effect=pending):
            with self.assertRaises(TimeoutError):
                async with asyncio.timeout(0.01):
                    await self.client.acompletion(**self.kwargs)
        end = self.records()[-1]
        self.assertEqual(end["outcome"], "cancelled")
        self.assertEqual(end["error_type"], "CancelledError")
        self.assertEqual(end["http_responses"], [])


if __name__ == "__main__":
    unittest.main()
