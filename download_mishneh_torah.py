"""
Downloads all Mishneh Torah sections from the Sefaria API and saves them as JSON
files in a local `data/` directory.
"""

import json
import os
import time
import urllib.request
import urllib.error

BASE_URL = "https://www.sefaria.org/api"
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "RambamCounter/1.0"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def get_all_mishneh_torah_titles() -> list[str]:
    """Return all section titles that begin with 'Mishneh Torah,' from the Sefaria index."""
    data = fetch_json(f"{BASE_URL}/index/")
    titles: list[str] = []

    def walk(obj):
        if isinstance(obj, list):
            for item in obj:
                walk(item)
        elif isinstance(obj, dict):
            title = obj.get("title", "")
            if title.startswith("Mishneh Torah,"):
                titles.append(title)
            if "contents" in obj:
                walk(obj["contents"])

    walk(data)
    return titles


def download_section(title: str) -> dict:
    """Fetch a single Mishneh Torah section (all chapters) from the Sefaria texts API."""
    slug = title.replace(" ", "_").replace(",", ",")
    url = f"{BASE_URL}/texts/{slug}?context=0&pad=0&sheets=0"
    return fetch_json(url)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    print("Fetching Mishneh Torah section list from Sefaria index...")
    titles = get_all_mishneh_torah_titles()
    print(f"Found {len(titles)} sections.")

    for i, title in enumerate(titles, 1):
        safe_name = title.replace("/", "_").replace(" ", "_")
        out_path = os.path.join(DATA_DIR, f"{safe_name}.json")

        if os.path.exists(out_path):
            print(f"[{i}/{len(titles)}] Skipping (cached): {title}")
            continue

        print(f"[{i}/{len(titles)}] Downloading: {title}")
        try:
            section_data = download_section(title)
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(section_data, f, ensure_ascii=False, indent=2)
        except urllib.error.HTTPError as e:
            print(f"  ERROR {e.code}: {title}")
        except Exception as e:
            print(f"  ERROR: {e}")

        time.sleep(0.25)  # be polite to the API

    print(f"\nDone. Files saved to: {DATA_DIR}")


if __name__ == "__main__":
    main()
