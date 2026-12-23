# 08 — Cybersecurity Architecture (Apna Shield)

Status: design draft v0.1

## 1. Scope rule

Shield is **defensive**. It observes systems the user owns or is authorised to test. It does not exploit, track people, collect
credentials or take destructive action by itself.

## 2. Pipeline

```mermaid
flowchart LR
  src[journald, auditd, file integrity,<br/>packages, Zeek, Suricata] --> agent[Agent]
  agent --> norm[Normalise to ECS/OCSF-like schema]
  norm --> det[Detection rules, Sigma]
  norm --> store[(SQLite or OpenSearch)]
  det --> alert[Alerts]
  alert --> enr[Enrichment]
  enr --> case[Investigation case]
  case --> rep[Report: PDF, Markdown, JSON, STIX]
```

## 3. Editions

| | Desktop | Enterprise |
|---|---|---|
| Store | SQLite | OpenSearch + PostgreSQL |
| Endpoint | Apna agent | **Wazuh agent**, plus Apna adapter |
| Network | optional | Zeek and Suricata sensors |
| Users | one | SOC roles (see 10) |

Wazuh already provides mature fleet monitoring. The enterprise edition integrates it rather than competing with it.

## 4. Evidence model

| Label | Meaning | Requirement |
|---|---|---|
| **Confirmed evidence** | Directly observed in a preserved source | At least one source with hash, time and collector |
| **Hypothesis** | An explanation that fits the evidence | Must list supporting evidence and what would disprove it |

- AI-written findings are always created as hypotheses. Only a person can confirm one.
- Enrichment is reported as "listed by *feed* on *date*", not as "malicious".
- IP geolocation is shown as approximate network location with its source and this fixed text:
  *"An IP address does not identify a person or an exact location."*
- Attribution uses "consistent with" wording and never names an individual.

## 5. Threat intelligence

Feeds are adapters with a recorded licence, refresh time and rate limit: URLhaus, ThreatFox, MalwareBazaar, MISP, OTX, NVD, OSV,
CISA KEV, MITRE ATT&CK; VirusTotal with the user's own key. Several restrict commercial use, so each is reviewed before shipping (see 13).

Lookups reveal what is being investigated. Local feed copies are checked first; an online lookup shows which service will receive the indicator.

## 6. Forensics and malware research

- Work on **copies**. Hash (SHA-256) at intake and at export. Chain-of-custody log is append-only.
- Static analysis first: file type, strings, YARA, metadata, Ghidra hand-off.
- Samples stay in password-protected quarantine with no execute permission.
- Running samples is **not** offered on the desktop. It needs a separate, isolated lab VM (documented, later phase).

## 7. External tools

| Tool | Use | Safeguard |
|---|---|---|
| Wireshark | Packet analysis | Capture rights through the `wireshark` group, not root |
| Nmap | Inventory of own networks | Target confirmation and authorisation statement, logged |
| OWASP ZAP | Testing own web apps | Same; passive scan by default |
| Ghidra | Reverse engineering | Runs in a sandbox profile |
| Zeek / Suricata | Network monitoring | Detection only, no automatic blocking |

## 8. Response actions

Suggested, previewed, approved by a person, logged, and reversible where possible: block a domain locally, quarantine a file,
stop a process, isolate a host (enterprise, two-person approval).

## 9. Link Inspector

1. Parse and normalise; check for look-alike characters, misleading subdomains, IP-literal hosts.
2. Check local reputation data, then online feeds.
3. Domain data: RDAP registration date, DNS, certificate.
4. Follow redirects from an isolated fetcher: maximum 10 hops, time and size limits, no cookies, no JavaScript.
5. Give a verdict: **Known bad / Suspicious / No known issues / Could not check**, with the reasons. It never says "100% safe".

**Fetcher protection (SSRF):** private, loopback, link-local and cloud-metadata addresses are blocked, and re-checked after DNS and at every redirect.

**Generated links and QR codes:** the destination is shown before redirect on request, bad destinations are refused, and only total counts are kept.
IP address, device fingerprint and location are not stored. There is no option to turn that on.

**Location sharing:** a page names who is asking and why, the browser asks for permission, the person can stop at any time, and the data expires (24 hours by default).
Disguised location requests are not supported.

## 10. Known limitations / open questions

- Signature and rule-based detection misses new attacks. Shield is not an antivirus replacement or an EDR certification.
- An attacker with root on a machine can tamper with its local logs; remote forwarding reduces this.
- Phishing heuristics will give false positives; accuracy targets must come from a measured test set.
- Report text must be reviewed by a lawyer before use as legal evidence.
