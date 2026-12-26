# CARDX

**Your media. Your storage. Your control.**

CARDX is a self-hosted media import and storage system planned for Raspberry Pi 5. It is designed to copy photos and videos from SD cards to a local USB SSD, verify the copies with SHA-256, and synchronize verified files to an SMB NAS in the background.

> **Status: early development scaffold.** This repository is not a production-ready importer. Hardware integration, removable-media handling, NAS transfers, and security controls still require implementation and testing. Do not rely on this prototype as the only copy of important data.

## Confirmed product principles

- One central import workflow; one SD-card import at a time.
- Detect inserted cards automatically; require explicit user approval to import.
- Copy to local USB SSD first and verify copied files using SHA-256.
- Keep local copies indefinitely unless the user explicitly confirms deletion.
- Never automatically delete, overwrite, or replace files, including duplicates.
- Queue NAS transfers when the NAS is unavailable and retry later.
- Manual update installation only, with backup and rollback safeguards.
- Operate through a responsive web dashboard; no display, keyboard, or mouse required on the Pi.

## Planned technology

- Raspberry Pi 5, Raspberry Pi OS Lite 64-bit
- Python / FastAPI backend
- Responsive web frontend
- SQLite state database
- USB SSD local storage
- SMB NAS integration first

## Repository layout

- `backend/` — API and application services
- `frontend/` — CARDX dashboard
- `services/` — device and system service integration
- `installer/` — Raspberry Pi installation
- `config/` — example configuration only
- `docs/` — product, architecture, and security documentation
- `tests/` — automated tests

## Security

Never commit passwords, tokens, private keys, NAS credentials, personal media, or real device configuration. No shared default administrator password will be shipped. The web application must not run as root; privileged removable-media operations will be isolated in a constrained helper.

## License

No license has been selected yet. A public GitHub repository is not automatically open source; reuse and redistribution rights remain reserved until a license is added.
