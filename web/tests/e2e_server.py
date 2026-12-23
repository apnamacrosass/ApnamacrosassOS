"""Server for the browser test: a local model that can be switched off, and a fake cloud."""

import uvicorn
from apna_ai.documents import Documents
from apna_ai.service import State
from apna_link.inspector import Inspector
from apna_web.app import create_app


class Model:
    def __init__(self, id, location):
        self.id, self.location, self.url = id, location, f"https://{id}.example/v1"

    async def models(self):
        return ["test-model"]

    async def chat(self, model, messages):
        yield f"<img src=x onerror=alert(1)> {self.id} received: "
        yield messages[-1]["content"]


state = State([Model("local-test", "local"), Model("cloud-test", "cloud")], Documents(), "app", "ui")
uvicorn.run(create_app(state, Inspector()), host="127.0.0.1", port=8801, log_level="warning")
