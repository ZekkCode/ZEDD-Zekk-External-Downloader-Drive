# Contributing

Thanks for helping. English and Indonesian are both fine in issues and pull requests.

## Set up

```bash
git clone https://github.com/zekkstore-dev/ZEDD-Zekk-External-Downloader-Drive.git
cd ZEDD-Zekk-External-Downloader-Drive/backend
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux and macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python run.py
```

The page in `frontend/` has no build step. Edit it and refresh the browser.

## Test

```bash
cd backend
python -m pytest
```

The tests need no Google account and no internet connection.

## Pull requests

- Keep one change per pull request, and say how you checked it.
- Page text lives in the `TEXT` object in `frontend/script.js`. Add both `id` and `en`.
- Never commit `backend/.env`, tokens, or downloaded files.
- If one site fails, update yt-dlp first (`pip install -U "yt-dlp[default]"`). Site support belongs in [yt-dlp](https://github.com/yt-dlp/yt-dlp).
