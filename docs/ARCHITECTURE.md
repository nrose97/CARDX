# Architecture

## Proposed services

- FastAPI application: authenticated dashboard API and orchestration.
- Import engine: a single serialized job that stages and copies media.
- Device monitor: detects removable devices and reports metadata.
- Storage service: manages the configured local destination and free-space checks.
- Verification service: streams files through SHA-256 and compares source and destination digests.
- Transfer queue: schedules verified local files for NAS delivery and retries transient failures.
- NAS adapter: SMB implementation for the first release.
- SQLite: job state, device observations, transfer queue, audit events, and configuration metadata.
- Frontend: responsive dashboard for status, import approval, transfer progress, history, and settings.

## Safety boundaries

The web application must not run as root. Device mounting and unmounting should be handled by a narrowly privileged helper with strict allowlists. Do not expose arbitrary shell commands or arbitrary filesystem paths through the API. Mount removable media read-only where practical. Validate paths and prevent traversal and symlink escapes. Use least-privilege NAS credentials. Store secrets outside the repository and protect them at rest.

## Import state model

State progression: detected, awaiting approval, copying, verifying, local complete, queued for NAS, syncing, synced.

Failure states must preserve enough metadata for safe recovery. A NAS failure must not roll back a verified local copy. No transition may silently delete or overwrite user data.

## Concurrency

A global import lock enforces one active SD-card import. NAS synchronization is a separate queue and must not start another card-import path.

## Updates

Check for update metadata, but require user initiation for installation. Before applying an update: ensure no import is active, create a validated backup, install the signed/released version, run health checks, and retain a rollback path.
