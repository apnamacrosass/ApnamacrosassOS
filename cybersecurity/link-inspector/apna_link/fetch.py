"""Follow redirects safely: public addresses only, no cookies, no JavaScript, no page body."""

import ssl
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlsplit

import httpx

from .analyze import InvalidUrl, ParsedUrl, parse
from .netguard import BlockedAddress, resolve_public

MAX_HOPS = 10
TOTAL_SECONDS = 15.0


@dataclass
class Trace:
    hops: list[dict] = field(default_factory=list)
    final_url: str | None = None
    error: str | None = None


def _request(client: httpx.Client, p: ParsedUrl, address: str) -> tuple[int, str | None]:
    parts = urlsplit(p.url)
    ip = f"[{address}]" if ":" in address else address
    target = f"{p.scheme}://{ip}:{p.port}{parts.path}" + (f"?{parts.query}" if parts.query else "")
    # Connect to the checked address, but keep the real name for the Host header and certificate.
    with client.stream(
        "GET", target, headers={"Host": parts.netloc}, extensions={"sni_hostname": p.host}
    ) as response:
        return response.status_code, response.headers.get("location")


def trace(start: ParsedUrl, resolve: Callable[[str, int], str] = resolve_public) -> Trace:
    result = Trace()
    current = start
    deadline = time.monotonic() + TOTAL_SECONDS
    headers = {"User-Agent": "ApnaLinkInspector/0.1", "Accept": "*/*"}
    for _ in range(MAX_HOPS + 1):
        if time.monotonic() > deadline:
            result.error = "The check took too long."
            return result
        try:
            address = resolve(current.host, current.port)
            # A new client per hop: no cookies or connections are shared. trust_env=False means
            # a proxy cannot bypass the address check.
            with httpx.Client(
                trust_env=False, follow_redirects=False, timeout=5.0, headers=headers
            ) as client:
                status, location = _request(client, current, address)
        except BlockedAddress as exc:
            result.error = f"Blocked for safety: {exc}."
            return result
        except httpx.ConnectError as exc:
            cert = isinstance(exc.__cause__, ssl.SSLError) or "CERTIFICATE" in str(exc)
            result.error = (
                "The security certificate is not valid." if cert else "Could not connect to the site."
            )
            return result
        except (httpx.RemoteProtocolError, httpx.InvalidURL):
            result.error = "The site sent an invalid answer or redirect."
            return result
        except (OSError, httpx.HTTPError):
            result.error = "Could not connect to the site."
            return result
        result.hops.append({"url": current.url, "status": status})
        if status not in {301, 302, 303, 307, 308} or not location:
            result.final_url = current.url
            return result
        try:
            current = parse(urljoin(current.url, location))
        except InvalidUrl as exc:
            result.error = f"It redirects to an invalid link: {exc}."
            return result
    result.error = "It redirects too many times."
    return result
