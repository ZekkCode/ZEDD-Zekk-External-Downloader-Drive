"""Start ZEDD and open it in the browser: python run.py"""
import os
import threading
import webbrowser

import uvicorn

from app.core.config import DOWNLOAD_DIR, DRIVE_ENABLED, PORT

if __name__ == "__main__":
    url = f"http://localhost:{PORT}"
    print(f"\n  ZEDD is running at {url}  (Ctrl+C to stop)")
    print(f"  Google Drive: {'ready' if DRIVE_ENABLED else 'off'}   Local folder: {DOWNLOAD_DIR}\n")
    if not os.getenv("ZEDD_NO_BROWSER"):
        threading.Timer(1.5, webbrowser.open, args=[url]).start()
    # 127.0.0.1: only this computer can reach the server.
    uvicorn.run("app.main:app", host="127.0.0.1", port=PORT, log_level="warning")
