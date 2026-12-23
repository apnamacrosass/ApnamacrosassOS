# 07 — AI Architecture

Status: design draft v0.1

## 1. Flow

```mermaid
flowchart LR
  app[App or CLI] --> api[apna-ai API]
  api --> cls[Classify task and data]
  cls --> pol{Policy}
  pol -->|local allowed| rt[Router]
  pol -->|cloud needed| red[Redact] --> ask[Approval dialog]
  ask -->|approved| rt
  ask -->|denied| rt2[Local fallback or clear refusal]
  rt --> loc[Ollama / llama.cpp]
  rt --> cld[Cloud provider plugin]
  loc --> out[Response with model label]
  cld --> out
  out --> log[(Local audit log, metadata only)]
```

## 2. Privacy modes

| Mode | Behaviour |
|---|---|
| **Local only** (default) | Cloud backends disabled |
| **Ask** | Local first; cloud only after per-request approval |
| **Allow for selected folders/tasks** | Remembered approvals, listed and revocable in Settings |

Hard rules that no mode overrides: detected secrets and private keys are blocked; files marked "Private" never leave the device;
organisation policy can turn cloud off for everyone.

## 3. Router

The router is a set of plain, testable rules, not another AI model.

1. **Filter** backends by policy, health, context length, required abilities (vision, tools), and memory.
2. **Score** what remains: quality for the task, expected speed, cost, battery state.
3. **Pick** the best; keep the next as fallback.
4. **Explain** the choice in one sentence in the UI.

With no network, only local backends pass step 1, so offline fallback needs no special path.

## 4. Local model tiers

| Device | Typical model size (4-bit) | Expectation |
|---|---|---|
| 8 GB RAM, no GPU | 1–4 B parameters | Short answers, simple summaries; slow |
| 16 GB RAM | 7–8 B | Useful chat and document Q&A |
| 32 GB RAM or 8–12 GB VRAM | 8–14 B | Good code help |
| 24 GB+ VRAM | 24–32 B | Strong local reasoning |

Exact models are chosen by benchmark and licence review at implementation time. Models are downloaded on first use with a
size and licence notice, and checked against a signed manifest of hashes. They are not bundled in the ISO.

## 5. Provider plugin interface

```python
class Backend(Protocol):
    id: str
    location: Literal["local", "cloud"]

    async def health(self) -> Health: ...
    async def models(self) -> list[ModelInfo]: ...
    def chat(self, request: ChatRequest) -> AsyncIterator[ChatEvent]: ...
```

Cloud plugins may contact only their declared hosts. API keys live in the Secret Service (KWallet) and are read when needed, never logged.

## 6. Document analysis (RAG)

Parse in a sandbox → split → embed locally → store in SQLite with a vector extension → retrieve → answer **with citations to file and page**.
Indexes are per collection, and deleting a collection deletes its index.

## 7. Developer features

Code generation, review, debugging, documentation and test generation for Python, Rust, C/C++ and JavaScript, through the Assistant and an `apna-ai` CLI.
- Changes are shown as a diff and applied only after approval.
- Generated tests run in a container without network. The UI shows the real output and exit code.

## 8. AI-specific risks

| Risk | Control |
|---|---|
| Prompt injection from documents, logs or web pages | External text is marked as data; tools need user approval; no silent actions |
| Wrong answers | Citations, visible model label, "verify" notes for security and legal topics |
| Tampered model files | Signed hash manifest; prefer GGUF/safetensors, never pickle |
| Data leak to cloud | Default local, approval showing exact content, secret detection |
| AI running dangerous commands | Commands are suggested, never auto-run; privileged ones also need polkit |

## 9. Quality measurement

A versioned evaluation set (English and Hindi chat, document Q&A, code tasks) runs before a default model changes.
Results are published with hardware and settings. No quality claim is made without them.

## 10. Known limitations / open questions

- Secret and personal-data detection is never perfect; approval remains the main control.
- Small local models are noticeably weaker than large cloud models, especially in Indian languages.
- NPU support is not planned for the first release.
