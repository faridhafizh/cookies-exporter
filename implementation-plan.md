# Cookie Exporter - Implementation Plan

## Project Overview

**Cookie Exporter** is an interactive desktop application designed to extract and export all browser cookies from multiple browsers (Chrome, Firefox, Edge, Brave, Opera, etc.) in a user-friendly manner. The app will allow users to select specific browsers, filter cookies by domain or name, and export the data in common formats (JSON, CSV, Netscape cookie file) for backup, migration, or development purposes.

This document outlines the technical implementation plan, including architecture decisions, development phases, and considerations for cross-platform compatibility.

## Goals

- Provide a simple, interactive interface (CLI or GUI) to export cookies.
- Support major browsers: Chrome, Firefox, Edge, Brave, Opera, and Safari (macOS).
- Handle encrypted cookie stores (e.g., Chromium's encrypted values, Firefox's key4.db).
- Allow filtering by domain, cookie name, or expiration status.
- Export to multiple formats: JSON, CSV, and Netscape cookie format (for tools like `curl`/`wget`).
- Maintain user privacy by processing data locally without network transmission.

## Non-Goals (for initial version)

- Real-time cookie monitoring or modification.
- Remote browser debugging (e.g., exporting cookies from mobile browsers).
- Automatic sync to cloud services.

## Technical Challenges

1. **Accessing Browser Cookie Databases**  
   Each browser stores cookies in a different location and format:
   - **Chromium-based browsers**: SQLite database (`Cookies` file) with encrypted `encrypted_value` column (AES-256-GCM or DPAPI).
   - **Firefox**: SQLite database (`cookies.sqlite`) with optional encryption (key stored in `key4.db`).
   - **Safari**: Binary plist files (`Cookies.binarycookies`) accessible via macOS APIs.

2. **Decrypting Encrypted Cookies**  
   Chromium browsers encrypt cookie values using OS-specific mechanisms:
   - **Windows**: DPAPI (Data Protection API) – requires user context.
   - **macOS**: Keychain – requires keychain access permission.
   - **Linux**: GNOME Keyring or KWallet (varies by distribution).

3. **Cross-Platform File Paths**  
   Browser profile paths differ across operating systems. The app must detect default profile locations or allow manual selection.

4. **Concurrent Access Issues**  
   If a browser is running, the cookie database may be locked or have uncommitted writes. The app should either prompt the user to close the browser or use a safe copy mechanism.

5. **User Interaction Design**  
   The app must be intuitive for non-technical users while providing power-user options (e.g., custom export paths, filtering).

## Proposed Architecture

We will build two variants of the app, sharing a common core library:

- **CLI Tool** (Python): For quick exports and scripting.
- **GUI Application** (Electron + React): For a more polished, interactive experience.

The **core logic** will be a Python module (`cookie_extractor`) that handles browser detection, decryption, and data parsing. This module can be used by both the CLI and a Node.js backend via subprocess or Python bridge (e.g., `python-shell`).

### Technology Stack

| Component            | Technology Choice                | Rationale                                                                 |
|----------------------|----------------------------------|----------------------------------------------------------------------------|
| Core Extraction      | Python 3.9+                      | Rich ecosystem of libraries (`browser-cookie3`, `pycryptodome`, `keyring`).|
| CLI Interface        | Python `click` or `rich`         | Clean, interactive command-line experience.                                |
| GUI Framework        | Electron + React + TypeScript    | Cross-platform desktop app with modern UI components.                      |
| Python-Node Bridge   | `python-shell` or REST API (local) | Simple communication between Electron frontend and Python backend.         |
| Packaging/Distribution | `PyInstaller` (CLI), `electron-builder` (GUI) | Create standalone executables for Windows, macOS, Linux.                   |

### Data Flow (GUI Version)

```
User selects browsers/filters → Electron Frontend (React)
    ↓ (IPC)
Electron Main Process
    ↓ (spawn Python process)
Python Cookie Extractor Module
    ↓ (read/decrypt DB files)
Parsed Cookies (JSON)
    ↓ (IPC back)
Frontend displays preview → User chooses export format → Save to disk
```

## Implementation Phases

### Phase 1: Core Python Library (2 weeks)

- **Browser Detection**  
  Implement functions to locate cookie storage paths for each supported browser on Windows, macOS, and Linux.

- **Chromium Decryption Module**  
  - Use `browser_cookie3` library as inspiration; rewrite necessary parts for better control.  
  - Implement DPAPI decryption on Windows (`win32crypt`).  
  - Implement Keychain decryption on macOS (`keyring` or direct `security` CLI calls).  
  - Handle Linux keyring fallback (plaintext if no keyring).  

- **Firefox Decryption Module**  
  - Parse `cookies.sqlite` and decrypt using `key4.db` (triple DES or newer scheme).  
  - Handle both pre‑Quantum and modern Firefox versions.

- **Safari Module (macOS only)**  
  - Use `plistlib` and `biplist` to parse `Cookies.binarycookies`.

- **Unified API**  
  ```python
  def get_cookies(browser: str, domain: Optional[str] = None, profile_path: Optional[str] = None) -> List[Cookie]:
      # returns list of namedtuple/dataclass objects
  ```

### Phase 2: CLI Tool (1 week)

- Build interactive CLI using `rich` or `questionary` for:
  - Browser selection (multi-select).
  - Domain filtering input.
  - Export format choice.
- Provide non-interactive flags for scripting (`--browser chrome --output cookies.json`).
- Package as a single executable with `PyInstaller`.

### Phase 3: Electron GUI Application (3 weeks)

- **Project Setup**  
  - Initialize Electron Forge/Builder with React + TypeScript template.  
  - Set up IPC channels between renderer and main process.

- **Backend Integration**  
  - Bundle the Python extractor as an executable or use an embedded Python runtime.  
  - Communicate via stdin/stdout JSON messages.

- **UI Features**  
  - Home screen with browser icons and checkboxes.  
  - Advanced filters panel (domain, name contains, secure only).  
  - Preview table of extracted cookies before export.  
  - Export wizard with format selection and destination picker.

- **Error Handling & UX**  
  - Display clear messages if a browser database is locked.  
  - Show progress indicators during extraction.  
  - Offer option to copy cookies to clipboard (JSON format).

### Phase 4: Testing & Refinement (1 week)

- Unit tests for core Python modules (mock decryption using test databases).  
- Integration tests for CLI and Electron app on all three OS platforms.  
- User acceptance testing with sample cookie files from real browsers.  
- Security audit: ensure no sensitive data is logged.

### Phase 5: Packaging & Distribution (1 week)

- **CLI**: Upload to PyPI (`pip install cookie-exporter`) and provide standalone executables via GitHub Releases.  
- **GUI**: Build installers for Windows (NSIS), macOS (DMG), and Linux (AppImage/DEB).  
- Code signing for macOS and Windows to avoid security warnings.

## Tools and Libraries

### Python
- `browser-cookie3` – reference implementation (may be forked/adapted).  
- `pycryptodome` – AES-GCM decryption for Chromium cookies.  
- `pywin32` – Windows DPAPI access.  
- `keyring` – cross-platform keyring access (for Linux).  
- `rich` / `questionary` – interactive CLI components.  
- `pytest` – testing framework.

### Node.js / Electron
- `electron` – desktop shell.  
- `react` + `tailwindcss` – UI styling.  
- `zustand` – state management.  
- `react-query` – data fetching (for IPC calls).  
- `electron-store` – persistent user preferences.  
- `node-python-shell` – Python bridge.

## Security Considerations

- **No Telemetry** – The app will not send any cookie data over the network.  
- **Local Decryption** – All decryption happens on the user's machine.  
- **Permission Prompts** – On macOS, the app will request Keychain access; on Windows, it will use the current user's DPAPI context.  
- **Secure File Handling** – Exported files are written with restrictive permissions (e.g., `0o600` on Unix).  
- **Sandbox Compliance** – For distribution via Mac App Store (future), the app must use entitlements correctly.

## Testing Plan

| Test Type           | Scope                                                                 |
|---------------------|-----------------------------------------------------------------------|
| Unit Tests          | Individual decryption functions, path detection logic.                 |
| Integration Tests   | End-to-end extraction from sample browser profile directories (in CI). |
| Manual Testing      | Cross-browser verification on clean OS installations.                  |
| Performance Testing | Large cookie databases (10k+ cookies) to ensure responsiveness.        |

## Future Enhancements

- **Live Cookie Export via Browser Extensions** – Use a companion extension to export cookies without closing the browser.  
- **Cloud Backup** – Optional encrypted upload to user's own cloud storage.  
- **Cookie Editor** – Allow modification/deletion of cookies before export.  
- **Import Functionality** – Restore cookies from a backup file.  
- **Dark Mode** – Theme support for GUI.

## Contributing

This is an implementation plan document. Once development begins, contribution guidelines will be added to the repository.

## License

MIT (planned for the actual project)