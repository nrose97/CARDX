from pathlib import Path
import pytest
from app.models import DetectedCard, ImportState
from app.service import ImportConflict, ImportService
from app.store import JobStore


def make_service(tmp_path: Path):
    return ImportService(JobStore(str(tmp_path / "cardx-test.db")))


def test_card_must_be_detected_before_approval(tmp_path):
    service = make_service(tmp_path)
    with pytest.raises(KeyError):
        service.approve("usb-test")


def test_approval_creates_waiting_job(tmp_path):
    service = make_service(tmp_path)
    service.detect(DetectedCard(device_id="usb-test", label="CAMERA", capacity_bytes=64000000))
    job = service.approve("usb-test")
    assert job.state == ImportState.AWAITING_APPROVAL
    assert "engine implementation" in job.message


def test_second_active_import_is_rejected(tmp_path):
    service = make_service(tmp_path)
    service.detect(DetectedCard(device_id="card-a", label="A", capacity_bytes=1000))
    service.approve("card-a")
    service.detect(DetectedCard(device_id="card-b", label="B", capacity_bytes=1000))
    with pytest.raises(ImportConflict):
        service.approve("card-b")
