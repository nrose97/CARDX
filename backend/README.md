# CARDX local import MVP

Requires Python 3.11+, an already-mounted media root and a separate local SSD directory.

Run from backend:
    python3 -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    export CARDX_MEDIA_ROOT="$PWD/demo-media"
    export CARDX_STORAGE_ROOT="$PWD/demo-storage"
    mkdir -p "$CARDX_MEDIA_ROOT/CAMERA_CARD"
    echo "test" > "$CARDX_MEDIA_ROOT/CAMERA_CARD/sample.txt"
    uvicorn app.main:app --host 127.0.0.1 --port 8081

Serve frontend on port 5173 and open http://127.0.0.1:5173.

The API scans direct child directories under CARDX_MEDIA_ROOT. The dashboard lists them; import starts only after explicit approval. Files are copied to a new timestamped folder and SHA-256 verified. Existing files are not overwritten. The importer does not mount/unmount media, delete source files, or delete local files.

This is a local development MVP. Authentication, real SD hotplug integration, SMB/NAS queue, installer, signed updates and hardware validation are not implemented. Keep the API bound to localhost. Do not rely on this as the only copy of irreplaceable data.
