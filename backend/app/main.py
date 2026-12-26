import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import DetectedCard, ImportJob
from .service import ImportConflict, ImportService
from .store import JobStore
from .import_engine import ImportEngine
from .nas_sync import NasSyncWorker

store=JobStore()
engine=ImportEngine(os.environ["CARDX_MEDIA_ROOT"],os.environ["CARDX_STORAGE_ROOT"]) if os.getenv("CARDX_MEDIA_ROOT") and os.getenv("CARDX_STORAGE_ROOT") else None
nas=NasSyncWorker(store)
imports=ImportService(store,engine,nas.configured)

@asynccontextmanager
async def lifespan(app):
    nas.start()
    yield
    nas.stop()

app=FastAPI(title="CARDX API",version="0.3.0",lifespan=lifespan)
origins=[x.strip() for x in os.getenv("CARDX_CORS_ORIGINS","http://localhost:5173").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["Content-Type"])

@app.get("/api/health")
def health():
    return {"status":"ok","service":"cardx-api","version":app.version,"import_engine":engine is not None,"nas_sync":nas.configured}
@app.get("/api/cards")
def list_cards(): return imports.scan()
@app.post("/api/cards/scan")
def scan_cards(): return imports.scan()
@app.post("/api/devices/report",response_model=DetectedCard,status_code=201)
def report_detected_card(card:DetectedCard): return imports.detect(card)
@app.post("/api/imports/approve/{device_id}",response_model=ImportJob,status_code=202)
def approve_import(device_id:str):
    try:
        job=imports.approve(device_id)
        if job.state.value=="failed": raise HTTPException(status_code=500,detail=job.message)
        return job
    except KeyError as exc: raise HTTPException(status_code=404,detail=str(exc)) from exc
    except ImportConflict as exc: raise HTTPException(status_code=409,detail=str(exc)) from exc
@app.get("/api/imports",response_model=list[ImportJob])
def list_imports(): return imports.jobs()
@app.get("/api/imports/{job_id}",response_model=ImportJob)
def get_import(job_id:str):
    job=imports.get_job(job_id)
    if job is None: raise HTTPException(status_code=404,detail="Import job not found")
    return job
