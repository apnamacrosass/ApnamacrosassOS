# 09 — Cross-Platform Strategy

Status: design draft v0.1

## 1. Position

The full desktop experience exists **only on APNAMACROSASS OS**. Other platforms get native companion apps. Linux desktop apps do not
run automatically on Windows, macOS or Android, and we will not say they do.

## 2. Technology per platform

| Platform | Technology | Why |
|---|---|---|
| Linux OS | Qt 6 / QML, Rust services | Native to Plasma |
| Android | Flutter + Kotlin platform code | One UI code base with desktop companions |
| Windows | Flutter + C++/Win32 platform code | Shares UI and logic with Android |
| macOS | Flutter + Swift platform code | Same |
| Web | React + TypeScript | Best fit for dashboards and admin tables |

Shared logic (crypto, device protocol, sync, link checks) is a **Rust core** called through generated bindings, so security code is written and audited once.

## 3. Feature matrix (target, not current state)

| Feature | Linux OS | Windows | macOS | Android | Web |
|---|---|---|---|---|---|
| Works without account | Yes | Yes | Yes | Yes | No |
| Local AI | Yes | Yes, through Ollama | Yes, through Ollama | Uses paired desktop | No |
| Cloud AI with approval | Yes | Yes | Yes | Yes | Yes |
| Link Inspector | Yes | Yes | Yes | Yes | Yes |
| Security dashboard | Full | Status from OS security APIs | Status, limited by macOS | Phone checks + paired devices | Organisation view |
| Endpoint monitoring | Yes | Wazuh (enterprise) | Wazuh (enterprise) | No | No |
| Device pairing, file send | Yes | Yes | Yes | Yes | No |
| Encrypted sync | Yes | Yes | Yes | Yes | Limited |

## 4. Platform limits

- **Android:** background work, clipboard and notification access are restricted. Apps cannot inspect other apps' data. Play Store policy needs a declared reason for sensitive permissions.
- **Windows:** without a code-signing certificate, SmartScreen warns users. Kernel drivers are out of scope.
- **macOS:** needs a Mac to build, a paid Apple Developer account and notarisation. System monitoring needs Apple-granted entitlements, so it is excluded.
- **Web:** no access to local files or devices beyond what the user picks.
- **iOS:** not in the brief, not planned.

## 5. Distribution

| Platform | Channel | Signing |
|---|---|---|
| Linux OS | APT repository, Flatpak remote | GPG |
| Android | Play Store, signed APK; F-Droid if dependencies allow | App signing key |
| Windows | MSIX / installer, winget | Code-signing certificate |
| macOS | Notarised DMG | Developer ID |
| Web | Container image | Image signature |

## 6. Order of delivery

Linux → Web → Android → Windows → macOS. macOS is last because it has the highest fixed cost and the strictest limits.

## 7. Known limitations / open questions

- Three UI toolkits (QML, React, Flutter) is a heavy load for one person. **Alternative:** drop Flutter and use an installable web app for companions, at the cost of weaker device integration. Decide before Phase 6.
