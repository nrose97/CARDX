# CARDX development status

## Milestone 1 — initial scaffold and API/dashboard preview

Repository now contains:
- Product requirements, architecture and security baseline.
- FastAPI backend with health endpoint.
- SQLite-backed import job metadata.
- Development-only device report endpoint.
- Explicit import approval and single-active-import guard.
- Initial responsive Industrial Tech dashboard preview.
- Backend unit tests and a GitHub Actions test workflow.

## Not implemented yet

- Real removable-media detection and safe mounting.
- Actual SD-to-SSD file copy.
- SHA-256 source/destination verification.
- Crash-safe/resumable import engine.
- SMB NAS credentials/configuration and transfer queue.
- Authentication and hardened device-helper boundary.
- Installer and update/rollback mechanism.

This is a development preview, not a release. Do not use it as the only copy of important media or expose the development API to an untrusted network.
