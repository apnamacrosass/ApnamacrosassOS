# Architecture Decision Log

All decisions are **Proposed** until the founder approves the blueprint.

| ID | Decision | Main reason | Rejected alternatives | Cost we accept |
|---|---|---|---|---|
| ADR-001 | Ubuntu LTS base | Hardware support, security updates, signed boot chain | Debian (older hardware support), Arch (rolling), from scratch | Trademark removal, follows Ubuntu's schedule |
| ADR-002 | Theme and extend KDE Plasma; do not write a new desktop | A new desktop takes a team years | Custom compositor, GNOME fork | Tied to Plasma changes |
| ADR-003 | Reuse Dolphin, Konsole, System Monitor | Mature and accessible | Custom versions | Less visual freedom |
| ADR-004 | APT + Btrfs snapshots for rollback | Simple on Ubuntu | Immutable image (ostree) | Weaker guarantee than an image-based OS |
| ADR-005 | Rust for privileged code, Python for AI | Memory safety where risk is highest; AI libraries | C++ or Python everywhere | Two languages |
| ADR-006 | Start from KDE Connect protocol | Working clients exist | New protocol from day one | GPL limits if code is reused |
| ADR-007 | Rule-based AI router | Testable and explainable | AI model as router | Rules need upkeep |
| ADR-008 | Local-only AI by default | Privacy promise | Cloud by default | Weaker answers on small PCs |
| ADR-009 | Integrate Wazuh for enterprise endpoints | Proven at scale | Own fleet agent | Depends on Wazuh |
| ADR-010 | No personal data in link analytics | Prevents tracking misuse | Optional detailed analytics | Less marketing data |
| ADR-011 | Monorepo, separate from HumindHub | Easier for one maintainer; unrelated products | Many repositories | Larger CI |
| ADR-012 | Flutter companions with Rust core | One UI for three platforms | Three native apps, web app only | Third UI toolkit |
