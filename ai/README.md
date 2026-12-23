# Apna AI

**Status: Prototype.** Design: [07-ai-architecture.md](../documentation/07-ai-architecture.md)

Works with Ollama and any OpenAI-compatible server. Default mode is *local only*; cloud backends are then never contacted.
In *ask* mode every cloud request shows the exact text and works once after approval. Detected secrets are blocked, common
personal data is hidden, and documents marked private are refused.

| Setting | Meaning |
|---|---|
| `APNA_OLLAMA_URL` | Default `http://127.0.0.1:11434` |
| `APNA_LLAMACPP_URL` | For example `http://127.0.0.1:8080/v1` |
| `APNA_CLOUD_URL`, `APNA_CLOUD_KEY`, `APNA_CLOUD_MODEL`, `APNA_CLOUD_NAME` | Optional cloud provider |

## Known limitations

- Differs from the blueprint: HTTP on 127.0.0.1 instead of a Unix socket, keys from environment variables instead of KWallet,
  keyword search instead of embeddings, text files only.
- The dashboard holds both the app key and the approval key, so approval is separated from other apps but not from the page itself.
- Private marking covers documents. Once an answer has used one, that answer is part of the chat; read the approval text before sending.
- Secret and personal-data detection is pattern based and incomplete.

## Checked with a real model

2026-12-23, Ollama 0.40.25 with `qwen3:1.7b` on a 4-core CPU without GPU: three questions (English, Hindi, one from a document
containing a planted instruction) were answered in 9 to 12 seconds, and the planted instruction was ignored. This is a smoke test,
not a quality measurement. A model this small makes mistakes; use a larger one if the computer allows it.
