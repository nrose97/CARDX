import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import DetectedCard, ImportJob
from .service import ImportConflict, ImportService
from .store import JobStore

app = FastAPI(title="CARDX API", version="0.1.0", description="CARDX media import and storage system — early development API.")
allowed_origins = os.getenv("CARDX_CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])
store = JobStore()
imports = ImportService(store)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "cardx-api", "version": app.version}


@app.get("/api/cards")
def list_cards():
    """List cards reported by the device-monitor service. No hardware scan is performed yet."""
    return imports.detected_cards()


@app.post("/api/devices/report", response_model=DetectedCard, status_code=201)
def report_detected_card(card: DetectedCard):
    """Development integration endpoint; authentication is required before network exposure."""
    return imports.detect(card)


@app.post("/api/imports/approve/{device_id}", response_model=ImportJob, status_code=202)
def approve_import(device_id: str):
    try:
        return imports.approve(device_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ImportConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/imports", response_model=list[ImportJob])
def list_imports():
    return imports.jobs()


@app.get("/api/imports/{job_id}", response_model=ImportJob)
def get_import(job_id: str):
    job = imports.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Import job not found")
    return job
