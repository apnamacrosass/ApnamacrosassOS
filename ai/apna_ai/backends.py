"""Model backends. Local ones are used first; cloud ones only ever run after approval."""

import json
from collections.abc import AsyncIterator
from typing import Literal, Protocol
from urllib.parse import urlsplit

import httpx

_LOOPBACK = {"127.0.0.1", "localhost", "::1"}
_TIMEOUT = httpx.Timeout(300.0, connect=3.0)


class BackendError(Exception):
    """A message that is safe to show to the user."""


class Backend(Protocol):
    id: str
    location: Literal["local", "cloud"]
    url: str

    async def models(self) -> list[str]:
        """Return usable models. An empty list means the backend is not ready."""
        ...

    def chat(self, model: str, messages: list[dict]) -> AsyncIterator[str]: ...


class _Http:
    def __init__(self, id: str, url: str, location: str, transport=None):
        parts = urlsplit(url)
        if location == "local" and parts.hostname not in _LOOPBACK:
            raise ValueError(f"{id}: a local backend must run on this computer")
        if location == "cloud" and parts.scheme != "https":
            raise ValueError(f"{id}: a cloud backend must use https")
        self.id, self.url, self.location = id, url.rstrip("/"), location
        self._transport = transport

    def _client(self, headers: dict | None = None) -> httpx.AsyncClient:
        # Local traffic must never pass through a proxy. Redirects stay off so that approved
        # text cannot be forwarded to a different host.
        return httpx.AsyncClient(
            timeout=_TIMEOUT,
            headers=headers,
            transport=self._transport,
            trust_env=self.location == "cloud",
            follow_redirects=False,
        )

    async def _lines(self, path: str, body: dict, headers: dict | None = None) -> AsyncIterator[str]:
        try:
            async with (
                self._client(headers) as client,
                client.stream("POST", self.url + path, json=body) as r,
            ):
                if r.status_code != 200:
                    raise BackendError(f"{self.id} answered with error {r.status_code}.")
                async for line in r.aiter_lines():
                    if line.strip():
                        yield line
        except httpx.HTTPError as exc:
            raise BackendError(f"The connection to {self.id} failed.") from exc

    async def _get(self, path: str, headers: dict | None = None) -> dict:
        try:
            async with self._client(headers) as client:
                r = await client.get(self.url + path, timeout=3.0)
                data = r.json() if r.status_code == 200 else {}
                return data if isinstance(data, dict) else {}
        except (httpx.HTTPError, ValueError):
            return {}


class Ollama(_Http):
    def __init__(self, url: str = "http://127.0.0.1:11434", transport=None):
        super().__init__("ollama", url, "local", transport)

    async def models(self) -> list[str]:
        # Ollama can also list "cloud" models, which send text to its servers. Never treat
        # those as local.
        return [
            m["name"]
            for m in (await self._get("/api/tags")).get("models") or []
            if not m.get("remote_host") and not m["name"].endswith("cloud")
        ]

    async def chat(self, model: str, messages: list[dict]) -> AsyncIterator[str]:
        body = {"model": model, "messages": messages, "stream": True}
        async for line in self._lines("/api/chat", body):
            try:
                data = json.loads(line)
            except ValueError as exc:
                raise BackendError(f"{self.id} sent an unreadable answer.") from exc
            if data.get("error"):
                raise BackendError(f"{self.id} reported an error.")
            if text := (data.get("message") or {}).get("content"):
                yield text


class OpenAICompatible(_Http):
    """llama.cpp server on this computer, or any cloud provider with the same API."""

    def __init__(self, id: str, url: str, location: str, api_key: str = "", model: str = "", transport=None):
        super().__init__(id, url, location, transport)
        self._headers = {"Authorization": f"Bearer {api_key}"} if api_key else None
        self._model = model

    async def models(self) -> list[str]:
        if self._model:
            return [self._model]
        return [m["id"] for m in (await self._get("/models", self._headers)).get("data") or []]

    async def chat(self, model: str, messages: list[dict]) -> AsyncIterator[str]:
        body = {"model": model, "messages": messages, "stream": True}
        async for line in self._lines("/chat/completions", body, self._headers):
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                return
            try:
                choices = json.loads(data).get("choices") or [{}]
            except ValueError as exc:
                raise BackendError(f"{self.id} sent an unreadable answer.") from exc
            if text := (choices[0].get("delta") or {}).get("content"):
                yield text


class Demo:
    """Not an AI. It returns fixed text so the app can be tried without a model."""

    id, location, url = "demo", "local", "demo://"

    async def models(self) -> list[str]:
        return ["demo-no-ai"]

    async def chat(self, model: str, messages: list[dict]) -> AsyncIterator[str]:
        question = messages[-1]["content"][:200]
        text = f"[DEMO: no AI model is running] You wrote: {question}"
        for word in text.split(" "):
            yield word + " "
