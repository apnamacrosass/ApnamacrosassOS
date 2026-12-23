"""One-time approvals, bound to the exact text, provider and model the user was shown."""

import hashlib
import json
import secrets
import time
from dataclasses import dataclass, field

LIFETIME = 300.0
MAX_PENDING = 50


def fingerprint(backend_id: str, url: str, model: str, messages: list[dict]) -> str:
    payload = json.dumps([backend_id, url, model, messages], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()


@dataclass
class Approval:
    fingerprint: str
    details: dict
    id: str = field(default_factory=lambda: secrets.token_urlsafe(16))
    created: float = field(default_factory=time.monotonic)
    approved: bool = False


class Approvals:
    def __init__(self):
        self._items: dict[str, Approval] = {}

    def _clean(self) -> None:
        now = time.monotonic()
        self._items = {k: a for k, a in self._items.items() if now - a.created < LIFETIME}

    def request(self, fp: str, details: dict) -> Approval:
        self._clean()
        while len(self._items) >= MAX_PENDING:
            self._items.pop(next(iter(self._items)))
        item = Approval(fp, details)
        self._items[item.id] = item
        return item

    def decide(self, id: str, approve: bool) -> bool:
        self._clean()
        if id not in self._items:
            return False
        if approve:
            self._items[id].approved = True
        else:
            del self._items[id]
        return True

    def use(self, id: str, fp: str) -> bool:
        """Spend an approval. It works once, and only for the same request."""
        self._clean()
        item = self._items.get(id)
        if not item or not item.approved or item.fingerprint != fp:
            return False
        del self._items[id]
        return True
