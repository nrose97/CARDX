# CARDX product specification

## Purpose
CARDX provides a controlled workflow for importing photo and video files from SD cards to local storage and then synchronizing them to a NAS.

## Confirmed requirements

1. Target platform: Raspberry Pi 5.
2. Headless operation through a responsive web UI from phone, tablet, or computer.
3. Detect insertion of removable SD media and show the detected card in the dashboard.
4. A user must explicitly approve an import. Only one import may run at a time.
5. Copy card contents to a local USB SSD before NAS synchronization.
6. Verify copied files using SHA-256 before marking the local import complete.
7. NAS synchronization runs separately in the background. If the NAS is unavailable, retain files in a retryable queue.
8. Keep local SSD copies indefinitely by default.
9. Never automatically delete or overwrite files, including duplicates. Require explicit user confirmation before every deletion or overwrite.
10. Detect potential duplicates and warn the user; do not take destructive action automatically.
11. Support SMB as the first NAS protocol. Keep the design extensible.
12. Updates are checked automatically but installed manually. Back up configuration and state before updates; do not update during an active import.
13. Support LAN/Wi-Fi and setup access-point mode without silently changing existing network configuration.
14. Do not ship with a shared default administrator password.

## MVP acceptance criteria

- A card can be detected and displayed without starting an import.
- Explicit approval starts one import; a second import cannot start concurrently.
- Copies are verified against SHA-256 digests.
- Interrupted imports can be safely recovered without silently overwriting files.
- NAS disconnection does not invalidate the verified local copy.
- Pending transfers remain visible and retryable.
- All destructive actions require explicit confirmation and are logged.
- Credentials and secrets are never written to logs or committed.
