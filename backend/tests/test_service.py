from pathlib import Path
from app.models import ImportState
from app.service import ImportService
from app.store import JobStore
from app.import_engine import ImportEngine

def test_local_copy_and_hash_manifest(tmp_path):
    media=tmp_path/"media"; card=media/"card-a"; card.mkdir(parents=True)
    (card/"photo.txt").write_text("test data",encoding="utf-8")
    service=ImportService(JobStore(str(tmp_path/"db.sqlite")),ImportEngine(str(media),str(tmp_path/"ssd")))
    service.scan(); job=service.approve("card-a")
    assert job.state==ImportState.LOCAL_COMPLETE
    assert job.file_count==1 and job.manifest[0]["sha256"]
    assert (Path(job.destination)/"photo.txt").read_text()=="test data"

def test_unknown_card_cannot_be_approved(tmp_path):
    service=ImportService(JobStore(str(tmp_path/"db.sqlite")),ImportEngine(str(tmp_path/"media"),str(tmp_path/"ssd")))
    try: service.approve("unknown"); assert False
    except KeyError: pass

def test_empty_card_fails_without_fake_success(tmp_path):
    media=tmp_path/"media"; (media/"empty").mkdir(parents=True)
    service=ImportService(JobStore(str(tmp_path/"db.sqlite")),ImportEngine(str(media),str(tmp_path/"ssd")))
    service.scan(); job=service.approve("empty")
    assert job.state==ImportState.FAILED
