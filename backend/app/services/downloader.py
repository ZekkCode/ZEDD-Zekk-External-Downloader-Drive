"""Thin wrapper around yt-dlp."""
import re
import shutil
from pathlib import Path
from typing import Callable

import yt_dlp

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


class DownloadFailed(Exception):
    pass


def build_options(folder: Path, kind: str, has_ffmpeg: bool, on_progress: Callable[[float], None]) -> dict:
    def hook(event: dict):
        total = event.get("total_bytes") or event.get("total_bytes_estimate")
        if event["status"] == "downloading" and total:
            on_progress(min(100.0, event.get("downloaded_bytes", 0) * 100 / total))

    options = {
        "outtmpl": str(folder / "%(title).120B.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "windowsfilenames": True,
        "progress_hooks": [hook],
        # YouTube needs a JavaScript runtime. Use whichever one is installed.
        "js_runtimes": {"deno": {}, "node": {}},
    }
    if kind == "audio":
        options["format"] = "bestaudio/best"
        if has_ffmpeg:
            options["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
    elif has_ffmpeg:
        options["format"] = "bestvideo+bestaudio/best"
        options["merge_output_format"] = "mp4/mkv"
    else:
        # Without FFmpeg, separate video and audio streams cannot be joined.
        options["format"] = "best"
    return options


def download(url: str, folder: Path, kind: str, on_progress: Callable[[float], None]) -> Path:
    """Download one item into an empty folder and return the finished file."""
    options = build_options(folder, kind, shutil.which("ffmpeg") is not None, on_progress)
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
    except yt_dlp.utils.YoutubeDLError as exc:
        message = _ANSI.sub("", str(exc)).removeprefix("ERROR: ")
        raise DownloadFailed(message.split("; please report this issue")[0]) from exc

    files = [f for f in folder.iterdir() if f.is_file() and f.suffix not in (".part", ".ytdl")]
    if not files:
        raise DownloadFailed("Nothing to download was found at this link.")
    return max(files, key=lambda f: f.stat().st_size)
