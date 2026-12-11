# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# index_add.py <project.toml> <url> <hash> [--root <dir>]: adds one release to
# index.toml, as the release workflow does once the release zip is attached.
# The release is the package that project.toml describes ([project] name and
# version, [package] description, library and library_version): its
# [[package]] entry is made when the index has none (else its description and
# library are set to this release's), and a [[package.version]] with version,
# library_version (when the package wraps a library), url and hash is added.
# A version already in the index is refused (a published release never
# changes). index.toml is written back whole in one fixed form: its header
# comment and `format = 1`, then the packages sorted by name, each one's
# releases in the order they were added. Exit 0 on success, 1 on a finding
# (printed; nothing written), 2 on a usage mistake.

import argparse
import json
import os
import re
import sys
import tomllib
from pathlib import Path

SEMVER = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
HASH = re.compile(r"^adam-tree-v1:[0-9a-f]{64}$")
FORMAT_LINE = "format = 1"


class Finding(Exception):
    """A reason the release cannot be added."""


def quote(text: str) -> str:
    """A TOML basic string: JSON's string form is one (\" \\ and control bytes escaped)."""
    return json.dumps(text, ensure_ascii=False)


def text_of(table: dict, key: str, where: str, required: bool) -> str:
    """The string at table[key] ("" when absent and not required)."""
    value = table.get(key)
    if value is None:
        if required:
            raise Finding(f"{where} has no {key}")
        return ""
    if not isinstance(value, str) or not value.strip():
        raise Finding(f"{where}: {key} must be a non-empty string")
    return value


def read_release(manifest_path: Path, url: str, hash_text: str) -> dict:
    """The release project.toml describes, its url and hash checked."""
    try:
        manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise Finding(f"{manifest_path}: cannot be read: {error}")
    project = manifest.get("project", {})
    package = manifest.get("package", {})
    if not isinstance(project, dict) or not isinstance(package, dict):
        raise Finding(f"{manifest_path}: [project] and [package] must be tables")
    name = text_of(project, "name", f"{manifest_path} [project]", True)
    version = text_of(project, "version", f"{manifest_path} [project]", True)
    if not NAME.match(name):
        raise Finding(f"{manifest_path}: name '{name}' is no package name")
    if not SEMVER.match(version):
        raise Finding(f"{manifest_path}: version '{version}' is not SemVer 2.0.0")
    release = {
        "name": name,
        "description": text_of(package, "description", f"{manifest_path} [package]", True),
        "library": text_of(package, "library", f"{manifest_path} [package]", False),
        "version": version,
        "library_version": text_of(package, "library_version", f"{manifest_path} [package]", False),
        "url": url,
        "hash": hash_text,
    }
    if release["library_version"] and not release["library"]:
        raise Finding(f"{manifest_path}: [package] library_version needs library")
    if not url.startswith("https://"):
        raise Finding(f"url '{url}' must start with https://")
    if not HASH.match(hash_text):
        raise Finding(f"hash '{hash_text}' must be adam-tree-v1: and 64 lowercase hex digits")
    return release


def split_index(text: str):
    """index.toml's header (every line up to and including `format = 1`) and its packages."""
    lines = text.splitlines()
    if FORMAT_LINE not in lines:
        raise Finding(f"index.toml has no '{FORMAT_LINE}' line")
    header = lines[: lines.index(FORMAT_LINE) + 1]
    try:
        index = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise Finding(f"index.toml: cannot be read: {error}")
    packages = index.get("package", [])
    if not isinstance(packages, list):
        raise Finding("index.toml: package must be an array of tables")
    return header, packages


def add(packages: list, release: dict) -> list:
    """The packages with the release added (a new entry, or the one of its name updated)."""
    entry = None
    for candidate in packages:
        if candidate.get("name") == release["name"]:
            entry = candidate
    if entry is None:
        entry = {"name": release["name"], "version": []}
        packages.append(entry)
    for known in entry.get("version", []):
        if known.get("version") == release["version"]:
            raise Finding(f"index.toml already lists {release['name']} {release['version']}: "
                          "a published release never changes")
    # the newest release's texts describe the package
    entry["description"] = release["description"]
    entry["library"] = release["library"]
    record = {"version": release["version"]}
    if release["library_version"]:
        record["library_version"] = release["library_version"]
    record["url"] = release["url"]
    record["hash"] = release["hash"]
    entry.setdefault("version", []).append(record)
    return sorted(packages, key=lambda item: (str(item.get("name", "")).lower(), str(item.get("name", ""))))


def index_text(header: list, packages: list) -> str:
    """index.toml in its one fixed form."""
    lines = list(header)
    for entry in packages:
        lines += ["", "[[package]]", f"name = {quote(entry['name'])}"]
        if entry.get("description"):
            lines.append(f"description = {quote(entry['description'])}")
        if entry.get("library"):
            lines.append(f"library = {quote(entry['library'])}")
        for record in entry.get("version", []):
            lines += ["", "[[package.version]]", f"version = {quote(record['version'])}"]
            if record.get("library_version"):
                lines.append(f"library_version = {quote(record['library_version'])}")
            lines.append(f"url = {quote(record['url'])}")
            lines.append(f"hash = {quote(record['hash'])}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Add one package release to index.toml.")
    parser.add_argument("manifest", help="the released package's project.toml")
    parser.add_argument("url", help="the release zip's https url")
    parser.add_argument("hash", help="the hash adam package export printed")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                        help="the AdamLang-Packages folder (default: this script's repo)")
    args = parser.parse_args()
    index_path = Path(args.root) / "index.toml"
    try:
        release = read_release(Path(args.manifest), args.url, args.hash)
        header, packages = split_index(index_path.read_text(encoding="utf-8"))
        text = index_text(header, add(packages, release))
        # the new text is whole before the index is touched
        temp = index_path.with_name(index_path.name + ".tmp")
        with open(temp, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(temp, index_path)
    except (Finding, OSError) as error:
        print(f"index_add: {error}")
        return 1
    print(f"index_add: {release['name']} {release['version']} added to {index_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
