# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# readme_table.py [--check] [--root <dir>]: writes README.md's package table from
# index.toml, so the README always says what `adam package search` finds. One row
# per [[package]], sorted by name: the package (linked to its folder), the release
# `adam package add <name>` takes (its newest full release in SemVer order; a package
# with pre-releases only shows its newest pre-release, as adam package search does),
# the library it wraps with that release's library_version,
# its description, and the license its packages/<name>/project.toml names
# ([package] license). The table sits between the README's two marker lines.
# --check writes nothing: exit 1 when the README's table differs (the diff is
# printed), so a pull request changing the index, a package's license or the
# table by hand is caught. Exit 1 also on an index or manifest it cannot read.

import argparse
import difflib
import re
import sys
import tomllib
from pathlib import Path

BEGIN = "<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->"
END = "<!-- packages:end -->"
HEADER = [
    "| Package | Version | Wraps | What it does | License |",
    "|---|---|---|---|---|",
]
EMPTY_ROW = "| *none yet* | | | | |"
SEMVER = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
HASH = re.compile(r"^adam-tree-v1:[0-9a-f]{64}$")


class Finding(Exception):
    """A finding in index.toml or a package manifest."""


def semver_key(text: str):
    """SemVer 2.0 precedence: a release sorts above its pre-releases; build metadata is ignored."""
    match = SEMVER.match(text)
    major = int(match.group(1))
    minor = int(match.group(2))
    patch = int(match.group(3))
    pre = match.group(4)
    if pre is None:
        # (1,) sorts above every (0, ...) pre-release tuple
        return (major, minor, patch, (1,))
    parts = []
    for part in pre.split("."):
        if part.isdigit():
            # numeric identifiers sort below alphanumeric ones, then by value
            parts.append((0, int(part), ""))
        else:
            parts.append((1, 0, part))
    return (major, minor, patch, (0, tuple(parts)))


def cell(text: str) -> str:
    """One Markdown table cell: pipes escaped, line breaks folded."""
    folded = " ".join(str(text).split())
    return folded.replace("|", "\\|")


def read_toml(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise Finding(f"{path}: cannot be read: {error}")


def license_of(root: Path, name: str) -> str:
    manifest_path = root / "packages" / name / "project.toml"
    if not manifest_path.is_file():
        raise Finding(f"index.toml: package '{name}' has no folder packages/{name}/ with a project.toml")
    manifest = read_toml(manifest_path)
    package = manifest.get("package")
    if not isinstance(package, dict) or not str(package.get("license", "")).strip():
        raise Finding(f"{manifest_path}: [package] has no license")
    return str(package["license"]).strip()


def table_rows(root: Path) -> list:
    index_path = root / "index.toml"
    index = read_toml(index_path)
    if index.get("format") != 1:
        raise Finding(f"{index_path}: format must be 1")
    packages = index.get("package", [])
    if not isinstance(packages, list):
        raise Finding(f"{index_path}: package must be an array of tables ([[package]])")

    rows = []
    seen = set()
    for package in packages:
        name = str(package.get("name", ""))
        if not NAME.match(name):
            raise Finding(f"{index_path}: a [[package]] has no valid name ('{name}')")
        if name in seen:
            raise Finding(f"{index_path}: package '{name}' is listed twice")
        seen.add(name)
        description = str(package.get("description", "")).strip()
        if not description:
            raise Finding(f"{index_path}: package '{name}' has no description")
        library = str(package.get("library", "")).strip()

        versions = package.get("version", [])
        if not isinstance(versions, list) or not versions:
            raise Finding(f"{index_path}: package '{name}' has no [[package.version]]")
        for version in versions:
            text = str(version.get("version", ""))
            if not SEMVER.match(text):
                raise Finding(f"{index_path}: package '{name}' version '{text}' is not SemVer")
            if not str(version.get("url", "")).startswith("https://"):
                raise Finding(f"{index_path}: {name} {text}: url must be https://")
            if not HASH.match(str(version.get("hash", ""))):
                raise Finding(f"{index_path}: {name} {text}: hash is not adam-tree-v1:<64 hex>")
        # The release a name alone takes: the newest full one (a pre-release only by name);
        # with pre-releases only, the newest of them, as adam package search shows it
        full = [version for version in versions if semver_key(str(version["version"]))[3] == (1,)]
        newest = max(full or versions, key=lambda version: semver_key(str(version["version"])))

        if library:
            library_version = str(newest.get("library_version", "")).strip()
            if library_version:
                wraps = f"{library} {library_version}"
            else:
                wraps = library
        else:
            wraps = "-"

        rows.append((name.lower(), name, str(newest["version"]), wraps, description, license_of(root, name)))

    rows.sort()
    lines = []
    for _, name, version, wraps, description, license_text in rows:
        lines.append(
            f"| [{cell(name)}](packages/{name}/) | {cell(version)} | {cell(wraps)} "
            f"| {cell(description)} | {cell(license_text)} |"
        )
    if not lines:
        lines.append(EMPTY_ROW)
    return lines


def replace_table(readme_text: str, rows: list) -> str:
    lines = readme_text.split("\n")
    if lines.count(BEGIN) != 1 or lines.count(END) != 1:
        raise Finding(f"README.md: needs exactly one '{BEGIN}' line and one '{END}' line")
    begin = lines.index(BEGIN)
    end = lines.index(END)
    if end < begin:
        raise Finding("README.md: the end marker comes before the begin marker")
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
    except (OSError, Finding) as error:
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
