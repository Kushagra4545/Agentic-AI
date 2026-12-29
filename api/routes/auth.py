import os
import secrets
from time import monotonic

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from backend.config import GITHUB_TOKEN, GROQ_API_KEY, LLM_MODEL

router = APIRouter()
password = os.getenv("ISSUEPILOT_PASSWORD")
if not password:
    password = secrets.token_urlsafe(18)
    print(f"Temporary IssuePilot password: {password}", flush=True)

sessions = {}
failed_attempts = []
SESSION_LIFETIME = 8 * 3600


class Credentials(BaseModel):
    password: str


def require_session(request: Request):
    if sessions.get(request.cookies.get("pilot"), 0) <= monotonic():
        raise HTTPException(401, "Sign in to continue.")


@router.post("/login")
async def login(body: Credentials, response: Response):
    failed_attempts[:] = [t for t in failed_attempts if t > monotonic() - 60]
    if len(failed_attempts) >= 10:
        raise HTTPException(429, "Too many attempts. Try again in a minute.")
    if len(body.password) > 512 or not secrets.compare_digest(body.password.encode(), password.encode()):
        failed_attempts.append(monotonic())
        raise HTTPException(401, "Incorrect workspace password.")
    failed_attempts.clear()
    token = secrets.token_urlsafe(32)
    sessions.clear()
    sessions[token] = monotonic() + SESSION_LIFETIME
    response.set_cookie("pilot", token, httponly=True, samesite="strict", max_age=SESSION_LIFETIME)
    return {"ok": True}


@router.post("/logout", dependencies=[Depends(require_session)])
def logout(request: Request, response: Response):
    sessions.pop(request.cookies.get("pilot"), None)
    response.delete_cookie("pilot")


@router.get("/session", dependencies=[Depends(require_session)])
def session():
    return {"model": LLM_MODEL, "github": bool(GITHUB_TOKEN), "groq": bool(GROQ_API_KEY)}
