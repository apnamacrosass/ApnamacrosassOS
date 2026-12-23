# 02 — System Architecture

Status: design draft v0.1

## 1. Architectural principles

1. **Reuse upstream, own the integration.** Linux, systemd, KDE Plasma, Dolphin, Konsole, Calamares, Flatpak are
   used as they are and branded. First-party code goes where it adds value: shell experience, AI, security, connect, cloud.
2. **Local-first.** Every desktop feature works offline and without an account.
3. **Privilege separation.** UI never runs as root. Privileged work goes through small system services and polkit prompts.
4. **One contract per boundary.** D-Bus on the desktop, HTTP over a Unix socket for the local AI, REST/OpenAPI for the cloud,
   a versioned encrypted protocol between devices.
5. **Replaceable parts.** AI backends, threat-intel feeds and cloud providers are plugins behind interfaces.

## 2. Ecosystem context

```mermaid
flowchart LR
  user((User)) --> OS[APNAMACROSASS OS desktop]
  user --> Mobile[Android companion]
  user --> WinMac[Windows / macOS companion]
  user --> Web[Web dashboard]
  OS <-->|E2E encrypted device link| Mobile
  OS <-->|E2E encrypted device link| WinMac
  OS -. optional sync .-> Cloud[(Apna Cloud<br/>self-hosted or hosted)]
  Mobile -. optional .-> Cloud
  WinMac -. optional .-> Cloud
  Web --> Cloud
  OS -. user-approved only .-> AIProv[Cloud AI providers]
  OS -. feeds .-> TI[Threat-intel feeds]
```

## 3. Desktop OS layers

```mermaid
flowchart TB
  subgraph L5[Experience layer - Qt6/QML, user session]
    Shell[Plasma + Apna global theme<br/>dock, launcher, notifications]
    Apps[Apna apps: Settings Hub, Store, Assistant,<br/>Shield, Link Inspector, Connect, Welcome]
    KDE[Reused KDE apps: Dolphin, Konsole,<br/>System Monitor, Spectacle]
  end
  subgraph L4[Session services - Rust, user]
    apnad_s[apna-sessiond<br/>notifications bridge, AI client, connect agent]
    aiservice[apna-ai<br/>Python FastAPI on Unix socket]
  end
  subgraph L3[System services - Rust, root or dedicated users, hardened]
    apnad[apna-sysd<br/>policy, updates, snapshots]
    shieldd[apna-shield-agent<br/>endpoint telemetry]
    ollama[Ollama / llama.cpp server<br/>user: apna-ai]
  end
  subgraph L2[Platform]
    sysd[systemd, journald, polkit, D-Bus]
    pk[PackageKit, APT, Flatpak]
    nm[NetworkManager, PipeWire, UPower]
    sec[AppArmor, nftables, auditd, Btrfs snapshots]
  end
  subgraph L1[Boot and kernel]
    fw["UEFI → shim → GRUB → Ubuntu Linux kernel → Plymouth → SDDM"]
  end
  L5 --> L4 --> L3 --> L2 --> L1
  Apps -->|D-Bus + polkit| apnad
  Apps -->|HTTP/Unix socket| aiservice
  aiservice --> ollama
```

### Key components

| Component | Language | Runs as | Responsibility |
|---|---|---|---|
| `apna-sysd` (system daemon) | Rust | root, systemd-hardened, D-Bus `org.apna.System1` | Update orchestration, snapshot before change, privileged settings; every method guarded by polkit action |
| `apna-sessiond` | Rust | user | Session glue: settings sync, connect agent, AI client cache, notifications |
| `apna-ai` | Python 3.12+, FastAPI | dedicated user `apna-ai`, socket `/run/apna/ai.sock` (group `apna-ai-clients`) | AI router, local and cloud backends, document indexing, approval gate |
| `apna-shield-agent` | Rust | root with capabilities dropped to minimum (CAP_AUDIT_READ, CAP_DAC_READ_SEARCH) | Collect endpoint events from journald/auditd/fanotify, file integrity, ship to local store |
| `apna-shield` service | Python | user `apna-shield` | Rules, enrichment, cases, reports; local SQLite (desktop) or PostgreSQL/OpenSearch (enterprise) |
| Apna apps | C++/QML | user | UI only; no direct privileged access |

## 4. Cloud and enterprise architecture (optional)

```mermaid
flowchart LR
  clients[Desktops, phones, web] -->|TLS 1.3| gw[API gateway<br/>Caddy or Envoy]
  gw --> idp[Keycloak<br/>OIDC, MFA, org realms]
  gw --> api[apna-cloud-api<br/>FastAPI or Rust/axum]
  api --> pg[(PostgreSQL<br/>RLS per org)]
  api --> os[(OpenSearch<br/>per-org indices)]
  api --> obj[(S3-compatible object store<br/>client-side encrypted blobs)]
  api --> q[Job queue]
  q --> workers[Enrichment, report, backup workers]
  api --> audit[(Append-only audit log)]
  mon[Prometheus + Grafana + Loki] -.-> api
```

- **Sync and backups are end-to-end encrypted.** Keys are derived on the client; the server stores ciphertext.
- **Enterprise data stays on customer infrastructure by default**; the same containers run on-prem (see 10).

## 5. Trust boundaries

| # | Boundary | Control |
|---|---|---|
| TB1 | User apps → system daemon | D-Bus policy + polkit (admin auth for privileged actions) |
| TB2 | Any client → `apna-ai` | Unix socket permissions; per-request caller identity via `SO_PEERCRED` |
| TB3 | `apna-ai` → cloud AI | Approval gate, redaction, key from Secret Service, egress allow-list |
| TB4 | Device ↔ device | Pairing with short authentication string; mutual TLS with pinned keys |
| TB5 | Client ↔ Apna Cloud | OIDC tokens, TLS, E2E encryption for user content |
| TB6 | Org ↔ org (enterprise) | Tenant ID enforced by Postgres RLS + separate OpenSearch indices + per-org keys |
| TB7 | Untrusted content (URLs, files, samples) → analysis | Isolated sandbox (bubblewrap/containers, no network unless needed, resource limits) |

## 6. Data storage overview

| Data | Location | Protection |
|---|---|---|
| User files | `~/` on LUKS2-encrypted disk (installer default) | Full-disk encryption |
| AI chat history, document index | `~/.local/share/apna/ai/` | User-only permissions; optional encryption with KWallet key |
| Secrets (API keys) | Secret Service (KWallet) | Never in config files or logs |
| Shield events (desktop) | `/var/lib/apna/shield/` SQLite | Root-readable; rotated |
| Cloud data | PostgreSQL/OpenSearch/object store | TLS, encryption at rest, RLS, E2E for user content |

## 7. Known limitations / open questions

- Choice between FastAPI and Rust (axum) for `apna-cloud-api`: FastAPI is faster to build; axum shares code with the agent. Default: FastAPI first, revisit in Phase 5.
- Immutable/atomic OS (e.g., ostree) was considered and deferred: Btrfs snapshots + APT is simpler on an Ubuntu base. See ADR-004.
