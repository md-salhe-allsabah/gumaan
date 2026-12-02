import json
import re
from pathlib import Path


def get_all_files(path: str | Path) -> list[str]:
    """Returns a list of all file names in the given directory."""
    target = Path(path)
    if not target.exists() or not target.is_dir():
        return []
    return [item.name for item in target.iterdir() if item.is_file()]


def get_all_folder(path: str | Path) -> list[str]:
    """Returns a list of all folder names in the given directory."""
    target = Path(path)
    if not target.exists() or not target.is_dir():
        return []
    return [item.name for item in target.iterdir() if item.is_dir()]


def get_file_content(path: str | Path) -> str | None:
    """Reads and returns the UTF-8 content of a file."""
    target = Path(path)
    if not target.exists() or not target.is_file():
        return None
    return target.read_text(encoding="utf-8").strip()


def club_poems(
    assets_dir: str | Path = "assets",
    output_dir: str | Path = "clubbed_assets",
) -> None:
    """Clubs language-separated poems for each poet into single {title}.txt files."""
    assets = Path(assets_dir)
    output = Path(output_dir)

    poets = get_all_folder(assets)
    print(f"Total poets found: {len(poets)}\n")

    for index, poet in enumerate(poets, start=1):
        print(f"[{index}/{len(poets)}] Working on Poet: {poet}")

        poet_src = assets / poet
        poet_dest = output / poet
        poet_dest.mkdir(parents=True, exist_ok=True)

        # Detect language folders inside this poet's directory
        lang_folders = sorted(get_all_folder(poet_src))
        print(f"  -> Language folders found: {lang_folders}")

        # Collect all unique poem filenames across detected language folders
        all_titles = set()
        for lang in lang_folders:
            files = get_all_files(poet_src / lang)
            all_titles.update(files)

        print(f"  -> Total unique poems found: {len(all_titles)}")

        # Combine content for each poem title
        for title in sorted(all_titles):
            clubbed_sections = []

            for lang in lang_folders:
                content = get_file_content(poet_src / lang / title)
                if content:
                    tag = f"[{lang.upper()}]"
                    clubbed_sections.append(f"{tag}\n{content}")

            if clubbed_sections:
                output_file = poet_dest / title
                output_file.write_text(
                    "\n\n".join(clubbed_sections), encoding="utf-8"
                )
                print(f"     ✓ Clubbed: {title}")

        print("-" * 40)


def generate_poets_json(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> list[dict]:
    """Generates poets.json inside json_dir and returns the poets list."""
    assets = Path(assets_dir)
    output_dir = Path(json_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "poets.json"

    poets = sorted(get_all_folder(assets))
    poets_data = []

    for index, poet_slug in enumerate(poets, start=1):
        poems = get_all_files(assets / poet_slug)
        clean_name = poet_slug.replace("-", " ").replace("_", " ").title()

        poets_data.append({
            "poet_id": index,
            "poet_name": clean_name,
            "number_of_poems_curated": len(poems),
        })

    output_file.write_text(
        json.dumps(poets_data, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(poets_data)} poets to {output_file}")
    return poets_data


def generate_poems_json(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> list[dict]:
    """Generates poems.json inside json_dir and returns the poems list."""
    assets = Path(assets_dir)
    output_dir = Path(json_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "poems.json"

    # Map possible folder/tag names to the standard output keys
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
    poems_data = []
    poem_id = 1

    for poet_slug in poets:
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
            # Strip trailing "{Poet Name} Ghazals" (and optional trailing numbers like " 1")
            clean_title = re.sub(
                rf"\s+{re.escape(clean_poet_name)}\s+Ghazals(?:\s+\d+)?$",
                "",
                clean_title,
                flags=re.IGNORECASE,
            ).strip()

            # Match any [TAG] regardless of characters inside brackets
            sections = re.split(r"\[([^\]]+)\]", raw_text)
            parsed_langs = {"hindi": None, "english": None, "urdu": None}

            for i in range(1, len(sections), 2):
                raw_tag = sections[i].strip().lower()
                text = sections[i + 1].strip()
                mapped_key = TAG_ALIASES.get(raw_tag)
                if mapped_key:
                    parsed_langs[mapped_key] = text

            poems_data.append({
                "poem_id": poem_id,
                "poem_title": clean_title,
                "poet": clean_poet_name,
                "poem": parsed_langs,
            })
            poem_id += 1

    output_file.write_text(
        json.dumps(poems_data, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(poems_data)} poems to {output_file}")
    return poems_data


def generate_individual_poet_jsons(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> None:
    """Creates a separate JSON file for each poet inside json_dir/poets/."""
    assets = Path(assets_dir)
    poets_output_dir = Path(json_dir) / "poets"
    poets_output_dir.mkdir(parents=True, exist_ok=True)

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
    global_poem_id = 1

    for poet_id, poet_slug in enumerate(poets, start=1):
        clean_poet_name = poet_slug.replace("-", " ").replace("_", " ").title()
        poet_folder = assets / poet_slug
        poem_files = sorted(get_all_files(poet_folder))

        poet_poems = []

        for file_name in poem_files:
            file_path = poet_folder / file_name
            raw_text = get_file_content(file_path) or ""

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

            poet_poems.append({
                "poem_id": global_poem_id,
                "poem_title": clean_title,
                "poem": parsed_langs,
            })
            global_poem_id += 1

        poet_payload = {
            "poet_id": poet_id,
            "poet_name": clean_poet_name,
            "poem_counts": len(poet_poems),
            "poems": poet_poems,
        }

        # Saves as json_assets/poets/{poet_id}.json (e.g., 1.json, 2.json)
        # Swap {poet_id} with {poet_slug} if you prefer "ahmad-faraz.json"
        output_file = poets_output_dir / f"{poet_id}.json"
        output_file.write_text(
            json.dumps(poet_payload, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"Created {output_file} ({len(poet_poems)} poems)")


def _parse_poem_file(
    file_path: Path, clean_poet_name: str
) -> tuple[str, str, dict]:
    """Helper to parse title, poetry form, and language sections from a clubbed file."""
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

    raw_text = get_file_content(file_path) or ""

    # Detect form from filename (defaults to "Ghazal" if not found)
    stem_lower = file_path.stem.lower()
    form = "Nazm" if "nazm" in stem_lower else "Ghazal"

    clean_title = (
        file_path.stem.replace("-", " ").replace("_", " ").title()
    )
    clean_title = re.sub(
        rf"\s+{re.escape(clean_poet_name)}\s+(?:Ghazals|Nazms)(?:\s+\d+)?$",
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

    return clean_title, form, parsed_langs


def generate_search_index_json(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> list[dict]:
    """Generates a lightweight search_index.json with titles, forms, and first lines."""
    assets = Path(assets_dir)
    output_dir = Path(json_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "search_index.json"

    poets = sorted(get_all_folder(assets))
    index_data = []
    poem_id = 1

    for poet_id, poet_slug in enumerate(poets, start=1):
        clean_poet_name = poet_slug.replace("-", " ").replace("_", " ").title()
        poet_folder = assets / poet_slug

        for file_name in sorted(get_all_files(poet_folder)):
            title, form, langs = _parse_poem_file(
                poet_folder / file_name, clean_poet_name
            )

            # Extract the very first line (Matla's first misra) for quick previews
            first_line_en = (
                langs["english"].splitlines()[0].strip()
                if langs["english"]
                else None
            )
            first_line_ur = (
                langs["urdu"].splitlines()[0].strip()
                if langs["urdu"]
                else None
            )

            index_data.append({
                "poem_id": poem_id,
                "poet_id": poet_id,
                "poet_name": clean_poet_name,
                "poem_title": title,
                "form": form,
                "first_line_english": first_line_en,
                "first_line_urdu": first_line_ur,
            })
            poem_id += 1

    output_file.write_text(
        json.dumps(index_data, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(index_data)} entries to {output_file}")
    return index_data


def generate_shers_json(
    assets_dir: str | Path = "clubbed_assets",
    json_dir: str | Path = "json_assets",
) -> list[dict]:
    """Splits poems into individual couplets (shers) and saves them to shers.json."""
    assets = Path(assets_dir)
    output_dir = Path(json_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "shers.json"

    poets = sorted(get_all_folder(assets))
    shers_data = []
    poem_id = 1
    sher_id = 1

    for poet_id, poet_slug in enumerate(poets, start=1):
        clean_poet_name = poet_slug.replace("-", " ").replace("_", " ").title()
        poet_folder = assets / poet_slug

        for file_name in sorted(get_all_files(poet_folder)):
            title, _, langs = _parse_poem_file(
                poet_folder / file_name, clean_poet_name
            )

            # Split each language block by blank lines into stanzas/couplets
            en_stanzas = (
                [s.strip() for s in re.split(r"\n\s*\n", langs["english"]) if s.strip()]
                if langs["english"]
                else []
            )
            hi_stanzas = (
                [s.strip() for s in re.split(r"\n\s*\n", langs["hindi"]) if s.strip()]
                if langs["hindi"]
                else []
            )
            ur_stanzas = (
                [s.strip() for s in re.split(r"\n\s*\n", langs["urdu"]) if s.strip()]
                if langs["urdu"]
                else []
            )

            max_stanzas = max(len(en_stanzas), len(hi_stanzas), len(ur_stanzas))

            for idx in range(max_stanzas):
                shers_data.append({
                    "sher_id": sher_id,
                    "poem_id": poem_id,
                    "poet_id": poet_id,
                    "poet_name": clean_poet_name,
                    "poem_title": title,
                    "sher": {
                        "hindi": hi_stanzas[idx] if idx < len(hi_stanzas) else None,
                        "urdu": ur_stanzas[idx] if idx < len(ur_stanzas) else None,
                        "english": en_stanzas[idx] if idx < len(en_stanzas) else None,
                    },
                })
                sher_id += 1

            poem_id += 1

    output_file.write_text(
        json.dumps(shers_data, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(shers_data)} couplets (shers) to {output_file}")
    return shers_data



if __name__ == "__main__":
    generate_poets_json()
    generate_poems_json()
    generate_individual_poet_jsons()
    generate_search_index_json()
    generate_shers_json()
