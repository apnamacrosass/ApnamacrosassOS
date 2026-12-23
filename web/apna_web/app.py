"""Serve the dashboard on this computer only, and join Apna AI and Link Inspector."""

import argparse
import os
import secrets
import subprocess
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import uvicorn
from apna_ai.backends import Backend, Demo, Ollama, OpenAICompatible
from apna_ai.documents import Documents
from apna_ai.service import State, app_guard, build_router
from apna_link.inspector import Inspector
from apna_link.reputation import Blocklist
from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

HOSTS = {"127.0.0.1", "localhost"}
HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


class LinkIn(BaseModel):
    url: str = Field(min_length=1, max_length=5000)
    online: bool = False


def create_app(state: State, inspector: Inspector) -> FastAPI:
    app = FastAPI(title="Apna", docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def protect(request: Request, call_next):
        # Checking the Host header stops other websites from reaching this server (DNS rebinding).
        host = request.headers.get("host", "").rsplit(":", 1)[0]
        if host not in HOSTS:
            return JSONResponse({"detail": "Wrong host."}, 421)
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response

    links = APIRouter(prefix="/v1/links", dependencies=[Depends(app_guard(state))])

    @links.post("/inspect")
    def inspect(body: LinkIn):
        return inspector.inspect(body.url, body.online).to_dict()

    @links.post("/qr")
    def qr(body: LinkIn):
        report, svg = inspector.qr_svg(body.url)
        return {"report": report.to_dict(), "svg": svg}

    app.include_router(links)
    app.include_router(build_router(state))
    app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
    return app


def backends_from_env(demo: bool) -> list[Backend]:
    env = os.environ
    out: list[Backend] = [Ollama(env.get("APNA_OLLAMA_URL", "http://127.0.0.1:11434"))]
    if url := env.get("APNA_LLAMACPP_URL"):
        out.append(OpenAICompatible("llama.cpp", url, "local"))
    if demo:
        out.append(Demo())
    if url := env.get("APNA_CLOUD_URL"):
        key, model = env.get("APNA_CLOUD_KEY", ""), env.get("APNA_CLOUD_MODEL", "")
        if not key or not model:
            raise SystemExit("APNA_CLOUD_URL also needs APNA_CLOUD_KEY and APNA_CLOUD_MODEL.")
        out.append(OpenAICompatible(env.get("APNA_CLOUD_NAME", "cloud"), url, "cloud", key, model))
    return out


def open_browser(url: str, port: int, opened: threading.Event) -> tempfile.TemporaryDirectory:
    """Open the private link. It goes through a private file, because other users can read
    the arguments of a running program. The file is removed once the dashboard has loaded,
    however slow the computer is, or when this program ends."""
    folder = tempfile.TemporaryDirectory(prefix="apna-", dir=os.environ.get("XDG_RUNTIME_DIR"))
    page = Path(folder.name) / "open.html"
    page.write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={url}">')

    def wait_and_open() -> None:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(60):
            try:
                opener.open(f"http://127.0.0.1:{port}/", timeout=1).close()
                break
            except OSError:
                time.sleep(0.5)
        subprocess.run(["xdg-open", str(page)], check=False)  # noqa: S603, S607
        opened.wait()
        folder.cleanup()

    threading.Thread(target=wait_and_open, daemon=True).start()
    return folder


def main() -> None:
    ap = argparse.ArgumentParser(prog="apna", description="Start the Apna dashboard on this computer.")
    ap.add_argument("--port", type=int, default=8800)
    ap.add_argument("--demo", action="store_true", help="add a fake model that returns fixed text")
    ap.add_argument("--open", action="store_true", help="open the dashboard in the web browser")
    ap.add_argument("--blocklist", type=Path, help="text file with known bad sites")
    ap.add_argument("--data", type=Path, default=Path.home() / ".local/share/apna")
    args = ap.parse_args()

    os.umask(0o077)  # files made here are readable by this user only
    args.data.mkdir(parents=True, exist_ok=True)
    state = State(
        backends_from_env(args.demo),
        Documents(args.data / "documents.db"),
        secrets.token_urlsafe(24),
        secrets.token_urlsafe(24),
        args.data / "audit.jsonl",
    )
    inspector = Inspector(Blocklist.from_file(args.blocklist) if args.blocklist else None)
    # The part after '#' is never sent to a server or written to its logs.
    url = f"http://127.0.0.1:{args.port}/#{state.app_token}.{state.approval_token}"
    if args.open:
        folder = open_browser(url, args.port, state.opened)  # kept until the program ends
    else:
        print(f"\n  Apna is ready. Open this private link in your browser:\n\n  {url}\n", flush=True)
    uvicorn.run(create_app(state, inspector), host="127.0.0.1", port=args.port, log_level="warning")
    if args.open:
        folder.cleanup()


if __name__ == "__main__":
    main()
