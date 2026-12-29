import requests
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .routes import auth, issues, runs

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.include_router(auth.router, prefix="/api")
for router in (issues.router, runs.router):
    app.include_router(router, prefix="/api", dependencies=[Depends(auth.require_session)])


@app.middleware("http")
async def protect_requests(request: Request, call_next):
    if request.method != "GET" and request.headers.get("x-issuepilot") != "1":
        return JSONResponse({"detail": "Invalid request"}, 403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(requests.RequestException)
async def github_error(request, error):
    status = error.response.status_code if error.response is not None else 502
    messages = {
        404: "Repository or issue not found. Check the name and access.",
        401: "GitHub rejected the configured token.",
        403: "GitHub denied access or the rate limit was reached.",
    }
    detail = messages.get(status, "GitHub request failed. Try again.")
    return JSONResponse({"detail": detail}, 502)


@app.exception_handler(RuntimeError)
async def pagination_error(request, error):
    return JSONResponse({"detail": str(error)}, 502)
