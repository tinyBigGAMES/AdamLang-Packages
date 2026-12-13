# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# index_check.py --base <index.toml> --head <index.toml> --author <login> --fork <true|false>
#   --maintainers <file> --changed <file> [--matrix <file>]
# What a pull request may change in index.toml, and who may change it (check.yml runs it
# before any zip is fetched). The base is main's index; the maintainers file is main's too, so
# a pull request can never add its own author to it.
#   - the head index keeps every rule (pkgindex.py)
#   - only a maintainer may change files other than index.toml
#   - a published release never changes or goes: every base release is in the head with the
#     same url, signature, minimum_adam_version, library_version and hash (a maintainer may
#     remove a release or a package: a takedown)
#   - a new package's owner is the pull request's author (a maintainer may add any)
#   - owner and official are changed only by a maintainer; setting official = true, or adding
#     a release to an official package, only from a maintainer's branch of this repo (never a
#     fork): official is set by the maintainers
#   - a new release of a listed package, and a change to its description, library or
#     license, come from its owner or a maintainer
#   - an official package's new release carries a signature (minisign, Adam's release key)
#   - every new release names the oldest adam it needs (minimum_adam_version)
# --matrix writes the added releases as JSON (name, version, minimum_adam_version, url, hash,
# signature, description, library, library_version, license, official) for the zip check. Exit 0 when all hold, 1 on a
# finding (each printed), 2 on a usage mistake.

import argparse
import json
import sys
from pathlib import Path

import pkgindex


def read_maintainers(path: Path) -> set:
    """The maintainers' GitHub logins, case folded (one per line; # starts a comment)."""
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            names.add(line.lower())
    return names


def check(base_text: str, head_text: str, author: str, fork: bool, maintainers: set,
          changed: list):
    """The findings, and the releases the head adds."""
    findings = []
    try:
        _, base = pkgindex.load(base_text, "main's index.toml")
    except pkgindex.Finding as error:
        # main's own index broken: nothing can be judged against it
        return [f"{error}"], []
    try:
        _, head = pkgindex.load(head_text, "index.toml")
    except pkgindex.Finding as error:
        return [f"{error}"], []

    login = author.lower()
    maintainer = login in maintainers
    for path in changed:
        if path != "index.toml" and not maintainer:
            findings.append(f"{path}: only a maintainer changes files other than index.toml")

    base_releases = pkgindex.releases(base)
    head_releases = pkgindex.releases(head)
    for key, (_, record) in base_releases.items():
        if key not in head_releases:
            if not maintainer:
                findings.append(f"{key[0]} {key[1]} is published: it is never removed "
                                "(a maintainer takes one down)")
            continue
        new = head_releases[key][1]
        for field in ("url", "signature", "minimum_adam_version", "library_version", "hash"):
            if record.get(field, "") != new.get(field, ""):
                findings.append(f"{key[0]} {key[1]} is published: its {field} never changes")

    base_by_name = {entry["name"]: entry for entry in base}
    added = []
    for entry in head:
        name = entry["name"]
        owner = entry["owner"]
        official = entry.get("official", False)
        old = base_by_name.get(name)
        if old is None:
            if owner.lower() != login and not maintainer:
                findings.append(f"{name}: a new package's owner is the pull request's author "
                                f"('{author}'), not '{owner}'")
        else:
            if owner != old["owner"] and not maintainer:
                findings.append(f"{name}: only a maintainer changes a package's owner")
            if official != old.get("official", False) and not maintainer:
                findings.append(f"{name}: only a maintainer changes official")
            for field in ("description", "library", "license"):
                if entry.get(field, "") != old.get(field, "") and \
                        old["owner"].lower() != login and not maintainer:
                    findings.append(f"{name}: only its owner ('{old['owner']}') or a maintainer "
                                    f"changes its {field}")
        new_releases = [record for record in entry["version"]
                        if (name, record["version"]) not in base_releases]
        newly_official = official and (old is None or not old.get("official", False))
        # Setting official, or adding a release to an official package, is the maintainers'
        # own work, from a branch of this repo; an official package nobody touched is no case
        if (newly_official or (official and new_releases)) and (fork or not maintainer):
            findings.append(f"{name}: official = true comes only from a maintainer's branch "
                            "of this repo (official is set by the maintainers)")
        for record in new_releases:
            if old is not None and old["owner"].lower() != login and not maintainer:
                findings.append(f"{name} {record['version']}: a new release of a listed package "
                                f"comes from its owner ('{old['owner']}') or a maintainer")
            if not record.get("minimum_adam_version"):
                findings.append(f"{name} {record['version']}: a new release names the oldest adam "
                                "it needs (minimum_adam_version; adam package export prints it)")
            if official and not record.get("signature"):
                findings.append(f"{name} {record['version']}: an official release carries a "
                                "signature (the zip's .minisig, signed with Adam's release key)")
            added.append({
                "name": name,
                "version": record["version"],
                "minimum_adam_version": record.get("minimum_adam_version", ""),
                "url": record["url"],
                "hash": record["hash"],
                "signature": record.get("signature", ""),
                "description": entry["description"],
                "library": entry.get("library", ""),
                "library_version": record.get("library_version", ""),
                "license": entry["license"],
                "official": official,
            })
    return findings, added


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a pull request's change to index.toml.")
    parser.add_argument("--base", required=True, help="main's index.toml")
    parser.add_argument("--head", required=True, help="the pull request's index.toml")
    parser.add_argument("--author", required=True, help="the pull request's author (GitHub login)")
    parser.add_argument("--fork", required=True, choices=("true", "false"),
                        help="true when the pull request comes from a fork")
    parser.add_argument("--maintainers", required=True, help="main's .github/MAINTAINERS")
    parser.add_argument("--changed", required=True, help="the files it changes, one per line")
    parser.add_argument("--matrix", help="write the added releases here as JSON")
    args = parser.parse_args()
    try:
        base_text = Path(args.base).read_text(encoding="utf-8")
        head_text = Path(args.head).read_text(encoding="utf-8")
        maintainers = read_maintainers(Path(args.maintainers))
        changed = [line.strip() for line in
                   Path(args.changed).read_text(encoding="utf-8").splitlines() if line.strip()]
    except OSError as error:
        print(f"index_check: {error}")
        return 2
    findings, added = check(base_text, head_text, args.author, args.fork == "true",
                            maintainers, changed)
    for finding in findings:
        print(f"::error::{finding}")
    if findings:
        return 1
    if args.matrix:
        Path(args.matrix).write_text(json.dumps(added), encoding="utf-8")
    if added:
        for release in added:
            print(f"index_check: adds {release['name']} {release['version']}")
    else:
        print("index_check: no release added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
