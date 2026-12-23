# 01 — Requirements Analysis

Status: design draft v0.1 · Owner: founder · Applies to: whole ecosystem

## 1. Problem statement

People and organisations who want a private, secure, AI-capable computer must today stitch together a Linux
distribution, separate AI tools, separate security tools and separate phone/desktop sync apps. Each has its own
look, its own account and its own privacy rules. APNAMACROSASS provides one coherent, local-first ecosystem
where AI and security are built in, privacy is the default and the cloud is optional.

## 2. Stakeholders and personas

| Persona | Needs | Primary products |
|---|---|---|
| **Student / home user** | Easy, attractive, fast desktop; offline AI help with study and code; safe browsing | OS, Apna AI, Link Inspector |
| **Developer** | Code assistance in Rust/Python/C++/JS, containers, terminal, reproducible tooling | OS, Apna AI dev features |
| **Security analyst / researcher** | Investigation workspace, IOC enrichment, log analysis, forensics, lab tools | Apna Shield |
| **SME IT admin** | Fleet updates, backups, endpoint monitoring, simple SOC | Apna Cloud, Shield, Enterprise |
| **Regulated enterprise (bank, university, government)** | On-prem only, RBAC, audit trail, data residency, tenant isolation | Enterprise + Cloud (self-hosted) |
| **Founder / maintainer** | Maintainable by one person with AI help; automated build, test, release | Repo, CI, docs |

## 3. Scope

### In scope
- Linux desktop distribution built on Ubuntu LTS, KDE Plasma 6, Wayland, systemd, GRUB, Calamares.
- First-party desktop apps and services (see 03).
- Hybrid AI service with local and pluggable cloud backends.
- Defensive security platform: endpoint/network monitoring, IOC enrichment, investigations, forensics helpers, reporting.
- Link Inspector (URL safety, QR codes, redirect analysis).
- Companion apps: Android, Windows, macOS; web dashboard.
- Optional self-hostable cloud backend and enterprise features.

### Out of scope (explicitly)
- Writing a new kernel, or merging Windows/macOS/Android kernels with Linux.
- Running unmodified Windows or macOS binaries natively (Wine/Proton may be offered as an optional, user-installed tool only).
- Offensive tooling, exploitation frameworks, credential harvesting, covert tracking, IP-logger links, stalkerware.
- Claiming regulatory compliance (ISO 27001, SOC 2, PCI DSS, RBI, GDPR certification) before an independent assessment.
- Attributing attacks to specific people or exact physical locations from IP data.

## 4. Functional requirements (summary)

IDs are referenced from module specs (03) and tests (12).

| ID | Requirement | Priority |
|---|---|---|
| FR-OS-01 | Installable ISO that boots on UEFI x86_64 (Secure Boot via signed shim) and installs with Calamares | Must |
| FR-OS-02 | Branded boot splash (Plymouth), login (SDDM), desktop (Plasma global theme), dock, launcher | Must |
| FR-OS-03 | Settings Center unifying KDE system settings with Apna-specific pages (AI, Shield, Connect, Privacy) | Must |
| FR-OS-04 | Software Store over Flatpak + APT (PackageKit), with signed sources only | Must |
| FR-OS-05 | Update Manager with staged, signed, reversible updates (Btrfs snapshots before upgrade) | Must |
| FR-OS-06 | Backup & Recovery: local snapshots + optional encrypted off-device backup | Must |
| FR-OS-07 | Accessibility (screen reader, high contrast, scaling, keyboard navigation) and multi-language (Hindi, English first) | Must |
| FR-OS-08 | File manager, terminal, system monitor, notifications, network, power: reuse KDE apps, branded and integrated | Must |
| FR-AI-01 | Offline chat, document Q&A, code assistance with local models | Must |
| FR-AI-02 | Pluggable cloud providers, enabled only with user-supplied keys | Should |
| FR-AI-03 | Router choosing backend by availability, hardware, task and privacy policy, with offline fallback | Must |
| FR-AI-04 | Explicit approval before any file or sensitive content leaves the device | Must |
| FR-SEC-01 | Endpoint monitoring (process, login, file integrity, package changes) with alerts | Must |
| FR-SEC-02 | IOC enrichment: domains, IPs, hashes, URLs, CVEs against licensed feeds | Must |
| FR-SEC-03 | Investigation cases with timeline; every finding labelled *confirmed evidence* or *hypothesis* | Must |
| FR-SEC-04 | Integrations: Wazuh, Zeek, Suricata, OpenSearch; launchers for Wireshark, Nmap, ZAP, Ghidra | Should |
| FR-SEC-05 | Reports exportable to PDF/Markdown/JSON (STIX 2.1 for IOCs) | Should |
| FR-LNK-01 | URL reputation, redirect chain, domain age/WHOIS/DNS, phishing heuristics, QR generation | Must |
| FR-LNK-02 | Location features only with informed consent and browser permission; no silent IP/location logging | Must |
| FR-CON-01 | Pair devices with user-confirmed code; end-to-end encrypted link; file share, notifications, clipboard | Should |
| FR-CLD-01 | Self-hosted deployment via containers; OIDC auth; RBAC; org isolation; audit logs; encrypted backups | Should |
| FR-ENT-01 | SOC dashboard, incident management, threat-intel sharing between permitted orgs | Could (later phase) |

## 5. Non-functional requirements

| Area | Requirement |
|---|---|
| Security | Secure defaults; least privilege; sandboxing (Flatpak/bubblewrap, systemd hardening); signed packages, ISOs, containers; secrets never in source |
| Privacy | No telemetry by default. Any opt-in telemetry is documented, aggregated, and revocable |
| Performance | Desktop idle RAM ≤ 1.5 GB on reference hardware; boot to login ≤ 20 s on SSD; AI router decision ≤ 50 ms |
| Hardware | Minimum: x86_64, 4 cores, 8 GB RAM, 64 GB SSD. Recommended for local AI: 16–32 GB RAM, GPU with ≥ 8 GB VRAM. ARM64 is a later target |
| Reliability | Updates are atomic or roll-backable; failed upgrade boots previous snapshot |
| Maintainability | One-person maintainable: automate builds, tests and releases; keep custom code small; reuse upstream |
| Accessibility | WCAG 2.2 AA contrast for all first-party UI |
| Localisation | All strings translatable (Qt `tr`, ICU messages, Flutter `intl`) |
| Auditability | Privileged actions logged with who/what/when; logs tamper-evident in enterprise mode |

## 6. Constraints

- Solo founder with AI assistance → favour reuse of mature upstream components over new code.
- Ubuntu and Canonical trademarks must be removed from the distribution (Canonical IP policy).
- GPL obligations from KDE, Calamares, Linux and others must be met (source availability).
- Model licences vary; only models whose licences allow the intended use may be bundled.

## 7. Success criteria for the blueprint stage

- All 14 documents exist, are consistent, and are approved by the founder.
- Phase 1 backlog is concrete enough to start without further design.

## 8. Known limitations / open questions

- **Brand name risk:** "APNAMACROSASS" may be read in English as containing an unflattering word, and it has not been
  checked against trademark registers (India IP office, WIPO, USPTO). Recommend a search before investing in logos and domains.
- Target Ubuntu release: plan uses **Ubuntu 26.04 LTS** with Plasma 6. If its Plasma packaging lags, fall back to 24.04 LTS + backports. Decide at Phase 1 start.
- Reference hardware for performance targets is not yet chosen.
