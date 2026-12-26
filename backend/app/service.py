from threading import Lock
from uuid import uuid4
from .models import DetectedCard, ImportJob, ImportState
from .store import JobStore


class ImportConflict(Exception):
    pass


class ImportService:
    """Approval and job-state service. It deliberately does not mount or copy devices yet."""

    ACTIVE_STATES = {ImportState.AWAITING_APPROVAL, ImportState.COPYING, ImportState.VERIFYING}

    def __init__(self, store: JobStore):
        self.store = store
        self._lock = Lock()
        self._detected: dict[str, DetectedCard] = {}

    def detect(self, card: DetectedCard) -> DetectedCard:
        self._detected[card.device_id] = card
        return card

    def detected_cards(self) -> list[DetectedCard]:
        return list(self._detected.values())

    def approve(self, device_id: str) -> ImportJob:
        with self._lock:
            card = self._detected.get(device_id)
            if card is None:
                raise KeyError("No currently detected card with this device_id")
            for job in self.store.list():
                if job.state in self.ACTIVE_STATES:
                    raise ImportConflict("Another SD-card import is already active")
            job = ImportJob(job_id=str(uuid4()), device_id=card.device_id, card_label=card.label, state=ImportState.AWAITING_APPROVAL, message="Approved by user; waiting for import engine implementation")
            self.store.save(job)
            return job

    def get_job(self, job_id: str) -> ImportJob | None:
        return self.store.get(job_id)

    def jobs(self) -> list[ImportJob]:
        return self.store.list()
