# CARDX installation (Raspberry Pi OS Lite 64-bit)

This installer is an early hardware integration, not yet validated on every Pi 5 / card-reader / filesystem combination. Test with disposable media first.

1. Install Raspberry Pi OS Lite 64-bit and connect the Pi to your LAN.
2. Clone this repository to the Pi.
3. Attach and format a dedicated USB SSD. Mount it at `/srv/cardx-storage` and ensure it is writable by the `cardx` service user (the installer creates the directory, but does not partition or format disks).
4. Run `sudo bash installer/install.sh`.
5. Edit `/etc/cardx/cardx.env`; set the NAS UNC share, username and password. Protect this file; it contains credentials.
6. Restart: `sudo systemctl restart cardx-api`.
7. Check `curl http://127.0.0.1:8081/api/health`.

The udev helper mounts supported partition filesystems (FAT, exFAT, NTFS/NTFS3) read-only below `/mnt/cardx-media/<UUID>`. The helper requires util-linux tools (`lsblk`, `mount`, `umount`, `findmnt`). For initial safety, unsupported filesystems are ignored. It does not erase or format cards.

Serve the frontend separately during development. Production LAN access is intentionally not enabled: authentication/reverse-proxy hardening still needs to be completed. NAS sync is non-destructive: it never deletes remote/local files or overwrites conflicting remote files. Local verified files remain in place.
