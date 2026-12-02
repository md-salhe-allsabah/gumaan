import base64
import html
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse, Response

from routes.audio.listen_end_points import audio_router
from routes.feed.feed_end_points import feed_router
from routes.poems.poem_end_points import poem_router
from routes.poets.poet_end_points import poet_router

BASE_DIR = Path(__file__).resolve().parent
LISTEN_DIR = BASE_DIR / "listen"
STYLE_FILE = BASE_DIR / "swagger_ui_style.txt"
LOGO_FILE = BASE_DIR / "guman_app_logo.png"

app = FastAPI(
    title="Gumaan-گماں (a subtle doubt)",
    summary="Juz gumaan aur tha hi kya mera, faqat ik mera naam tha mera",
    description=(
        "> *\"Baad-e-***_sabah_** *khamosh ho, gulzaar chup rahein,*  \n"
        "> *Woh baat kar raha hai, khabardaar chup rahein\"* — **Faiyyaz Bostan**\n\n"
        "A lightweight, JSON-backed REST API written in FastAPI for serving beautiful Urdu poetries.\n\n"
        "* **`/poems`** — *\"Hazaaron khwahishein aisi ke har khwahish pe dam nikle, bahut nikle mere armaan lekin phir bhi kam nikle\"* — **Mirza Ghalib**\n"
        "* **`/poets`** — *\"Main akela hi chala tha jaanib-e-manzil magar, log saath aate gaye aur kaarvaan banta gaya\"* — **Majrooh Sultanpuri**\n"
        "* **`/feed`** — Ek interactive feed jo aapke app ko ek aaina bana deti hai — jahan users in khoobsurat Urdu nazmon mein doob kar apni har adhoori koshishon, nakaam mohabbat, aur zaaya ki gayi mehnaton ko phir se mehsoos kar sakein."
    ),
    version="1.0.0",
    docs_url=None,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)




def _get_favicon_uri() -> str:
    """Return base64 PNG data URI so every browser tab renders the Gumaan icon."""
    if LOGO_FILE.exists():
        b64_logo = base64.b64encode(LOGO_FILE.read_bytes()).decode("utf-8")
        return f"data:image/png;base64,{b64_logo}"
    return "/favicon.ico"


@app.middleware("http")
async def inject_favicon_for_browser_tabs(request: Request, call_next) -> Response:
    """Wrap direct browser tab visits (JSON or audio) in minimal HTML with the Gumaan favicon.

    API clients (fetch, axios, curl, mobile apps, <audio> tags) receive raw JSON/MP3 untouched.
    """
    response = await call_next(request)

    # Only wrap when a browser navigates directly to the URL in a tab
    is_browser_tab = request.headers.get("sec-fetch-dest") == "document"
    if not is_browser_tab or request.url.path in {"/docs", "/redoc", "/favicon.ico", "/logo.png"}:
        return response

    content_type = response.headers.get("content-type", "")
    favicon_uri = _get_favicon_uri()

    # 1. Audio routes (/listen-1, /listen-2, ...)
    if "audio/mpeg" in content_type:
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>{html.escape(request.url.path)} — Gumaan (گماں)</title>
    <link rel="icon" type="image/png" href="{favicon_uri}" />
    <style>
        body {{ margin: 0; height: 100vh; display: flex; flex-direction: column;
               align-items: center; justify-content: center; background: #121212;
               color: #f5f5f5; font-family: system-ui, sans-serif; }}
        audio {{ width: min(90vw, 480px); margin-top: 1rem; }}
    </style>
</head>
<body>
    <h3>Gumaan Audio — {html.escape(request.url.path)}</h3>
    <audio controls autoplay src="{html.escape(request.url.path)}"></audio>
</body>
</html>"""
        return HTMLResponse(content=page, status_code=response.status_code)

    # 2. JSON routes (/, /poems, /poets, /feed, /openapi.json, etc.)
    if "application/json" in content_type:
        body_bytes = b"".join([chunk async for chunk in response.body_iterator])
        try:
            pretty_json = json.dumps(json.loads(body_bytes), indent=2, ensure_ascii=False)
        except Exception:  # noqa: BLE001
            pretty_json = body_bytes.decode("utf-8", errors="replace")

        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>{html.escape(request.url.path)} — Gumaan (گماں)</title>
    <link rel="icon" type="image/png" href="{favicon_uri}" />
    <style>
        body {{ margin: 0; padding: 1.5rem; background: #121212; color: #e6e6e6;
               font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 14px; }}
        pre {{ white-space: pre-wrap; word-wrap: break-word; line-height: 1.5; }}
    </style>
</head>
<body><pre>{html.escape(pretty_json)}</pre></body>
</html>"""
        return HTMLResponse(content=page, status_code=response.status_code)

    return response


app.include_router(poem_router)
app.include_router(poet_router)
app.include_router(feed_router)
app.include_router(audio_router)


@app.get("/logo.png", include_in_schema=False)
@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    """Serve guman_app_logo.png with no-cache headers."""
    if not LOGO_FILE.exists():
        raise HTTPException(status_code=404, detail=f"Logo not found at {LOGO_FILE}")
    return FileResponse(
        LOGO_FILE,
        media_type="image/png",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html() -> HTMLResponse:
    """Serve custom-styled Swagger UI loaded from swagger_ui_style.txt with PNG favicon."""
    html_resp = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} — Literary Docs",
        swagger_favicon_url=_get_favicon_uri(),
        swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    )

    custom_css = STYLE_FILE.read_text(encoding="utf-8") if STYLE_FILE.exists() else ""
    if custom_css and "<style" not in custom_css.lower():
        custom_css = f"<style>\n{custom_css}\n</style>"

    styled_body = html_resp.body.decode("utf-8").replace("</head>", f"{custom_css}</head>")
    return HTMLResponse(content=styled_body)


@app.get(
    "/",
    tags=["Home"],
    summary="Heartbeat of Gumaan",
    response_description="Server status paired with a poetic reflection on Gumaan.",
)
def home():
    """Root health-check route welcoming visitors to the Gumaan API."""
    return {
        "status": "alive",
        "api": "Gumaan (گماں)",
        "meaning": "Subtle intuition, wonder, and poetic reflection",
        "shayari": "Har ek gumaan mein ek nayi dastaan chhupi hai, Lafzon ke parde mein ek poori jahaan chhupi hai.",
        "translation": "Within every quiet intuition lies a new tale; behind the veil of words hides an entire world.",
    }
