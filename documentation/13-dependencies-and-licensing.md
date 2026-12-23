# 13 — Dependencies and Licensing

Status: design draft v0.1. Written from general knowledge, **not** from a check of each project's current licence file.
Verify every row before shipping. This is not legal advice.

## 1. Main dependencies

| Component | Licence | Use | Risk / duty |
|---|---|---|---|
| Linux kernel | GPL-2.0 | Ubuntu binary | Offer source |
| Ubuntu archive | Many | Base | **Trademark:** remove Ubuntu branding; review Canonical's IP policy for redistribution |
| KDE Plasma, Dolphin, Konsole | GPL / LGPL | Desktop | Offer source for changes |
| Qt 6 | LGPL-3.0 / GPL / commercial | UI | Link dynamically; some modules are GPL-only |
| Calamares | GPL-3.0-or-later | Installer | Offer source |
| systemd | LGPL-2.1+ | Init | Low |
| GRUB | GPL-3.0+ | Boot | Use Ubuntu's signed build |
| Flatpak | LGPL-2.1+ | Apps | Low |
| Rust, FastAPI, React | MIT/Apache-2.0, MIT, MIT | Code | Keep notices |
| Flutter | BSD-3-Clause | Companions | Keep notices |
| PostgreSQL | PostgreSQL licence | Database | Low |
| OpenSearch | Apache-2.0 | Search | Low |
| Keycloak | Apache-2.0 | Identity | Low |
| llama.cpp, Ollama | MIT | AI runtime | Low; models are separate |
| Wazuh | GPL-2.0 (agent/manager) | SIEM | Integrate over API |
| Zeek | BSD-3-Clause | Network | Low |
| Suricata | GPL-2.0 | Network | Separate process |
| Wireshark | GPL-2.0+ | Tool | Separate program |
| Ghidra, OWASP ZAP | Apache-2.0 | Tools | Low |
| **Nmap** | **NPSL** (custom) | Tool | **Restricts bundling in commercial products.** User installs it; do not bundle without legal review |
| Grafana, Loki | AGPL-3.0 | Monitoring | Unmodified, separate service |
| Prometheus | Apache-2.0 | Monitoring | Low |
| restic | BSD-2-Clause | Backup | Low |
| KDE Connect | GPL-2.0/3.0 | Device link | Clean protocol implementation, or accept GPL |
| Inter, Noto, JetBrains Mono | OFL-1.1 | Fonts | Include licence |

## 2. Not covered by software licences

- **AI models:** each has its own terms. Prefer Apache-2.0 or MIT models. Record licence, source and hash for each.
- **Threat feeds:** many are free only for non-commercial use, or forbid redistribution. A commercial edition may need paid agreements.
- **Media codecs:** some have patent licences; leave them to user-installed packages.

## 3. First-party licence (recommendation)

| Part | Licence | Reason |
|---|---|---|
| Services, SDKs, core | Apache-2.0 | Patent grant, business-friendly |
| Code derived from KDE or Calamares | GPL-3.0-or-later | Required or compatible |
| Documentation | CC BY 4.0 | Easy reuse |
| Name and logo | Trademark, not open | Protects the brand |

Income can come from support, hosted services and enterprise features, which works with open source.

## 4. Policy for new dependencies

Add one only if it solves a real need, is maintained, has a compatible licence, and is safer than writing our own.
Record it in this file in the same pull request. CI blocks unknown licences.

## 5. Known limitations / open questions

- Export rules for encryption and security tools need a check before international distribution.
- A lawyer should review the Ubuntu, Nmap and feed questions before any commercial release.
