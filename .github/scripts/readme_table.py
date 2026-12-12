# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# readme_table.py [--check] [--root <dir>]: writes README.md's package table from index.toml,
# so the README always says what `adam package search` finds. One row per [[package]],
# official packages first, then by name: the package, the release `adam package add <name>`
# takes (its newest full release in SemVer order; with pre-releases only, the newest of
# them, as adam package search shows it), the library it wraps with that release's
# library_version, its description, its owner (official: made by the maintainers) and its
# license. The table sits between the README's two marker lines. --check writes nothing:
# exit 1 when the README's table differs (the diff is printed). Exit 1 also on an index it
# cannot read.

import argparse
import difflib
import sys
from pathlib import Path

import pkgindex

BEGIN = "<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->"
END = "<!-- packages:end -->"
HEADER = [
    "| Package | Version | Wraps | What it does | Owner | License |",
    "|---|---|---|---|---|---|",
]
EMPTY_ROW = "| *none yet* | | | | | |"


def cell(text: str) -> str:
    """One Markdown table cell: pipes escaped, line breaks folded."""
    folded = " ".join(str(text).split())
    return folded.replace("|", "\\|")


def table_rows(root: Path) -> list:
    _, packages = pkgindex.load((root / "index.toml").read_text(encoding="utf-8"))
    rows = []
    for entry in packages:
        newest = pkgindex.headline(entry)
        library = entry.get("library", "")
        if library:
            wraps = f"{library} {newest.get('library_version', '')}".strip()
        else:
            wraps = "-"
        official = entry.get("official", False)
        owner = f"[{cell(entry['owner'])}](https://github.com/{entry['owner']})"
        if official:
            owner += " (official)"
        # official first (0 sorts above 1), then by name
        rows.append(((0 if official else 1, entry["name"].lower()),
                     f"| {cell(entry['name'])} | {cell(newest['version'])} | {cell(wraps)} "
                     f"| {cell(entry['description'])} | {owner} | {cell(entry['license'])} |"))
    rows.sort()
    lines = [line for _, line in rows]
    if not lines:
        lines.append(EMPTY_ROW)
    return lines


def replace_table(readme_text: str, rows: list) -> str:
    lines = readme_text.split("\n")
    if lines.count(BEGIN) != 1 or lines.count(END) != 1:
        raise pkgindex.Finding(f"README.md: needs exactly one '{BEGIN}' line and one '{END}' line")
    begin = lines.index(BEGIN)
    end = lines.index(END)
    if end < begin:
        raise pkgindex.Finding("README.md: the end marker comes before the begin marker")
    generated = [BEGIN] + HEADER + rows + [END]
    return "\n".join(lines[:begin] + generated + lines[end + 1:])


def main() -> int:
    parser = argparse.ArgumentParser(description="Write README.md's package table from index.toml.")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when the table differs")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                        help="the repo's root (default: two folders above .github/scripts)")
    args = parser.parse_args()
    root = Path(args.root)
    readme_path = root / "README.md"

    try:
        readme_text = readme_path.read_text(encoding="utf-8")
        wanted = replace_table(readme_text, table_rows(root))
    except (OSError, pkgindex.Finding) as error:
        print(error)
        return 1

    if wanted == readme_text:
        print("README.md: the package table matches index.toml")
        return 0
    if args.check:
        print("README.md: the package table differs from index.toml; run python .github/scripts/readme_table.py")
        diff = difflib.unified_diff(readme_text.split("\n"), wanted.split("\n"),
                                    "README.md", "README.md (from index.toml)", lineterm="")
        for line in diff:
            print(line)
        return 1
    readme_path.write_bytes(wanted.encode("utf-8"))
    print("README.md: package table written from index.toml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
