import base64
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse

from routes.audio.listen_end_points import audio_router
from routes.feed.feed_end_points import feed_router
from routes.poems.poem_end_points import poem_router

BASE_DIR = Path(__file__).resolve().parent
LISTEN_DIR = BASE_DIR / "listen"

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

app.include_router(poem_router)
app.include_router(feed_router)
app.include_router(audio_router)

BASE_DIR = Path(__file__).resolve().parent
STYLE_FILE = BASE_DIR / "swagger_ui_style.txt"
LOGO_FILE = BASE_DIR / "guman_app_logo.png"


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
    if LOGO_FILE.exists():
        b64_logo = base64.b64encode(LOGO_FILE.read_bytes()).decode("utf-8")
        favicon_url = f"data:image/png;base64,{b64_logo}"
    else:
        favicon_url = "/logo.png?v=2"

    html = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} — Literary Docs",
        swagger_favicon_url=favicon_url,
        swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    )

    custom_css = STYLE_FILE.read_text(encoding="utf-8") if STYLE_FILE.exists() else ""
    if custom_css and "<style" not in custom_css.lower():
        custom_css = f"<style>\n{custom_css}\n</style>"

    styled_body = html.body.decode("utf-8").replace("</head>", f"{custom_css}</head>")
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
