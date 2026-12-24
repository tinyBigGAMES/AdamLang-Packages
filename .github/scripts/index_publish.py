# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# index_publish.py, what publish.yml runs once a pull request's index.toml is on main:
#   pending [--root <dir>]
#     prints, as JSON, every release whose url is not yet its zip on this repo's release
#     <name>-<version> (name, version, url, hash, signature, minimum_adam_version): the ones
#     to copy here
#   set <name> <version> [--root <dir>]
#     points that release at its copy here: url = .../releases/download/<name>-<version>/
#     <name>-<version>.zip, and signature (when it has one) = the same with .minisig;
#     index.toml written back whole in its one fixed form (pkgindex.index_text)
# Exit 0 on success, 1 on a finding (printed; nothing written), 2 on a usage mistake.

import argparse
import json
import os
import sys
from pathlib import Path

import pkgindex


def pending(root: Path) -> list:
    """The releases not yet hosted here."""
    _, packages = pkgindex.load((root / "index.toml").read_text(encoding="utf-8"))
    found = []
    for entry in packages:
        for record in entry["version"]:
            if not pkgindex.is_published(entry["name"], record["version"], record["url"]):
                found.append({
                    "name": entry["name"],
                    "version": record["version"],
                    "url": record["url"],
                    "hash": record["hash"],
                    "signature": record.get("signature", ""),
                    "minimum_adam_version": record.get("minimum_adam_version", ""),
                })
    return found


def set_hosted(root: Path, name: str, version: str):
    """The release's url (and signature) pointed at its copy on this repo's release."""
    index_path = root / "index.toml"
    header, packages = pkgindex.load(index_path.read_text(encoding="utf-8"))
    found = pkgindex.releases(packages).get((name, version))
    if found is None:
        raise pkgindex.Finding(f"index.toml lists no {name} {version}")
    record = found[1]
    zip_name = f"{name}-{version}.zip"
    record["url"] = pkgindex.published_url(name, version, zip_name)
    if record.get("signature"):
        record["signature"] = pkgindex.published_url(name, version, zip_name + ".minisig")
    text = pkgindex.index_text(header, packages)
    # the new text is whole before the index is touched
    temp = index_path.with_name(index_path.name + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    os.replace(temp, index_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish the index's releases here.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                        help="the AdamLang-Packages folder (default: this script's repo)")
    verbs = parser.add_subparsers(dest="verb", required=True)
    verbs.add_parser("pending", help="the releases not yet hosted here, as JSON")
    one = verbs.add_parser("set", help="point a release at its copy here")
    one.add_argument("name")
    one.add_argument("version")
    args = parser.parse_args()
    root = Path(args.root)
    try:
        if args.verb == "pending":
            print(json.dumps(pending(root)))
        else:
            set_hosted(root, args.name, args.version)
            print(f"index_publish: {args.name} {args.version} points at its release here")
    except (pkgindex.Finding, OSError) as error:
        print(f"index_publish: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
