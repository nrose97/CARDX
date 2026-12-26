# Security baseline

- No default shared password; require a unique administrator credential during setup.
- Hash passwords using a modern password-hashing scheme.
- Use secure sessions, CSRF protection for state-changing browser actions, login rate limiting, and secure cookie settings when HTTPS is used.
- Keep the dashboard on the trusted LAN by default; remote access requires an explicitly configured secure method.
- Never expose NAS credentials, session secrets, or tokens in API responses or logs.
- Keep the API unprivileged. Use a small, constrained device helper for mount operations.
- Restrict removable-device access to detected block devices and fixed mount roots.
- Validate all file paths and defend against traversal and symlink attacks.
- Use least-privilege SMB accounts and protect credentials at rest.
- Require explicit confirmation for every destructive operation. Record actor, target, time, and result in an audit log.
- Verify release artifacts and retain recoverable backups before updates.
- Do not use the prototype with the only copy of valuable data.
