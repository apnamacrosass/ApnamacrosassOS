# 12 — Testing Strategy

Status: design draft v0.1. The prototype has unit and browser tests; everything else here is planned.

## 1. Honesty rules

- A result is reported only with its command, commit, environment and output.
- "Not run" and "skipped" are reported as such, never as passed.
- Status cannot rise above *Prototype* without automated tests in CI.

## 2. Levels

| Level | Tools | When |
|---|---|---|
| Unit | cargo test, Pytest, Qt Test, Vitest, flutter test | Every push |
| Property / fuzz | proptest, cargo-fuzz, Hypothesis | Parsers and protocols; nightly |
| Contract | OpenAPI and D-Bus schema checks | Every push |
| Integration | Containers with real PostgreSQL, OpenSearch, Keycloak | Every pull request |
| UI end-to-end | Playwright (web), Appium or Qt accessibility tests (desktop) | Pull request / nightly |
| OS | openQA or QEMU scripts: boot, install, update, rollback | Nightly and release |
| Hardware | Manual checklist on real laptops | Release |
| Performance | Boot time, idle memory, API latency, AI tokens/s | Weekly, trend stored |
| Accessibility | axe, contrast script, keyboard and Orca checklist | Pull request / release |

Coverage goal: 80% of lines overall and 95% of branches for policy, crypto and authorisation code. Coverage alone does not make a test good.

## 3. Security checks

| Check | Tool | Blocks merge |
|---|---|---|
| Secrets | gitleaks | Yes |
| Static analysis | Semgrep, clippy, CodeQL | High severity |
| Dependencies | cargo-deny, pip-audit, pnpm audit, OSV-Scanner | High, if a fix exists |
| Containers | Trivy | Critical |
| Licences | cargo-deny, REUSE lint | Yes |
| Web app | ZAP baseline on test instance | Nightly |
| SBOM | Syft | Release |

## 4. Must-have test cases

| ID | Test |
|---|---|
| TC-01 | Encrypted install in a UEFI Secure Boot VM reaches the login screen |
| TC-02 | A deliberately broken update can be rolled back from the boot menu |
| TC-03 | A package signed with a wrong key is refused |
| TC-04 | In *Local only* mode, a packet capture shows no traffic from `apna-ai` |
| TC-05 | A client cannot approve its own cloud request |
| TC-06 | A planted API key in a document is blocked from cloud sending |
| TC-07 | Injection text in a document does not cause a tool call |
| TC-08 | Calling a privileged D-Bus method without authorisation fails |
| TC-09 | Link Inspector refuses `127.0.0.1`, `169.254.169.254` and a public name that resolves or redirects to them |
| TC-10 | A redirect hit stores no IP address, user agent or location |
| TC-11 | Tenant A gets no data from tenant B on any endpoint |
| TC-12 | A finding without a source cannot be marked as confirmed evidence |
| TC-13 | Pairing fails when the codes differ |
| TC-14 | A backup restores to a clean machine with matching hashes |

## 5. Release gate

All blocking checks pass · no open critical or high security bug · TC list passed on the release build · upgrade tested from the previous version ·
known issues published · founder signs.

## 6. Known limitations / open questions

- The cloud development container can run unit and integration tests, but it has not been checked for nested virtualisation, which ISO tests need for reasonable speed.
- Real hardware testing (Wi-Fi, GPU, suspend) needs physical devices.
