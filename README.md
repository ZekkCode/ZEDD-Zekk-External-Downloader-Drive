<div align="center">
  <img src="frontend/images/logo.png" alt="ZEDD logo" width="96">
  <h1>ZEDD</h1>
  <p><strong>Paste a link. Get the video or MP3 on your computer, or straight in your Google Drive.</strong></p>
  <p>
    <a href="https://github.com/zekkstore-dev/ZEDD-Zekk-External-Downloader-Drive/actions/workflows/tests.yml"><img src="https://github.com/zekkstore-dev/ZEDD-Zekk-External-Downloader-Drive/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-00bcd4" alt="MIT License"></a>
    <img src="https://img.shields.io/badge/python-3.10%2B-1a4fd8" alt="Python 3.10+">
  </p>
  <p>English | <a href="README.id.md">Bahasa Indonesia</a></p>
</div>

![The ZEDD page: a link field, a type and destination choice, and a progress bar](docs/screenshot.jpg)

ZEDD is a small web page for [yt-dlp](https://github.com/yt-dlp/yt-dlp) that runs on your own computer. No command line to remember, and no third-party download site in between.

## Features

- **Works without setup.** Local downloads need no account and no API key.
- **Google Drive built in.** Sign in once, and files land in a Drive folder with a link to open them.
- **Video or MP3**, with live progress.
- **Over 1000 sites**, through yt-dlp.
- **Private by design.** The server only listens on your computer. Google tokens stay in its memory, and ZEDD can only see Drive files that it created itself.
- **English and Indonesian** page.

## Quick start

You need [Python](https://www.python.org/downloads/) 3.10 or newer.

```bash
git clone https://github.com/zekkstore-dev/ZEDD-Zekk-External-Downloader-Drive.git
cd ZEDD-Zekk-External-Downloader-Drive
```

| System | Run |
|---|---|
| Windows | Double-click `start.bat`. It also fetches FFmpeg if you do not have it. |
| Linux, macOS | `./start.sh`. Install FFmpeg for the best quality and MP3. |

Your browser opens <http://localhost:8000>. Files are saved in `Downloads/ZEDD`.

For some YouTube videos yt-dlp also needs a JavaScript runtime. ZEDD uses [Deno](https://deno.com) or [Node.js](https://nodejs.org) if one is installed.

## Save to Google Drive (optional)

1. Create a project in the [Google Cloud Console](https://console.cloud.google.com/projectcreate) and enable the [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com).
2. Set up the consent screen and add your own Google account as a test user.
3. Create an [OAuth client ID](https://console.cloud.google.com/apis/credentials/oauthclient) of type **Web application** with the redirect URI `http://localhost:8000/auth/callback`.
4. Put the client ID and secret in `backend/.env`, then restart ZEDD.

The file is first downloaded to a temporary folder, uploaded, and then removed from your computer.

## Settings

All of them live in `backend/.env` and are optional.

| Setting | Default | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | empty | Turn on Google Drive |
| `REDIRECT_URI` | `http://localhost:8000/auth/callback` | Must match the one in Google Cloud |
| `LOCAL_MODE` | `false` | `true` hides Google Drive |
| `DOWNLOAD_DIR` | `Downloads/ZEDD` | Folder for local downloads |
| `PORT` | `8000` | Server port |

## How it works

```mermaid
flowchart LR
    A[Page in your browser] -->|link| B[FastAPI on localhost]
    B --> C[yt-dlp and FFmpeg]
    C --> D[Downloads/ZEDD]
    C --> E[Google Drive]
    B -.->|live progress| A
```

| Path | What it does |
|---|---|
| `backend/app/routes/` | Sign-in, starting downloads, progress stream |
| `backend/app/services/` | yt-dlp, job queue, Drive upload |
| `frontend/` | Plain HTML, CSS and JavaScript, no build step |

## Contributing

Ideas and fixes are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md). If ZEDD saves you time, a star helps other people find it.

## Fair use

Download only what you own, what is freely licensed, or what you have permission to save. Follow the terms of each site and the copyright law where you live.

## License

[MIT](LICENSE). ZEDD is maintained by [Zakaria Mujur Prasetyo](https://github.com/ZekkCode) and grew out of [Download-Video-Lewat-Network-Capture](https://github.com/ZekkCode/Download-Video-Lewat-Network-Capture).
