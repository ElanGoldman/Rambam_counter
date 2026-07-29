"""
Counts the total number of halachos (individual law paragraphs) across all
sections of the Mishneh Torah, using locally cached JSON files downloaded by
download_mishneh_torah.py.

Structure of each cached file (Sefaria API response):
  text          -> list of chapters
  text[i]       -> list of halachos in chapter i
  sectionNames  -> ['Chapter', 'Halakhah'] for standard halakhic sections
  lengths       -> [num_chapters, total_halachos]
"""

import json
import os
import glob
from collections import Counter

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# These are introductory/appendix texts included in the Sefaria export that are
# not halakhic sections in the traditional sense.
NON_HALAKHIC = {
    "Mishneh Torah, Transmission of the Oral Law",
    "Mishneh Torah, Positive Mitzvot",
    "Mishneh Torah, Negative Mitzvot",
    "Mishneh Torah, Overview of Mishneh Torah Contents",
    "Mishneh Torah, The Order of Prayer",
}


def count_halachos(text: list) -> int:
    """Sum the halachos across all chapters in a section's text field."""
    total = 0
    for chapter in text:
        if isinstance(chapter, list):
            total += len(chapter)
    return total


def main():
    files = sorted(glob.glob(os.path.join(DATA_DIR, "*.json")))
    if not files:
        print(f"No data files found in {DATA_DIR}. Run download_mishneh_torah.py first.")
        return

    section_counts: list[tuple[str, int, int]] = []  # (title, chapters, halachos)
    skipped: list[str] = []
    warnings: list[str] = []

    for path in files:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        title = data.get("indexTitle") or data.get("book", os.path.basename(path))
        section_names = data.get("sectionNames", [])
        text = data.get("text", [])

        if title in NON_HALAKHIC:
            skipped.append(title)
            continue

        if section_names != ["Chapter", "Halakhah"]:
            warnings.append(
                f"WARNING: '{title}' has unexpected sectionNames={section_names!r}, skipping"
            )
            skipped.append(title)
            continue

        num_chapters = len([ch for ch in text if isinstance(ch, list)])
        num_halachos = count_halachos(text)
        section_counts.append((title, num_chapters, num_halachos))

    print(f"{'Section':<60} {'Chapters':>8} {'Halachos':>9}")
    print("-" * 80)
    for title, chapters, halachos in section_counts:
        short = title.replace("Mishneh Torah, ", "")
        print(f"{short:<60} {chapters:>8} {halachos:>9}")

    print("-" * 80)
    total_chapters = sum(c for _, c, _ in section_counts)
    total_halachos = sum(h for _, _, h in section_counts)
    print(f"{'TOTAL':<60} {total_chapters:>8} {total_halachos:>9}")
    print(f"\nHalakhic sections counted: {len(section_counts)}")

    if skipped:
        print(f"\nSkipped ({len(skipped)} non-halakhic / excluded):")
        for s in skipped:
            print(f"  {s}")

    for w in warnings:
        print(w)


if __name__ == "__main__":
    main()
