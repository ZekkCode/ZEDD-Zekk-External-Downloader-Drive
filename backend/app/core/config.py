"""Settings, read once from backend/.env and the environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BACKEND_DIR.parent / "frontend"

load_dotenv(BACKEND_DIR / ".env")

PORT = int(os.getenv("PORT") or 8000)

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
REDIRECT_URI = os.getenv("REDIRECT_URI") or f"http://localhost:{PORT}/auth/callback"

LOCAL_MODE = os.getenv("LOCAL_MODE", "false").strip().lower() == "true"
# Drive is offered only when it can work.
DRIVE_ENABLED = bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET) and not LOCAL_MODE

DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR") or Path.home() / "Downloads" / "ZEDD").expanduser()
TEMP_DIR = BACKEND_DIR / "tmp"

# start.bat puts a private copy of FFmpeg here.
BIN_DIR = BACKEND_DIR / "bin"
if BIN_DIR.exists():
    os.environ["PATH"] = str(BIN_DIR) + os.pathsep + os.environ.get("PATH", "")
