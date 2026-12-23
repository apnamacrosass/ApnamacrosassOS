# 14 — Development Roadmap

Status: design draft v0.1

Estimates assume **one full-time founder using AI coding tools**. They are rough planning ranges, not commitments. Part-time work
at about 15 hours a week takes roughly 2.5 times longer. AI writes code quickly; testing on hardware, security review, packaging,
design judgement and user feedback set the pace.

## 1. Phases

| Phase | Result | Estimate | Exit criteria |
|---|---|---|---|
| **0 Blueprint** | These documents | Now | Founder approval |
| **1 Foundation** | Own repository, CI, tokens, logo, theme, first ISO | 2–3 months | ISO installs in a VM (TC-01) |
| **2 OS alpha** | Settings Hub, updates with rollback, backup, Welcome app | 2–3 months | TC-02, 03, 08, 14; works on 2 real laptops |
| **3 Apna AI MVP** | Local chat, documents, router, approval gate | 2–3 months | TC-04 to 07 |
| **→ Public beta** | **OS + AI** | **6–9 months in total** | Release gate (12 §5) |
| **4 Shield desktop** | Agent, alerts, cases, Link Inspector | 4–6 months | TC-09, 10, 12 |
| **5 Cloud and web** | Self-hosted stack, sync, web dashboard | 4–6 months | TC-11 |
| **6 Companions** | Android, then Windows, then macOS | 5–8 months | TC-13; store approval |
| **7 Enterprise** | SOC, fleet, sharing, high availability | 9–12+ months | Pilot customer, external penetration test |

**Whole vision: about 2.5–4 years** full-time solo. A team of 4–6 experienced people might take 12–18 months.

## 2. Cut line

If time or money is short, ship **Phases 1–3 only**: a polished, private, AI-ready Linux desktop. It is useful alone and proves demand
before the larger security and enterprise work.

## 3. First 30 days after approval

| Week | Work |
|---|---|
| 1 | New repository, licence, CI with lint/secret/licence checks, name search |
| 2 | Theme from tokens: colour scheme, SDDM, Plymouth, wallpapers |
| 3 | ISO build script in a container; boot in QEMU |
| 4 | Calamares branding, encrypted install test, first demo |

## 4. Likely costs

Domain · Android developer account (one-time) · Apple Developer Program (yearly) · Windows code-signing certificate (yearly) ·
two hardware security keys · two test laptops, one with a GPU · build server and ISO hosting · trademark filing · external security review (largest item).
Prices change, so get quotes when each is needed.

## 5. Main project risks

| Risk | Response |
|---|---|
| Scope too large for one person | Cut line, one phase at a time |
| Maintenance grows with each app | Reuse upstream, few forks |
| Burnout or single point of failure | Succession plan, early community |
| Security bug harms users | Threat model, external review, fast updates |
| No user demand | Public beta after Phase 3, then decide |

## Founder decisions needed before Phase 1

1. **Approve** the blueprint, or list changes.
2. **Scope:** agree the cut line (recommended: Phases 1–3 first).
3. **Name:** keep APNAMACROSASS or choose another after a trademark and language check.
4. **Repository:** separate repository (recommended) or stay inside `humindhub`.
5. **Licence:** Apache-2.0 + GPL-3.0-or-later (recommended).
6. **Base:** Ubuntu 26.04 LTS (recommended) or 24.04 LTS.
7. **Availability:** full-time or part-time, so dates can be planned.
