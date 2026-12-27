"""Google sign-in. Tokens stay in this server's memory, never in the page."""
import secrets
import time

from fastapi import APIRouter, Cookie, HTTPException, Response
from fastapi.responses import RedirectResponse

from ..core.config import DRIVE_ENABLED, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, REDIRECT_URI
from ..services import drive

router = APIRouter(prefix="/auth", tags=["auth"])

# drive.file: ZEDD only ever sees the files and folders that it created itself.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
LOGIN_TTL = 600

_pending: dict[str, tuple[float, object]] = {}  # state -> (started, flow)
_sessions: dict[str, dict] = {}  # session id -> credentials and profile


def credentials_for(session_id: str | None):
    session = _sessions.get(session_id or "")
    return session["credentials"] if session else None


def _new_flow():
    from google_auth_oauthlib.flow import Flow

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
    )
    flow.redirect_uri = REDIRECT_URI
    return flow


@router.get("/login")
def login(response: Response):
    if not DRIVE_ENABLED:
        raise HTTPException(503, "Google Drive is not set up. Fill in backend/.env first.")
    now = time.time()
    for state in [s for s, (started, _) in _pending.items() if now - started > LOGIN_TTL]:
        del _pending[state]

    flow = _new_flow()
    url, state = flow.authorization_url(prompt="consent", access_type="offline")
    # The same flow object must finish the login: it holds the PKCE verifier.
    _pending[state] = (now, flow)
    response.set_cookie("zedd_state", state, max_age=LOGIN_TTL, httponly=True, samesite="lax")
    return {"auth_url": url}


@router.get("/callback")
def callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    zedd_state: str | None = Cookie(default=None),
):
    started, flow = _pending.pop(state or "", (0, None))
    expired = time.time() - started > LOGIN_TTL
    if error or not code or flow is None or expired or state != zedd_state:
        return RedirectResponse("/auth-callback.html?error=1", status_code=303)
    try:
        flow.fetch_token(code=code)
        profile = drive.get_profile(flow.credentials)
    except Exception as exc:  # Google can refuse in many ways; the page shows one message
        print(f"[ZEDD] Google login failed: {exc}")
        return RedirectResponse("/auth-callback.html?error=1", status_code=303)

    session_id = secrets.token_urlsafe(32)
    _sessions[session_id] = {"credentials": flow.credentials, **profile}
    response = RedirectResponse("/auth-callback.html", status_code=303)
    response.set_cookie("zedd_session", session_id, httponly=True, samesite="lax")
    response.delete_cookie("zedd_state")
    return response


@router.get("/me")
def me(zedd_session: str | None = Cookie(default=None)):
    session = _sessions.get(zedd_session or "")
    if not session:
        return {"logged_in": False}
    return {"logged_in": True, "name": session["name"], "avatar": session["avatar"]}


@router.post("/logout")
def logout(response: Response, zedd_session: str | None = Cookie(default=None)):
    _sessions.pop(zedd_session or "", None)
    response.delete_cookie("zedd_session")
    return {"logged_in": False}
