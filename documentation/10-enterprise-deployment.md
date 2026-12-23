# 10 — Enterprise Deployment Architecture

Status: design draft v0.1

## 1. Deployment models

| Model | For | Shape |
|---|---|---|
| **S: single server** | Small business, lab | Docker/Podman Compose on one VM |
| **M: high availability** | University, mid-size company | 3+ node Kubernetes, replicated PostgreSQL and OpenSearch |
| **L: isolated** | Bank, government | As M, air-gapped, updates by signed offline bundle |
| **Hosted** | Users who choose it | Run by the brand owner; only after an operations team exists |

Starting sizes to be confirmed by load tests: S 8 vCPU, 32 GB RAM, 500 GB; M 3 × 16 vCPU, 64 GB.

## 2. Network zones

```mermaid
flowchart LR
  ep[Endpoints] -->|TLS| dmz[Gateway zone]
  adm[Admins, MFA, VPN] --> dmz
  dmz --> app[Application zone]
  app --> data[Data zone: PostgreSQL, OpenSearch, object store]
  app --> ai[On-prem AI zone, GPU]
  app -. allow-list only .-> ext[Threat feeds, updates]
```

By default the only outbound traffic is feed and update downloads. In model L there is none.

## 3. Tenant isolation

- Row-level security on every tenant table; the application role cannot bypass it.
- Separate OpenSearch indices and roles per organisation.
- Separate encryption key per organisation, held in the customer's KMS/HSM or Vault-compatible store.
- An automated test tries cross-tenant reads on every endpoint, in every build.
- Regulated customers get a dedicated instance, not shared tenancy.

## 4. Roles

| Role | Alerts | Incidents | Response actions | Users | Settings | Audit log |
|---|---|---|---|---|---|---|
| Viewer | read | read | – | – | – | – |
| Analyst | triage | edit | request | – | – | – |
| Incident lead | triage | manage | approve | – | – | – |
| Admin | – | – | – | manage | manage | – |
| Auditor | read | read | – | read | read | read |

Admins do not get case contents automatically. The person who requests an isolation action cannot approve it.

## 5. SOC and incident flow

Alert → triage → incident → investigate → contain (approved) → eradicate → recover → review.
Each incident has severity, owner, timeline, evidence, decisions and a closing report. Metrics: time to acknowledge, time to contain, false-positive rate.

## 6. Intelligence sharing

Off by default. STIX 2.1 over TAXII 2.1, with Traffic Light Protocol labels. A preview shows exactly what will be shared, and personal data and internal hostnames are removed.

## 7. Backup and recovery

| | Target |
|---|---|
| Maximum data loss (RPO) | 15 minutes (M/L), 24 hours (S) |
| Recovery time (RTO) | 4 hours (M/L), 1 day (S) |

3-2-1 backups, encrypted, one copy immutable. Restore is tested every quarter; an untested backup is reported as unverified.

## 8. Compliance support

The product can help with evidence for ISO/IEC 27001, SOC 2, PCI DSS, RBI and CERT-In directions, India's DPDP Act and GDPR: audit logs, access reviews, retention controls.
**It is not certified or compliant with any of them.** That needs an independent assessment of a real deployment. CERT-In and sector reporting deadlines must be confirmed with a qualified adviser.

## 9. Before selling to a bank or government

Independent penetration test, a legal entity with contracts and insurance, a support agreement with named staff, a vulnerability disclosure process,
and a source escrow or continuity plan. A solo founder cannot provide 24×7 support, so partners or hires are needed.

## 10. Known limitations / open questions

- Sizes, RPO and RTO are goals, not measurements.
- Hosted service is postponed because of the operational and legal load.
