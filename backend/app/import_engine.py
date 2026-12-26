import hashlib, os, shutil
from pathlib import Path
from threading import Lock
from datetime import datetime, timezone

CHUNK=4*1024*1024

class ImportEngineError(RuntimeError): pass

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        while chunk:=f.read(CHUNK): h.update(chunk)
    return h.hexdigest()

class ImportEngine:
    """Copies only from already-mounted child folders; never mounts or deletes media."""
    def __init__(self, media_root, storage_root):
        self.media_root=Path(media_root)
        self.storage_root=Path(storage_root)
        self.lock=Lock()

    def scan(self):
        if not self.media_root.is_dir(): return []
        rows=[]
        for p in sorted(self.media_root.iterdir()):
            if p.is_dir() and not p.is_symlink():
                try: rows.append({"device_id":p.name,"label":p.name,"capacity_bytes":shutil.disk_usage(p).total})
                except OSError: pass
        return rows

    def import_card(self, device_id):
        if not self.lock.acquire(False): raise ImportEngineError("An import is already running")
        try:
            if not self.media_root.is_dir(): raise ImportEngineError("Media root unavailable")
            if not self.storage_root.is_absolute(): raise ImportEngineError("Storage root must be absolute")
            if not device_id or device_id in {".",".."} or "/" in device_id or "\\" in device_id:
                raise ImportEngineError("Invalid device identifier")
            root=self.media_root.resolve(strict=True)
            source=(root/device_id).resolve(strict=True)
            if source.parent!=root or not source.is_dir(): raise ImportEngineError("Card is not a direct mounted folder")
            self.storage_root.mkdir(parents=True,exist_ok=True)
            stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            label="".join(c if c.isalnum() or c in "-_" else "_" for c in device_id)[:64] or "CARD"
            target=self.storage_root/(stamp+"_"+label)
            target.mkdir(mode=0o750)
            manifest=[]; total=0
            for base,dirs,names in os.walk(source,followlinks=False):
                bp=Path(base)
                dirs[:]=[d for d in dirs if not (bp/d).is_symlink()]
                for name in names:
                    src=bp/name
                    if src.is_symlink(): raise ImportEngineError("Symbolic links are not imported")
                    if not src.is_file(): continue
                    rel=src.relative_to(source); dst=target/rel
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    if dst.exists(): raise ImportEngineError("Destination collision: "+str(rel))
                    shutil.copyfile(src,dst); shutil.copystat(src,dst,follow_symlinks=False)
                    a=digest(src); b=digest(dst)
                    if a!=b: raise ImportEngineError("SHA-256 verification failed: "+str(rel))
                    size=dst.stat().st_size; total+=size
                    manifest.append({"path":rel.as_posix(),"size_bytes":size,"sha256":b})
            if not manifest: raise ImportEngineError("Card contains no regular files")
            return {"destination":str(target),"file_count":len(manifest),"total_bytes":total,"manifest":manifest}
        finally: self.lock.release()
