import json
import random
from pathlib import Path

# Resolve the base project directory and locate the json_assets folder.
BASE_DIR = Path(__file__).resolve().parent.parent.parent
JSON_ASSETS_DIR = BASE_DIR / "json_assets"


def get_all_poets():
    """
    Load and return all poet records from the main poets.json file.

    Returns:
        list[dict]: A list of all poet records, or an empty list if none exist.
    """
    with open('json_assets/poets.json') as poets:
        poets_info = json.load(poets)
        return poets_info
    
    return []


def get_poet_json(poet_id: int) -> dict | None:
    """
    Fetch and parse a single poet's JSON file by their ID.

    Args:
        poet_id (int): The unique identifier corresponding to the poet's JSON filename.

    Returns:
        dict | None: The parsed poet record if the file exists, otherwise None.
    """
    # Build the path to the specific poet's JSON file (e.g., json_assets/poets/1.json)
    poet_file = JSON_ASSETS_DIR / "poets" / f"{poet_id}.json"
    
    # Return None if no matching file exists for the given ID
    if not poet_file.exists():
        return None

    # Open with UTF-8 encoding to safely handle Hindi/Urdu characters
    with open(poet_file, "r", encoding="utf-8") as file:
        return json.load(file)


def get_random_poet_json() -> dict | None:
    """
    Select and parse a random poet's JSON file from the poets directory.

    Returns:
        dict | None: A randomly chosen poet record, or None if the directory has no JSON files.
    """
    # Collect all .json files inside json_assets/poets/
    poet_files = list((JSON_ASSETS_DIR / "poets").glob("*.json"))
    
    # Return None if the directory is empty
    if not poet_files:
        return None

    # Pick one file at random and return its parsed JSON content
    with open(random.choice(poet_files), "r", encoding="utf-8") as file:
        return json.load(file)
