"""Google Drive: profile, folder and upload."""
from pathlib import Path
from typing import Callable

DEFAULT_FOLDER = "ZEDD_DOWNLOADS"
FOLDER_TYPE = "application/vnd.google-apps.folder"
CHUNK = 8 * 1024 * 1024


def _service(credentials):
    from googleapiclient.discovery import build

    return build("drive", "v3", credentials=credentials, cache_discovery=False)


def get_profile(credentials) -> dict:
    user = _service(credentials).about().get(fields="user(displayName,photoLink)").execute()["user"]
    return {"name": user.get("displayName", ""), "avatar": user.get("photoLink", "")}


def find_or_create_folder(service, name: str) -> str:
    safe = name.replace("\\", "\\\\").replace("'", "\\'")
    query = f"name = '{safe}' and mimeType = '{FOLDER_TYPE}' and trashed = false"
    found = service.files().list(q=query, fields="files(id)", pageSize=1).execute().get("files", [])
    if found:
        return found[0]["id"]
    return service.files().create(body={"name": name, "mimeType": FOLDER_TYPE}, fields="id").execute()["id"]


def upload(path: Path, credentials, folder: str, on_progress: Callable[[float], None]) -> str:
    """Upload a file and return its Drive link."""
    from googleapiclient.http import MediaFileUpload

    service = _service(credentials)
    parent = find_or_create_folder(service, folder or DEFAULT_FOLDER)
    media = MediaFileUpload(str(path), chunksize=CHUNK, resumable=True)
    try:
        request = service.files().create(
            body={"name": path.name, "parents": [parent]}, media_body=media, fields="webViewLink"
        )
        response = None
        while response is None:
            progress, response = request.next_chunk(num_retries=3)
            if progress:
                on_progress(progress.progress() * 100)
        return response["webViewLink"]
    finally:
        # Windows cannot delete the temporary file while it is still open.
        media.stream().close()
