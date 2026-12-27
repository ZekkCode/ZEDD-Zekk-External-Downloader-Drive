"""Run from the backend folder: python -m pytest"""
import http.server
import json
import threading
from functools import partial
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routes import auth
from app.services import downloader, drive, jobs


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(jobs, "DOWNLOAD_DIR", tmp_path / "out")
    monkeypatch.setattr(jobs, "TEMP_DIR", tmp_path / "tmp")
    auth._sessions.clear()
    auth._pending.clear()
    return TestClient(app)


def run_job(client, **body):
    response = client.post("/download", json={"url": "https://example.com/v", **body})
    assert response.status_code == 202
    stream = client.get(f"/download/status/{response.json()['job_id']}").text
    return json.loads(stream.strip().split("\n\n")[-1].removeprefix("data: "))


def fake_download(url, folder, kind, on_progress):
    on_progress(50)
    file = folder / "clip.mp4"
    file.write_bytes(b"video")
    return file


def test_page_and_config(client):
    assert "ZEDD" in client.get("/").text
    assert client.get("/script.js").status_code == 200
    assert set(client.get("/config").json()) == {"drive_enabled", "download_dir"}


def test_other_hosts_are_refused(client):
    assert client.get("/config", headers={"host": "evil.example"}).status_code == 400


def test_local_download_keeps_earlier_files(client, tmp_path, monkeypatch):
    monkeypatch.setattr(downloader, "download", fake_download)
    assert run_job(client)["file_name"] == "clip.mp4"
    job = run_job(client)
    assert (job["status"], job["progress"], job["file_name"]) == ("done", 100, "clip (1).mp4")
    assert sorted(f.name for f in (tmp_path / "out").iterdir()) == ["clip (1).mp4", "clip.mp4"]
    assert not list((tmp_path / "tmp").iterdir())


def test_failed_download_is_reported(client, monkeypatch):
    def fail(*_):
        raise downloader.DownloadFailed("Unsupported URL")

    monkeypatch.setattr(downloader, "download", fail)
    job = run_job(client)
    assert (job["status"], job["error"]) == ("error", "Unsupported URL")


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://example.com/a", "hello"])
def test_only_web_links(client, url):
    assert client.post("/download", json={"url": url}).status_code == 422


def test_drive_needs_login(client):
    body = {"url": "https://example.com/v", "target": "drive"}
    assert client.post("/download", json=body).status_code == 401


def test_login_and_upload(client, monkeypatch):
    flow = SimpleNamespace(credentials="creds", fetch_token=lambda code: None)
    flow.authorization_url = lambda **_: ("https://accounts.google.com/x?state=abc", "abc")
    monkeypatch.setattr(auth, "DRIVE_ENABLED", True)
    monkeypatch.setattr(auth, "_new_flow", lambda: flow)
    monkeypatch.setattr(drive, "get_profile", lambda creds: {"name": "Zekk", "avatar": ""})

    url = client.get("/auth/login").json()["auth_url"]
    state = parse_qs(urlparse(url).query)["state"][0]
    done = client.get("/auth/callback", params={"code": "1", "state": state}, follow_redirects=False)
    assert done.headers["location"] == "/auth-callback.html"
    assert client.get("/auth/me").json() == {"logged_in": True, "name": "Zekk", "avatar": ""}

    uploads = []

    def upload(path, credentials, folder, on_progress):
        uploads.append((path.name, credentials, folder))
        return "https://drive.google.com/file/1"

    monkeypatch.setattr(downloader, "download", fake_download)
    monkeypatch.setattr(drive, "upload", upload)
    job = run_job(client, target="drive", folder=" Film ")
    assert job["drive_link"] == "https://drive.google.com/file/1"
    assert uploads == [("clip.mp4", "creds", "Film")]

    client.post("/auth/logout")
    assert client.get("/auth/me").json() == {"logged_in": False}


def test_login_with_a_foreign_state_is_refused(client):
    done = client.get("/auth/callback", params={"code": "1", "state": "x"}, follow_redirects=False)
    assert done.headers["location"] == "/auth-callback.html?error=1"


def test_drive_folder_is_reused_or_created():
    class Files:
        def __init__(self, found):
            self.found, self.created = found, []

        def files(self):
            return self

        def list(self, q, **_):
            self.query = q
            return SimpleNamespace(execute=lambda: {"files": self.found})

        def create(self, body, **_):
            self.created.append(body["name"])
            return SimpleNamespace(execute=lambda: {"id": "new"})

    existing, missing = Files([{"id": "old"}]), Files([])
    assert drive.find_or_create_folder(existing, "A") == "old" and existing.created == []
    assert drive.find_or_create_folder(missing, "it's") == "new" and missing.created == ["it's"]
    assert "it\\'s" in missing.query


def test_real_download_with_yt_dlp(tmp_path):
    """The real yt-dlp fetches a file from a small server on this computer."""
    source, target = tmp_path / "web", tmp_path / "target"
    source.mkdir(), target.mkdir()
    (source / "sample.mp4").write_bytes(b"\0\0\0\x18ftypmp42" + b"0" * 5000)
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=source)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        path = downloader.download(
            f"http://127.0.0.1:{server.server_port}/sample.mp4", target, "video", lambda _: None
        )
        server.shutdown()
    assert (path.name, path.stat().st_size) == ("sample.mp4", 5012)
