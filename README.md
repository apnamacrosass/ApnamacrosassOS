# APNAMACROSASS: Ecosystem Blueprint

> **Status:** a first **prototype** of Apna AI, Link Inspector and a local dashboard works, and an **alpha** live ISO of
> the OS boots and installs in a virtual machine. It has not been tried on a real computer.
> Everything else in this folder is **design only**. Each module README states its own status.

## Screenshots

Taken from the alpha OS running in a virtual machine.

| Desktop | Link check |
|---|---|
| ![Desktop with the Apna theme](os/screenshots/desktop.png) | ![Link check warning about g00gle.com](os/screenshots/link-check.png) |
| **Installer** | **Login after installation** |
| ![Installer with disk encryption](os/screenshots/installer.png) | ![Login screen](os/screenshots/login.png) |

## Web version

[`docs/`](docs) is a small web version for phones and computers: link check, QR code, notes and a calculator.
It is not the full OS and has no AI. Everything runs in the visitor's browser. Any static host can serve the
folder. It is live at <https://apnamacrosass.github.io/ApnamacrosassOS/>, where the root `index.html` opens it.
Test it with `node web/tests/online.cjs`. The project's documents are in [`documentation/`](documentation).

## Try the prototype

Needs Python 3.12+ on Linux or macOS. From this folder:

```bash
scripts/start.sh
```

Open the private link it prints. For real AI answers, install [Ollama](https://ollama.com) and download a model that fits
your computer. Without a model, Link Inspector still works; `--demo` adds a clearly labelled fake model for trying the screens.

| Part | Code | Notes |
|---|---|---|
| Link Inspector | [cybersecurity/link-inspector](cybersecurity/link-inspector) | Pattern checks, safe redirect tracing, local blocklist, QR |
| Apna AI | [ai](ai) | Local-first router, approval before cloud, document search |
| Dashboard | [web](web) | Hinglish, Hindi, English; runs on this computer only |
| Live OS image | [os](os) | Ubuntu 26.04 base, KDE Plasma 6, Apna theme; build and limits are described there |

APNAMACROSASS is a planned, modular, security-first computing ecosystem made of five
product lines that share one design language and one set of APIs:

| Product line | What it is | Primary tech |
|---|---|---|
| **APNAMACROSASS OS** | A Linux desktop distribution (Ubuntu LTS + KDE Plasma 6 + Wayland) with its own identity, shell apps and services | Debian packaging, Qt6/QML, Rust |
| **APNA AI** | Hybrid local + cloud AI with a privacy-aware router | Python/FastAPI, llama.cpp, Ollama |
| **APNA CYBER INTELLIGENCE** (product name: *Apna Shield*) | Defensive endpoint, network, forensics and investigation platform | Rust agent, Python services, OpenSearch |
| **APNA CONNECT** | Companion apps and secure device link for Android, Windows, macOS and web | Flutter, React, Rust core |
| **APNA CLOUD** | Optional, self-hostable sync, identity, backup and SOC backend | PostgreSQL, Keycloak, OpenSearch, containers |

## Blueprint documents

Read them in order. Each one ends with a **Known limitations / open questions** section.

| # | Document | Answers |
|---|---|---|
| 01 | [Requirements analysis](documentation/01-requirements.md) | Who it is for, what it must and must not do |
| 02 | [System architecture](documentation/02-system-architecture.md) | Layers, components, trust boundaries |
| 03 | [Module specifications](documentation/03-module-specifications.md) | Each module: functions, interfaces, acceptance criteria |
| 04 | [UI/UX design system](documentation/04-design-system.md) | Brand, colour tokens, type, components, screens |
| 05 | [Repository architecture](documentation/05-repository-architecture.md) | Folder layout, boundaries, build and CI |
| 06 | [API architecture](documentation/06-api-architecture.md) | D-Bus, local HTTP, cloud REST, device protocol |
| 07 | [AI architecture](documentation/07-ai-architecture.md) | Router, local/cloud backends, privacy gates |
| 08 | [Cybersecurity architecture](documentation/08-cybersecurity-architecture.md) | Shield modules, investigation model, Link Inspector |
| 09 | [Cross-platform strategy](documentation/09-cross-platform-strategy.md) | What runs where and why |
| 10 | [Enterprise deployment](documentation/10-enterprise-deployment.md) | Tenancy, RBAC, on-prem topologies |
| 11 | [Threat model](documentation/11-threat-model.md) | STRIDE per component, mitigations |
| 12 | [Testing strategy](documentation/12-testing-strategy.md) | Test pyramid, ISO testing, security gates |
| 13 | [Dependencies and licensing](documentation/13-dependencies-and-licensing.md) | Every major dependency, licence, risk |
| 14 | [Development roadmap](documentation/14-roadmap.md) | Phases, milestones, exit criteria |
| — | [Architecture decision log](documentation/decisions/ADR-log.md) | Why each big choice was made |
| — | [Design tokens](branding/tokens.json) | Machine-readable colour/type/spacing values |

## Ground rules carried through every document

1. **Honest status.** A feature is "done" only when it has code, tests that ran and passed, and docs.
   Mockups are labelled as mockups.
2. **Secure defaults, least privilege, human approval** for every privileged or destructive action.
3. **Local first.** Everything works offline and without an account. The cloud is optional.
4. **No hidden tracking, no covert surveillance, no offensive automation.** Security tooling is defensive
   and used only with authorisation.
5. **No kernel mixing.** One Linux kernel on the desktop. Other platforms get native companion apps.
6. **Original identity.** No Windows, macOS, Ubuntu or other protected branding or assets.

## Decisions waiting for the founder

These are listed in full in [14-roadmap.md §Founder decisions](documentation/14-roadmap.md#founder-decisions-needed-before-phase-1).
The most important:

- Approve the blueprint, or name the sections to change.
- Confirm the **brand name** after a trademark search (see note in 01-requirements §8).
- Choose the **repository home**: done: this is its own repository.
- Choose the **licence** for first-party code (recommendation: Apache-2.0, with GPL-3.0-or-later for KDE-derived parts).
