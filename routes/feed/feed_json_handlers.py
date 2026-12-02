import json
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2] / "json_assets"
FEED_INDEX_FILE = BASE_DIR / "poems.json"
FEED_FOLDER = BASE_DIR / "poems"


def get_all_feed() -> list[dict]:
    """Load all feed items from json_assets/feed.json, or fallback to json_assets/feed/*.json."""
    if FEED_INDEX_FILE.exists():
        with open(FEED_INDEX_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    if FEED_FOLDER.exists():
        feed_files = sorted(
            FEED_FOLDER.glob("*.json"),
            key=lambda f: int(f.stem) if f.stem.isdigit() else f.stem,
        )
        all_items = []
        for file_path in feed_files:
            with open(file_path, "r", encoding="utf-8") as file:
                all_items.append(json.load(file))
        return all_items

    print(f"[WARNING] Neither {FEED_INDEX_FILE} nor {FEED_FOLDER} exists!")
    return []


def get_feed(batch_size: int = 5) -> list[dict]:
    """Pick 5 random JSON files from json_assets/feed/ and return their contents."""
    if not FEED_FOLDER.exists():
        print(f"[WARNING] Folder not found: {FEED_FOLDER}")
        return []
    feed_files = list(FEED_FOLDER.glob("*.json"))
    if not feed_files:
        print(f"[WARNING] No .json files found inside: {FEED_FOLDER}")
        return []
    selected_files = random.sample(feed_files, min(batch_size, len(feed_files)))
    feed_batch = []
    for file_path in selected_files:
        with open(file_path, "r", encoding="utf-8") as file:
            feed_batch.append(json.load(file))
    return feed_batch


def get_random_feed() -> dict | None:
    """Pick a random JSON file from json_assets/feed/ and return its contents."""
    if not FEED_FOLDER.exists():
        print(f"[WARNING] Folder not found: {FEED_FOLDER}")
        return None
    feed_files = list(FEED_FOLDER.glob("*.json"))
    if not feed_files:
        print(f"[WARNING] No .json files found inside: {FEED_FOLDER}")
        return None
    random_file = random.choice(feed_files)
    with open(random_file, "r", encoding="utf-8") as file:
        return json.load(file)
