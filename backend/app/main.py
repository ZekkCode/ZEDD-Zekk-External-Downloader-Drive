"""ZEDD: one local server for both the page and the API."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .core.config import DOWNLOAD_DIR, DRIVE_ENABLED, FRONTEND_DIR
from .routes import auth, download

app = FastAPI(title="ZEDD API", version="2.1.0")

# ZEDD runs on your own computer. Without CORS headers other websites cannot
# read it, and this check stops them from reaching it under another host name.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/config")
def config():
    """What the page needs to know to show the right options."""
    return {"drive_enabled": DRIVE_ENABLED, "download_dir": str(DOWNLOAD_DIR)}


app.include_router(auth.router)
app.include_router(download.router)
# Last, so that it does not hide the API routes.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
