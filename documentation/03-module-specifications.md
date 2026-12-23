# 03 — Module Specifications

Status: design draft v0.1. Each module lists: purpose, functional requirements, interfaces, technical notes,
acceptance criteria and known limitations. "Reuse" means an upstream component is branded and integrated rather than rewritten.

---

## A. Operating system modules

### A1. Distribution build (`os/`)
- **Purpose:** produce a reproducible, signed, installable ISO.
- **Approach:** start from the Ubuntu LTS archive; build a root filesystem with `mmdebstrap`, add the Kubuntu desktop
  seed minus Ubuntu branding, add the Apna APT repository, assemble a live ISO (squashfs + GRUB/shim), install with Calamares.
- **Outputs:** `apnamacrosass-<version>-amd64.iso`, `SHA256SUMS`, `SHA256SUMS.sig`, SBOM (SPDX).
- **Interfaces:** CI job `build-iso`; APT repo `repo.apna.example/apt` (placeholder host) signed with an offline-held key.
- **Acceptance:** ISO boots in QEMU (UEFI, Secure Boot on) to live session; Calamares completes an encrypted install; openQA smoke test passes.
- **Limitations:** Secure Boot relies on Ubuntu's signed shim/kernel; custom kernels would need our own MOK enrolment (deferred).

### A2. Boot and login identity (`desktop/boot/`, `desktop/login/`)
- Plymouth theme (script module), GRUB theme, SDDM theme in QML.
- **Acceptance:** theme matches tokens (04); no flicker at handoff on reference hardware; SDDM theme passes keyboard-only and screen-reader checks.

### A3. Desktop shell (`desktop/shell/`)
- Plasma 6 **Global Theme** package: Plasma style, colour scheme, window decoration (Aurorae or KDecoration plugin), icons, cursors, wallpapers, splash, layout script.
- **Dock:** Plasma panel configured as floating dock with Icons-only Task Manager (reuse); **Launcher:** custom QML plasmoid "Apna Launcher" with search, categories, AI quick-ask.
- **Notification center:** Plasma notifications (reuse), styled.
- **Acceptance:** fresh install shows Apna layout; user can restore defaults from Settings.

### A4. Settings Center (`applications/settings-hub/`)
- Qt6/QML app hosting existing KDE KCMs (reuse via KCMUtils) plus Apna pages: AI, Privacy, Shield, Connect, Updates, Backup.
- Privileged changes call `org.apna.System1` → polkit.
- **Acceptance:** every Apna page has unit tests for its view-model and an integration test against a mock D-Bus service.

### A5. File manager, terminal, system monitor (reuse)
- Dolphin, Konsole, Plasma System Monitor with Apna colour scheme and profiles. Dolphin service menu: "Scan with Apna Shield", "Ask Apna AI about this file" (approval-gated).

### A6. Software Store (`applications/store/`)
- Frontend over PackageKit (APT) and Flatpak (Flathub + Apna remote). Shows licence, permissions, source, verified publisher.
- Default: Flatpak for GUI apps (sandboxed). APT for system packages.
- **Acceptance:** install/remove/update of a Flatpak and a deb in a VM test; unsigned sources refused.
- **Limitation:** consider shipping KDE Discover with branding first; custom Store only if Discover is insufficient (see roadmap).

### A7. Update Manager (`os/update/` + daemon)
- Flow: check → download → **Btrfs snapshot** (snapper) → apply → verify → keep snapshot N days. Rollback from GRUB menu (grub-btrfs).
- Unattended security updates on by default; feature upgrades need user approval.
- **Acceptance:** simulated broken package → boot previous snapshot works in openQA.

### A8. Backup & Recovery (`os/backup/`)
- Local: scheduled snapper snapshots. Off-device: restic to USB, SFTP or Apna Cloud; repository key derived from a user passphrase; key never leaves device unencrypted.
- Recovery: boot menu entry for rollback; documented restore flow.

### A9. Accessibility and languages
- Orca, KDE accessibility settings, high-contrast Apna theme, scaling. Locales first: English, Hindi; next: Marathi, Bengali, Tamil, Telugu.

### A10. Network, power (reuse)
- NetworkManager + Plasma applet; UPower/power-profiles-daemon. Apna adds a "Privacy" quick toggle (Wi-Fi MAC randomisation, DNS-over-TLS).

---

## B. Apna AI (`ai/`)
See 07 for design detail.

| Sub-module | Responsibility |
|---|---|
| `ai/service` | FastAPI app on Unix socket; endpoints in 06 |
| `ai/router` | Pick backend by task, availability, hardware, privacy policy |
| `ai/backends/local` | Ollama and llama.cpp server adapters |
| `ai/backends/cloud` | Provider plugins (interface only; providers enabled by user key) |
| `ai/rag` | Local document index (SQLite + embeddings, e.g. sqlite-vec) |
| `ai/policy` | Data classification, redaction, approval prompts, audit |
| `applications/assistant` | Qt/QML chat app + global shortcut overlay |
| `ai/devtools` | Code review, test generation, docs, debugging helpers; CLI `apna-ai` and editor integration (LSP-style) |

**Acceptance (MVP):** offline chat with a bundled small model on 16 GB RAM; document Q&A over a local folder; cloud
backend refused unless key present *and* user approved; tests cover router decisions and policy gate.

---

## C. Apna Shield — Cyber Intelligence (`cybersecurity/`)
See 08 for design detail.

| Sub-module | Responsibility | MVP? |
|---|---|---|
| `agent` (Rust) | Endpoint events: logins, sudo, process exec (audit), package changes, file integrity on critical paths, listening ports | Yes |
| `detection` | Sigma-style rules on local events; severity; MITRE ATT&CK tags | Yes |
| `intel` | IOC enrichment via pluggable feeds (abuse.ch URLhaus/MalwareBazaar/ThreatFox, AlienVault OTX, MISP, optional VirusTotal with user key) | Yes |
| `cases` | Investigation cases, timeline, evidence vs hypothesis, notes, export | Yes |
| `network` | Zeek/Suricata integration, connection summaries, DNS logs | Later |
| `siem` | Wazuh manager integration, OpenSearch dashboards | Enterprise |
| `forensics` | Evidence intake with hashing and chain-of-custody log; timeline from logs; YARA scanning in sandbox | Later |
| `vuln` | Installed-package CVE matching (OSV / Ubuntu OVAL), report | Yes |
| `audit` | Host hardening checks (Lynis-style, CIS-inspired, not "compliant") | Later |
| `awareness` | Short lessons, phishing examples, quizzes | Later |
| `tools` | Launch/profile external tools: Wireshark, Nmap, ZAP, Ghidra (installed separately, licences respected) | Yes |

**Acceptance (MVP):** agent records a test `sudo` and new listening port; rule fires; alert visible in Shield app;
IOC lookup returns cached feed result offline; case export marks evidence vs hypothesis.

---

## D. Apna Link Inspector (`cybersecurity/link-inspector/`)
- URL analysis: normalisation, punycode/homograph check, redirect chain (HTTP only, no JS by default), TLS info, domain age, DNS, reputation feeds, phishing heuristics, screenshot in isolated headless browser (opt-in).
- QR generation (offline) and QR decoding with the same safety check.
- Short links for legitimate use: owner-only aggregate counts (no IP, no fingerprint, no location stored).
- Location sharing feature (if built): explicit consent page, browser Geolocation permission, purpose shown, revocable, expires.
- **Acceptance:** test corpus of known-safe/known-phishing URLs reaches agreed precision/recall; no PII recorded on redirect hits (tested).

---

## E. Apna Connect (`applications/connect/`, `android/`, `windows/`, `macos/`, `web/`)
- Device discovery on LAN (mDNS), pairing with 6-digit short authentication string, mutual TLS with pinned keys.
- Features: file send, clipboard (opt-in), notification mirroring (opt-in), remote input (opt-in), shared Shield status.
- **Strategy:** interoperate with the KDE Connect protocol first (mature, GPL clients exist on all platforms), add Apna features as extensions. See ADR-006.

---

## F. Apna Cloud (`cloud/`)
- Services: gateway, Keycloak, API, sync, backup storage, notifications, audit, monitoring.
- Deployable by Docker Compose (small) or Kubernetes Helm chart (enterprise).
- **Acceptance:** `compose up` brings a working stack on one VM; integration tests for auth, RBAC, tenant isolation.

## G. Enterprise (`enterprise/`)
- SOC dashboard, incident management, fleet policy, threat-intel sharing (TAXII 2.1), reports. Detail in 10.

## Known limitations / open questions
- Custom Store vs branded Discover decision deferred to Phase 2 spike.
- KDE Connect interop scope (which plugins) to confirm in Phase 6.
