# 05 — Repository Architecture

Status: design draft v0.1

## 1. Layout

One monorepo. It lets a solo maintainer change an API and all its clients in one commit.

```
ApnaMacrosass/
  os/               ISO build, package lists, Calamares config, update and backup integration
  desktop/          Plasma global theme, Plymouth, GRUB, SDDM, QML ui-kit
  applications/     Linux Qt/QML apps: settings-hub, assistant, shield-ui, connect, welcome
  ai/               apna-ai service: router, backends, policy, rag, devtools
  cybersecurity/    agent (Rust), detection, intel, cases, link-inspector
  android/          Flutter Android app and shared Flutter packages
  windows/          Windows runner, installer, platform code
  macos/            macOS runner, signing, platform code
  web/              React dashboard and React ui package
  cloud/            API, sync, gateway and identity configuration
  enterprise/       SOC, fleet policy, intel sharing
  infrastructure/   Compose files, Helm charts, CI images, monitoring
  tests/            Cross-module integration, end-to-end and ISO tests
  documentation/    This blueprint, ADRs, user and admin guides
  branding/         Tokens, logo sources, wallpapers, licences of assets
  scripts/          Developer helper scripts
```

Planned additions when first needed: `contracts/` (OpenAPI, D-Bus XML, protocol schemas) and `core/` (shared Rust crates).

## 2. Dependency rules

| Module | May depend on | Must not depend on |
|---|---|---|
| `branding` | nothing | everything else |
| `contracts` | nothing | any implementation |
| `core` | `contracts` | UI, cloud |
| `ai`, `cybersecurity` | `contracts`, `core` | `applications`, `cloud`, each other's internals |
| `applications`, `web`, `android`, `windows`, `macos` | `contracts`, `branding`, client libraries | service internals |
| `cloud` | `contracts`, `core` | `enterprise` |
| `enterprise` | `cloud` public APIs, `contracts` | `cloud` internals |
| `os` | built packages only | source of other modules |

CI enforces these rules with an import and path check.

## 3. Standard module contents

`README.md` (scope, status, limitations), `SPEC.md` (requirements and acceptance), source, `tests/`, and a licence header in each file.
The status field has only these values: **Design only, Prototype, Alpha, Beta, Stable**.

## 4. Build tools

| Language | Build | Lint/format | Lock file |
|---|---|---|---|
| Rust | Cargo workspace | clippy, rustfmt | `Cargo.lock` |
| Python | uv, `pyproject.toml` | ruff, mypy | `uv.lock` |
| C++/QML | CMake, ECM | clang-format, clang-tidy, qmllint | distro packages |
| TypeScript | pnpm | eslint, prettier | `pnpm-lock.yaml` |
| Dart | Flutter | dart analyze | `pubspec.lock` |

A `justfile` gives one entry point: `just check`, `just test ai`, `just build iso`.

## 5. Branches, versions, releases

- Trunk-based: short branches, pull request, required checks, squash merge. `main` is always releasable.
- Conventional Commits. Semantic versions per module; the OS uses year.month (for example `27.04`).
- Channels: `nightly` → `beta` → `stable`. Promotion re-signs the same artifacts; it does not rebuild them.

## 6. CI pipeline

1. Secret scan, licence-header check, dependency-rule check
2. Lint and unit tests for changed modules
3. Integration tests
4. Dependency and container scans, SBOM
5. Package build
6. Nightly only: ISO build and VM install test
7. Release only: signing, with manual founder approval

## 7. Known limitations / open questions

- ISO builds need privileged containers and a lot of disk, so hosted CI runners may not be enough.
- The code now has its own repository, separate from HumindHub.
