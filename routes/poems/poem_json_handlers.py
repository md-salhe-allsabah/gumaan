import json
import random
from pathlib import Path

# Resolves to E:\projects\Application development\backend\backlog\json_assets
BASE_DIR = Path(__file__).resolve().parents[2] / "json_assets"
POEMS_INDEX_FILE = BASE_DIR / "poems.json"
POEMS_FOLDER = BASE_DIR / "poems"


def get_all_poems() -> list[dict]:
    """Load and return all poems from json_assets/poems.json."""
    if not POEMS_INDEX_FILE.exists():
        return []
    with open(POEMS_INDEX_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_poem_json(poem_id: int) -> dict | None:
    """Directly load json_assets/poems/{poem_id}.json."""
    poem_file = POEMS_FOLDER / f"{poem_id}.json"
    if not poem_file.exists():
        return None
    with open(poem_file, "r", encoding="utf-8") as file:
        return json.load(file)


def get_random_poem_json() -> dict | None:
    """Pick a random JSON file from json_assets/poems/ and return its contents."""
    if not POEMS_FOLDER.exists():
        return None
    poem_files = list(POEMS_FOLDER.glob("*.json"))
    if not poem_files:
        return None
    random_file = random.choice(poem_files)
    with open(random_file, "r", encoding="utf-8") as file:
        return json.load(file)
