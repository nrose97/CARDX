from datetime import datetime, timezone
from enum import StrEnum
from pydantic import BaseModel, Field

def utc_now(): return datetime.now(timezone.utc)

class ImportState(StrEnum):
    DETECTED="detected"
    AWAITING_APPROVAL="awaiting_approval"
    COPYING="copying"
    VERIFYING="verifying"
    LOCAL_COMPLETE="local_complete"
    QUEUED_FOR_NAS="queued_for_nas"
    SYNCING="syncing"
    SYNCED="synced"
    FAILED="failed"

class DetectedCard(BaseModel):
    device_id:str=Field(min_length=1,max_length=128)
    label:str=Field(min_length=1,max_length=128)
    capacity_bytes:int=Field(ge=0)
    detected_at:datetime=Field(default_factory=utc_now)

class ImportJob(BaseModel):
    job_id:str
    device_id:str
    card_label:str
    state:ImportState
    created_at:datetime=Field(default_factory=utc_now)
    updated_at:datetime=Field(default_factory=utc_now)
    message:str="Waiting for approval"
    destination:str|None=None
    file_count:int=0
    total_bytes:int=0
    manifest:list[dict]=Field(default_factory=list)
