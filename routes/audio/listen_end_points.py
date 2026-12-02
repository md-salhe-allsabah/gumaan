"""Dynamic Audio Streaming Router.

Discovers `.mp3` files inside `<project_root>/listen` at application startup
and registers individual `GET` endpoints (`/listen-1`, `/listen-2`, etc.)
to stream them as `audio/mpeg`.
"""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

audio_router = APIRouter(tags=["Listen"])

# Resolves to <project_root>/listen assuming this file is two levels deep (e.g., app/routers/audio.py)
BASE_DIR = Path(__file__).resolve().parents[2]
LISTEN_DIR = BASE_DIR / "listen"


def _make_audio_endpoint(file_path: Path):
    """Create a FastAPI route handler bound to a specific MP3 file.

    Uses a closure to capture `file_path` per iteration, preventing late-binding
    issues during dynamic route registration.

    Args:
        file_path: Absolute path to the `.mp3` file to stream.

    Returns:
        Callable: A zero-argument endpoint function returning a `FileResponse`.
    """
    def serve_mp3() -> FileResponse:
        return FileResponse(path=file_path, media_type="audio/mpeg")

    return serve_mp3


if LISTEN_DIR.exists():
    for idx, mp3_file in enumerate(sorted(LISTEN_DIR.glob("*.mp3")), start=1):
        audio_router.add_api_route(
            path=f"/listen-{idx}",
            endpoint=_make_audio_endpoint(mp3_file),
            methods=["GET"],
            operation_id=f"listen_track_{idx}",
            summary=f"Listen: {mp3_file.stem}",
            description=(
                f"Streams the MP3 audio file **`{mp3_file.name}`** (`audio/mpeg`).\n\n"
                "### Behavior\n"
                f"- **Track Index:** `{idx}` (determined alphabetically from `listen/` at startup)\n"
                "- **Seeking / Scrubbing:** Automatically supports HTTP `Range` requests (`206 Partial Content`)\n"
                "- **Caching:** Includes `ETag` and `Last-Modified` headers for browser caching"
            ),
            response_description=f"MP3 audio stream for {mp3_file.name}",
            responses={
                200: {
                    "content": {"audio/mpeg": {}},
                    "description": f"Full audio stream of `{mp3_file.name}`.",
                },
                206: {
                    "content": {"audio/mpeg": {}},
                    "description": f"Partial byte-range audio stream of `{mp3_file.name}`.",
                },
                404: {
                    "description": "Audio file was removed or renamed on disk after server startup.",
                },
                416: {
                    "description": "Requested `Range` header is outside the bounds of the file.",
                },
            },
        )
