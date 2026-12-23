# 06 — API Architecture

Status: design draft v0.1. All examples are proposals; no endpoint exists yet.

## 1. Four API surfaces

| Surface | Transport | Consumers | Authentication |
|---|---|---|---|
| System API | D-Bus system bus | Desktop apps | Unix user + polkit |
| Local AI and Shield API | HTTP/JSON over Unix socket | Desktop apps, CLI | Peer credentials + app token |
| Device link | Mutual TLS on LAN | Paired devices | Pinned device certificates |
| Cloud API | HTTPS, REST + WebSocket | All clients | OIDC access token |

Contracts are written first (OpenAPI 3.1, D-Bus XML) and clients are generated from them.

## 2. System API: `org.apna.System1`

| Method | Polkit action | Default policy |
|---|---|---|
| `CheckUpdates()` | none | allowed |
| `ApplyUpdates(ids) → job` | `org.apna.system.update` | admin password |
| `CreateSnapshot(label) → id` | `org.apna.system.snapshot` | active user |
| `Rollback(id)` | `org.apna.system.rollback` | admin password, every time |
| `SetPolicy(key, value)` | `org.apna.system.policy` | admin password |

Signals: `JobProgress(job, percent, stage)`, `JobFinished(job, result, message)`.
There is deliberately **no** generic "run command as root" method.

## 3. Local AI API: `/run/apna/ai.sock`

| Method and path | Purpose |
|---|---|
| `GET /v1/health` | Status and backends |
| `GET /v1/models` | Installed and available models |
| `POST /v1/chat` | Chat, streamed as server-sent events |
| `POST /v1/route/preview` | Explain which backend would be used and why, without running it |
| `POST /v1/collections/{id}/documents` | Add a document to a local index |
| `POST /v1/approvals/{id}` | Approve or deny a pending cloud request |

```json
POST /v1/chat
{ "messages": [{"role": "user", "content": "Explain this error"}],
  "attachments": ["file-handle-1"],
  "policy": {"privacy": "ask", "max_cost": 0} }
```

If a cloud model is needed, the service answers with `409 approval_required` and an approval record: provider, model, exact
content to be sent, redactions made and estimated cost. Nothing leaves the device before approval.
**An approval can only be granted by the trusted approval UI**, not by the app that made the request.

## 4. Shield API: `/run/apna/shield.sock`

`GET /v1/alerts`, `POST /v1/alerts/{id}/ack`, `POST /v1/enrich`, `GET|POST /v1/cases`, `POST /v1/cases/{id}/findings`,
`POST /v1/links/inspect`, `POST /v1/cases/{id}/export`.

```json
{ "statement": "Host contacted a domain listed by a malware feed",
  "status": "confirmed_evidence",
  "sources": [{"type": "dns_log", "sha256": "…", "collected_at": "2027-03-01T10:15:00Z"}],
  "confidence": "high", "attack_technique": "T1071.004" }
```

`status` is `confirmed_evidence` or `hypothesis`. The API rejects `confirmed_evidence` when `sources` is empty.

## 5. Cloud API: `/api/v1`

| Group | Examples |
|---|---|
| Identity | `GET /me`, `GET /orgs/{org}/members`, `PUT /orgs/{org}/members/{id}/role` |
| Devices | `GET /devices`, `POST /devices/enroll`, `DELETE /devices/{id}` |
| Sync | `GET /sync/{collection}?since=`, `PUT /sync/{collection}/{id}` (ciphertext) |
| Backup | `POST /backups`, `GET /backups/{id}/manifest` |
| Security | `GET /orgs/{org}/alerts`, `GET|POST /orgs/{org}/incidents` |
| Audit | `GET /orgs/{org}/audit` |

## 6. Common rules

- **Versioning:** version in the path. Additive changes only within a version. Deprecation notice of at least 6 months.
- **Errors:** RFC 9457 problem details with a stable `code`.
- **Lists:** cursor pagination. **Writes:** `Idempotency-Key` header.
- **Limits:** per user, device and organisation; `429` with `Retry-After`.
- **Authorisation:** checked in the API and again in the database (row-level security).
- **Logs:** request ID and actor, never tokens, prompts or file contents.

## 7. Device link protocol

1. Discover on the LAN (mDNS). 2. Exchange certificates over TLS. 3. Both screens show the same short code; both users confirm.
4. Pin certificates. 5. Exchange capabilities; every capability starts **off** except pairing status.
Unpairing deletes the pinned key on both sides at next contact, and locally at once.

## 8. Known limitations / open questions

- Sandboxed Flatpak apps cannot reach these sockets by default; a portal-style broker is needed.
- Sync conflict handling (last-writer-wins or CRDT) is to be decided per data type in Phase 5.
