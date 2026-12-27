"""Start a download and follow its progress."""
import asyncio
import json
from typing import Literal

from fastapi import APIRouter, Cookie, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, HttpUrl

from ..services import jobs
from .auth import credentials_for

router = APIRouter(prefix="/download", tags=["download"])


class DownloadRequest(BaseModel):
    url: HttpUrl
    target: Literal["local", "drive"] = "local"
    kind: Literal["video", "audio"] = "video"
    folder: str = Field(default="", max_length=100)


@router.post("", status_code=202)
def start(req: DownloadRequest, zedd_session: str | None = Cookie(default=None)):
    credentials = None
    if req.target == "drive":
        credentials = credentials_for(zedd_session)
        if credentials is None:
            raise HTTPException(401, "Sign in with Google first.")
    job = jobs.start(str(req.url), kind=req.kind, credentials=credentials, folder=req.folder.strip())
    return {"job_id": job.id}


@router.get("/status/{job_id}")
async def status(job_id: str):
    job = jobs.get(job_id)
    if job is None:
        raise HTTPException(404, "Unknown job.")

    async def events():
        last = None
        while True:
            data = job.as_dict()
            if data != last:
                yield f"data: {json.dumps(data)}\n\n"
                last = data
            if data["status"] in ("done", "error"):
                return
            await asyncio.sleep(0.3)

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})
