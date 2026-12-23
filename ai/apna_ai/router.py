"""Choose a backend with plain rules, so every choice can be explained and tested."""

import asyncio
from dataclasses import dataclass
from typing import Literal

from .backends import Backend

Mode = Literal["local_only", "ask"]


class NoBackend(Exception):
    pass


@dataclass(frozen=True)
class Choice:
    backend: Backend
    model: str
    reason: str


async def available(backends: list[Backend]) -> list[tuple[Backend, list[str]]]:
    return list(zip(backends, await asyncio.gather(*(b.models() for b in backends)), strict=True))


async def choose(
    backends: list[Backend], mode: Mode, prefer_cloud: bool = False, model: str | None = None
) -> Choice:
    # Policy comes first: in local_only mode cloud backends are not even contacted.
    allowed = [b for b in backends if b.location == "local" or mode == "ask"]
    ready = [(b, m) for b, m in await available(allowed) if m and (model is None or model in m)]
    local = [x for x in ready if x[0].location == "local"]
    cloud = [x for x in ready if x[0].location == "cloud"]

    if prefer_cloud and cloud:
        backend, models = cloud[0]
        reason = "You asked for a cloud model."
    elif local:
        backend, models = local[0]
        reason = "A local model is ready, so nothing leaves this computer."
    elif cloud:
        backend, models = cloud[0]
        reason = "No local model is ready, so a cloud model is suggested."
    elif model:
        raise NoBackend(f"The model '{model}' is not available.")
    else:
        raise NoBackend(
            "No local AI model is running. Install Ollama from ollama.com, download a model, and try again."
        )
    return Choice(backend, model or models[0], reason)
