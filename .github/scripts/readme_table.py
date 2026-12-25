# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# readme_table.py [--check] [--root <dir>]: writes README.md's package lists from index.toml,
# so the README always says what `adam package search` finds. One row per [[package]], by name:
# the package (a link to its release), what it does (its description, without the words every
# binding repeats) and the release `adam package add <name>` takes (its newest full release in
# SemVer order; with pre-releases only, the newest of them, as adam package search shows it).
# Official packages come first; a family of at least FAMILY_SIZE packages (`stb_`) folds into a
# list of its own; endorsed packages follow, each with its owner. The lists sit between the
# README's two marker lines. --check writes nothing: exit 1 when the README's lists differ (the
# diff is printed). Exit 1 also on an index it cannot read.

import argparse
import difflib
import sys
from pathlib import Path

import pkgindex

BEGIN = "<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->"
END = "<!-- packages:end -->"
RELEASES = "https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/"
HEADER = ["| Package | What it does | Version |", "|---|---|---|"]
OWNED_HEADER = ["| Package | What it does | Version | By |", "|---|---|---|---|"]
FAMILY_SIZE = 5


def cell(text: str) -> str:
    """One Markdown table cell: pipes escaped, line breaks folded."""
    folded = " ".join(str(text).split())
    return folded.replace("|", "\\|")


def summary(name: str, description: str) -> str:
    """The description as a row shows it: "<name> bindings: " and ", linked statically" say
    the same in nearly every row."""
    text = description.removesuffix(", linked statically")
    for start in (f"{name} bindings: ", f"{name}: "):
        text = text.removeprefix(start)
    # a sentence starts with a capital, a name written small (glTF, llama.cpp) stays as it is
    first = text.split(" ")[0]
    if first.isalpha() and first.islower():
        text = text[:1].upper() + text[1:]
    return text


def row(entry: dict, owned: bool) -> str:
    version = pkgindex.headline(entry)["version"]
    release = f"{RELEASES}{entry['name']}-{version}"
    line = (f"| [{cell(entry['name'])}]({release}) | {cell(summary(entry['name'], entry['description']))} "
            f"| {cell(version)} |")
    if owned:
        line += f" [{cell(entry['owner'])}](https://github.com/{entry['owner']}) |"
    return line


def table_rows(root: Path) -> list:
    _, packages = pkgindex.load((root / "index.toml").read_text(encoding="utf-8"))
    if not packages:
        return ["*None yet.*"]
    packages = sorted(packages, key=lambda entry: entry["name"].lower())
    official = [entry for entry in packages if entry.get("official", False)]
    endorsed = [entry for entry in packages if not entry.get("official", False)]
    families = {}
    for entry in official:
        if "_" in entry["name"]:
            families.setdefault(entry["name"].split("_")[0], []).append(entry)
    families = {name: found for name, found in families.items() if len(found) >= FAMILY_SIZE}
    folded = {entry["name"] for found in families.values() for entry in found}
    lines = [""]
    if official:
        lines += HEADER + [row(entry, False) for entry in official if entry["name"] not in folded] + [""]
    for name, found in sorted(families.items()):
        lines += ["<details>", f"<summary><b>The {name} libraries</b> ({len(found)} packages)</summary>", ""]
        lines += HEADER + [row(entry, False) for entry in found] + ["", "</details>", ""]
    if endorsed:
        lines += ["**Endorsed**", ""] + OWNED_HEADER + [row(entry, True) for entry in endorsed] + [""]
    return lines


def replace_table(readme_text: str, rows: list) -> str:
    lines = readme_text.split("\n")
    if lines.count(BEGIN) != 1 or lines.count(END) != 1:
        raise pkgindex.Finding(f"README.md: needs exactly one '{BEGIN}' line and one '{END}' line")
    begin = lines.index(BEGIN)
    end = lines.index(END)
    if end < begin:
        raise pkgindex.Finding("README.md: the end marker comes before the begin marker")
    generated = [BEGIN] + rows + [END]
    return "\n".join(lines[:begin] + generated + lines[end + 1:])


def main() -> int:
    parser = argparse.ArgumentParser(description="Write README.md's package lists from index.toml.")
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
