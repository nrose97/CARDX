from threading import Lock
from uuid import uuid4
from datetime import datetime, timezone
from .models import DetectedCard, ImportJob, ImportState
from .store import JobStore
from .import_engine import ImportEngine, ImportEngineError

class ImportConflict(Exception): pass

class ImportService:
    ACTIVE_STATES={ImportState.AWAITING_APPROVAL,ImportState.COPYING,ImportState.VERIFYING}
    def __init__(self,store:JobStore,engine:ImportEngine|None=None,nas_configured=False):
        self.store=store; self.engine=engine; self.nas_configured=nas_configured; self._lock=Lock(); self._detected={}
    def detect(self,card):
        self._detected[card.device_id]=card
        return card
    def scan(self):
        if self.engine is None: return self.detected_cards()
        cards=[DetectedCard(**x) for x in self.engine.scan()]
        self._detected={x.device_id:x for x in cards}
        return cards
    def detected_cards(self): return list(self._detected.values())
    def approve(self,device_id):
        with self._lock:
            card=self._detected.get(device_id)
            if card is None: raise KeyError("No currently detected card with this device_id")
            if self.engine is None: raise ImportConflict("Set CARDX_MEDIA_ROOT and CARDX_STORAGE_ROOT to enable imports")
            if any(j.state in self.ACTIVE_STATES for j in self.store.list()):
                raise ImportConflict("Another SD-card import is already active")
            job=ImportJob(job_id=str(uuid4()),device_id=card.device_id,card_label=card.label,state=ImportState.COPYING,message="Copying and SHA-256 verification in progress")
            self.store.save(job)
        try:
            result=self.engine.import_card(device_id)
            job.state=ImportState.QUEUED_FOR_NAS if self.nas_configured else ImportState.LOCAL_COMPLETE
            job.message="Local copy SHA-256 verified; queued for NAS" if self.nas_configured else "Local copy completed and SHA-256 verified; NAS not configured"
            job.destination=result["destination"]; job.file_count=result["file_count"]
            job.total_bytes=result["total_bytes"]; job.manifest=result["manifest"]
        except (ImportEngineError,OSError) as exc:
            job.state=ImportState.FAILED; job.message=str(exc)
        job.updated_at=datetime.now(timezone.utc); self.store.save(job)
        return job
    def get_job(self,job_id): return self.store.get(job_id)
    def jobs(self): return self.store.list()
