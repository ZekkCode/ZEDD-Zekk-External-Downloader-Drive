"""Background jobs: download, then keep the file here or send it to Drive."""
import shutil
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from ..core.config import DOWNLOAD_DIR, TEMP_DIR
from . import downloader, drive

KEEP_JOBS = 100

_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="zedd")
_jobs: dict[str, "Job"] = {}


@dataclass
class Job:
    id: str
    status: str = "queued"  # queued, downloading, uploading, done, error
    progress: float = 0
    file_name: str = ""
    saved_to: str = ""
    drive_link: str = ""
    error: str = ""

    def as_dict(self) -> dict:
        return {**self.__dict__, "progress": round(self.progress)}

    def set_progress(self, value: float):
        self.progress = value


def get(job_id: str) -> Job | None:
    return _jobs.get(job_id)


def start(url: str, kind: str, credentials=None, folder: str = "") -> Job:
    finished = [j.id for j in _jobs.values() if j.status in ("done", "error")]
    for old in finished[: max(0, len(_jobs) - KEEP_JOBS + 1)]:
        del _jobs[old]
    job = Job(id=uuid.uuid4().hex)
    _jobs[job.id] = job
    _pool.submit(_run, job, url, kind, credentials, folder)
    return job


def _free_path(folder: Path, name: str) -> Path:
    """Never overwrite an earlier download: add (1), (2), ... instead."""
    target = folder / name
    number = 1
    while target.exists():
        target = folder / f"{Path(name).stem} ({number}){Path(name).suffix}"
        number += 1
    return target


def _run(job: Job, url: str, kind: str, credentials, folder: str):
    work = TEMP_DIR / job.id
    try:
        work.mkdir(parents=True)
        job.status = "downloading"
        path = downloader.download(url, work, kind, job.set_progress)
        job.file_name = path.name

        if credentials is not None:
            job.progress, job.status = 0, "uploading"
            job.drive_link = drive.upload(path, credentials, folder, job.set_progress)
        else:
            DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
            target = _free_path(DOWNLOAD_DIR, path.name)
            shutil.move(path, target)
            job.file_name, job.saved_to = target.name, str(target)
        job.progress, job.status = 100, "done"
    except Exception as exc:  # shown to the user, so a job never hangs
        print(f"[ZEDD] Job {job.id} failed: {exc}")
        job.error, job.status = str(exc) or type(exc).__name__, "error"
    finally:
        shutil.rmtree(work, ignore_errors=True)
