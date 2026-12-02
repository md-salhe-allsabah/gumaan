import json
import re
import sys
from pathlib import Path

# Add the root 'backlog' folder to sys.path so 'Scrappers' can always be imported
sys.path.append(str(Path(__file__).resolve().parent.parent))

from Scrappers.poet_asset_scrapper import (
    get_all_files,
    get_all_folder,
    get_file_content,
)


def generate_individual_poem_jsons(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> None:
    """Creates a separate JSON file for each poem inside json_dir/poems/."""
    assets = Path(assets_dir)
    poems_output_dir = Path(json_dir) / "poems"
    poems_output_dir.mkdir(parents=True, exist_ok=True)

    TAG_ALIASES = {
        "hindi": "hindi",
        "hin": "hindi",
        "hi": "hindi",
        "english": "english",
        "eng": "english",
        "en": "english",
        "roman": "english",
        "urdu": "urdu",
        "urd": "urdu",
        "ur": "urdu",
    }

    poets = sorted(get_all_folder(assets))
    poem_id = 1

    for poet_id, poet_slug in enumerate(poets, start=1):
        clean_poet_name = poet_slug.replace("-", " ").replace("_", " ").title()
        poet_folder = assets / poet_slug
        poem_files = sorted(get_all_files(poet_folder))

        for file_name in poem_files:
            file_path = poet_folder / file_name
            raw_text = get_file_content(file_path) or ""

            # Format title: "aankh-se-duur-ahmad-faraz-ghazals.txt" -> "Aankh Se Duur"
            clean_title = (
                Path(file_name)
                .stem.replace("-", " ")
                .replace("_", " ")
                .title()
            )
            clean_title = re.sub(
                rf"\s+{re.escape(clean_poet_name)}\s+Ghazals(?:\s+\d+)?$",
                "",
                clean_title,
                flags=re.IGNORECASE,
            ).strip()

            sections = re.split(r"\[([^\]]+)\]", raw_text)
            parsed_langs = {"hindi": None, "urdu": None, "english": None}

            for i in range(1, len(sections), 2):
                raw_tag = sections[i].strip().lower()
                text = sections[i + 1].strip()
                mapped_key = TAG_ALIASES.get(raw_tag)
                if mapped_key:
                    parsed_langs[mapped_key] = text

            poem_data = {
                "poem_id": poem_id,
                "poem_title": clean_title,
                "poet_id": poet_id,
                "poet": clean_poet_name,
                "poem": parsed_langs,
            }

            output_file = poems_output_dir / f"{poem_id}.json"
            output_file.write_text(
                json.dumps(poem_data, indent=4, ensure_ascii=False),
                encoding="utf-8",
            )
            poem_id += 1

    print(f"Saved {poem_id - 1} individual poem files to {poems_output_dir}")


if __name__ == "__main__":
    generate_individual_poem_jsons()
