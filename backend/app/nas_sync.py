"""Non-destructive SMB queue worker. Requires smbprotocol's smbclient API."""
import hashlib, os, shutil, time, threading
from pathlib import Path
from .models import ImportState
from .store import JobStore

class NasSyncWorker:
    def __init__(self, store: JobStore):
        self.store=store
        self.share=os.getenv("CARDX_NAS_SHARE","").rstrip("/")
        self.username=os.getenv("CARDX_NAS_USERNAME","")
        self.password=os.getenv("CARDX_NAS_PASSWORD","")
        self.domain=os.getenv("CARDX_NAS_DOMAIN","")
        self.subdir=os.getenv("CARDX_NAS_SUBDIR","CARDX").strip("/")
        self.interval=max(10,int(os.getenv("CARDX_NAS_RETRY_SECONDS","60")))
        self.stop_event=threading.Event()
        self.thread=None

    @property
    def configured(self):
        return bool(self.share and self.username and self.password)

    def start(self):
        if not self.configured: return
        self.thread=threading.Thread(target=self._run,name="cardx-nas-sync",daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread: self.thread.join(timeout=5)

    def _run(self):
        while not self.stop_event.is_set():
            for job in self.store.list():
                if self.stop_event.is_set(): break
                if job.state==ImportState.QUEUED_FOR_NAS or job.state==ImportState.SYNCING:
                    self._sync(job)
            self.stop_event.wait(self.interval)

    def _sync(self,job):
        import smbclient
        try:
            if not job.destination or not Path(job.destination).is_dir():
                raise RuntimeError("Local verified import directory is unavailable")
            smbclient.register_session(self.share.split("/")[2],username=self.username,password=self.password,domain=self.domain or None)
            job.state=ImportState.SYNCING; job.message="Synchronizing verified files to NAS"; self.store.save(job)
            base=self.share+"/"+self.subdir+"/"+Path(job.destination).name
            smbclient.makedirs(base,exist_ok=True)
            for entry in job.manifest:
                rel=Path(entry["path"])
                if rel.is_absolute() or ".." in rel.parts: raise RuntimeError("Unsafe path in import manifest")
                local=Path(job.destination).joinpath(*rel.parts)
                remote=base+"/"+"/".join(rel.parts)
                parent=remote.rsplit("/",1)[0]
                smbclient.makedirs(parent,exist_ok=True)
                if smbclient.path.exists(remote):
                    h=hashlib.sha256()
                    with smbclient.open_file(remote,"rb") as stream:
                        while chunk:=stream.read(4*1024*1024): h.update(chunk)
                    if h.hexdigest()!=entry["sha256"]:
                        raise RuntimeError("NAS destination already exists with different content: "+str(rel))
                    continue
                with local.open("rb") as src, smbclient.open_file(remote,"xb") as dst:
                    shutil.copyfileobj(src,dst,4*1024*1024)
                h=hashlib.sha256()
                with smbclient.open_file(remote,"rb") as stream:
                    while chunk:=stream.read(4*1024*1024): h.update(chunk)
                if h.hexdigest()!=entry["sha256"]:
                    raise RuntimeError("NAS SHA-256 verification failed: "+str(rel))
            job.state=ImportState.SYNCED; job.message="NAS transfer complete; local verified copy retained"
        except Exception as exc:
            job.state=ImportState.QUEUED_FOR_NAS
            job.message="NAS sync will retry: "+str(exc)[:400]
        from datetime import datetime,timezone
        job.updated_at=datetime.now(timezone.utc); self.store.save(job)
