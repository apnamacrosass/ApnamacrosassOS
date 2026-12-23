# 11 — Security Threat Model

Status: design draft v0.1 · Method: STRIDE per trust boundary (see 02 §5)

## 1. What we protect

User files and credentials · AI prompts and documents · signing keys · investigation evidence · tenant data · integrity of updates.

## 2. Who might attack

| Actor | Example | In scope |
|---|---|---|
| Remote criminal | Phishing, malware, exposed service | Yes |
| Malicious app or package | Hostile Flatpak, dependency attack | Yes |
| Device thief | Stolen laptop, powered off | Yes |
| Malicious tenant or insider | Analyst reading other data | Yes |
| Malicious content | Prompt injection in a document or log | Yes |
| State-level attacker with physical access | Firmware implant | Partly; not promised |

## 3. Threats and controls

| ID | Threat | Type | Risk | Main controls |
|---|---|---|---|---|
| T01 | Update signing key stolen, malicious update sent to all | Tampering | **Critical** | Offline key on hardware token, separate CI key, manual approval, revocation plan, reproducible builds |
| T02 | Dependency or build system compromised | Tampering | **Critical** | Lock files, pinned CI actions by hash, scanning, SBOM, build provenance, few dependencies |
| T03 | Local app abuses system daemon to gain root | Elevation | High | Small typed API, polkit, input validation, fuzzing, no shell calls |
| T04 | Local app sends user files to cloud AI | Disclosure | High | Approval only in trusted UI, peer credentials, egress allow-list |
| T05 | Prompt injection makes AI act or leak data | Tampering | High | External text is data, tool approval, no silent network access |
| T06 | Shield agent parser bug exploited by crafted log/file | Elevation | High | Rust, reduced privileges, parsers in sandbox, fuzzing |
| T07 | Link Inspector used to reach internal network (SSRF) | Disclosure | High | Address filtering after DNS and per redirect, isolated network |
| T08 | Attacker-in-the-middle during pairing | Spoofing | High | Short code compared on both screens, pinned certificates |
| T09 | Cross-tenant data access | Disclosure | High | Row-level security, per-tenant keys, automated tests |
| T10 | Stolen laptop | Disclosure | High | LUKS2 encryption offered by default, screen lock |
| T11 | Security tools misused against others | Abuse | High | No offensive features, target confirmation, logging, usage policy |
| T12 | Short links or location page used to track someone | Abuse | High | No personal data collected, visible consent, expiry, abuse reporting |
| T13 | Audit log altered to hide actions | Repudiation | Medium | Append-only, hash chain, remote copy |
| T14 | Malicious model file | Tampering | Medium | Signed hashes, safe formats, sandboxed runtime |
| T15 | API flooding | Denial | Medium | Rate limits, quotas, timeouts |
| T16 | Secret committed to Git | Disclosure | Medium | Pre-commit and CI scan, rotation procedure |
| T17 | Lost backup passphrase | Loss | Medium | Recovery key printed at setup; we cannot recover it |
| T18 | Founder unavailable or account taken over | All | High | Hardware security keys, second trusted key holder, documented succession |

## 4. Baseline controls

- **Services:** systemd `NoNewPrivileges`, `ProtectSystem=strict`, `PrivateTmp`, `SystemCallFilter`; AppArmor profiles.
- **Network:** inbound firewall closed by default; no service listens on the LAN until the user enables it.
- **Crypto:** established libraries only (rustls, libsodium/RustCrypto, LUKS2, age/restic). No home-made algorithms.
- **Keys:** root signing key offline; CI holds only short-lived identities.

## 5. Vulnerability handling

`SECURITY.md` with a private reporting address, acknowledgement within 3 working days, coordinated disclosure (90 days), signed advisories.
Target fix time: critical 7 days, high 30 days. Ubuntu security updates pass through **without waiting** for Apna releases.

## 6. Accepted risks

- Root on a running machine defeats local protections.
- Applications installed outside the store are not sandboxed.
- Detection cannot be complete.

## 7. Known limitations / open questions

- This is a paper model. Each module needs its own review before code, and the whole needs an external review before stable release.
