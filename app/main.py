"""Horiznet prototype API.
"""

from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from .storage import default_store

APP_VERSION = "0.0.1"
PROTOCOL_VERSION = 1

app = FastAPI(title="Horiznet", version=APP_VERSION)
store = default_store()


@app.get("/")
def root():
    return {
        "name": "Horiznet",
        "version": APP_VERSION,
        "hint": "See /.well-known/horiznet",
    }


@app.get("/.well-known/horiznet")
def well_known():
    """Capability document so Horizon clients can discover a Horiznet instance"""

    # This is all made up but, things we could read from horizon to show function
    return {
        "horiznet": PROTOCOL_VERSION,
        "name": "Horiznet",
        "version": APP_VERSION,
        "api": {
            "logs": "/v1/logs",
            "health": "/health",
        },
        "encryption": "client-side",
        "features": ["encrypted-log-store"],
    }


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/v1/logs")
def list_logs():
    return {"logs": [m.__dict__ for m in store.list_all()]}


@app.get("/v1/logs/{log_id}")
def get_log(log_id: str):
    meta = store.get_meta(log_id)
    if meta is None:
        raise HTTPException(status_code=404, detail="log not found")
    blob = store.get(log_id)
    if blob is None:
        raise HTTPException(status_code=404, detail="log blob missing")
    return Response(
        content=blob,
        media_type="application/octet-stream",
        headers={
            "X-Horiznet-Log-Id": meta.id,
            "X-Horiznet-Updated-At": meta.updated_at,
            "X-Horiznet-Size": str(meta.size),
        },
    )


@app.get("/v1/logs/{log_id}/meta")
def get_log_meta(log_id: str):
    meta = store.get_meta(log_id)
    if meta is None:
        raise HTTPException(status_code=404, detail="log not found")
    return meta.__dict__


@app.put("/v1/logs/{log_id}")
async def put_log(
    log_id: str,
    file: UploadFile = File(...),
    label: str | None = Form(default=None),
):
    """Upload (or replace) an encrypted log blob. Body is opaque ciphertext."""
    try:
        ciphertext = await file.read()
        meta = store.put(log_id, ciphertext, label=label)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return meta.__dict__


@app.delete("/v1/logs/{log_id}")
def delete_log(log_id: str):
    if not store.delete(log_id):
        raise HTTPException(status_code=404, detail="log not found")
    return {"deleted": log_id}
