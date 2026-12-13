# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# check_package.py <folder> [--entry <json>]: the repo's own rules for one package, unpacked
# from its release zip (check.yml), the ones adam itself does not check (adam check, the
# tests and the download's hash run in the workflow):
#   - project.toml has [project] name and version and a [package] table with a non-empty
#     license and description (the index, the README table and adam package search show
#     them); the folder is named for the project
#   - a LICENSE file sits beside project.toml
#   - every unit under exports.unit_paths is named with the project's prefix (<name> or
#     <name>.<more>), so two packages never clash
#   - a test program tests/<name>_tests.adam is there with @unitTestMode on, and
#     package.paths selects it: the zip ships its tests, so the check runs what users get
#   - every library a [targets.<triple>] table names is there, and package.paths selects it
#   - --entry (the index entry, as index_check.py's matrix gives it): name, version,
#     description, library, library_version, license and minimum_adam_version are the ones
#     project.toml says
# Prints one line per finding; exit 1 on any. Also prints the unit files, one per line after
# "UNIT ", and the test program after "TESTS ", for the workflow.

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

MODULE = re.compile(r"^\s*module\s+(exe|dll|lib|unit|mem)\s+([A-Za-z_][A-Za-z0-9_.]*)\s*;", re.M)


def selected(paths: list, relative: str) -> bool:
    """True when package.paths selects the file at relative (an entry naming it or a folder above it)."""
    for entry in paths:
        entry = str(entry).strip("/")
        if relative == entry or relative.startswith(entry + "/"):
            return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="The repo's rules for one unpacked package.")
    parser.add_argument("folder", help="the package's folder (its project.toml inside)")
    parser.add_argument("--entry", help="its index entry as JSON, compared with project.toml")
    args = parser.parse_args()
    folder = Path(args.folder)
    findings = []
    manifest_path = folder / "project.toml"
    try:
        manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        print(f"{manifest_path}: cannot be read: {error}")
        return 1

    project = manifest.get("project", {})
    package = manifest.get("package")
    name = project.get("name", "")
    if not name:
        findings.append(f"{manifest_path}: [project] has no name")
    if not project.get("version"):
        findings.append(f"{manifest_path}: [project] has no version")
    if not isinstance(package, dict):
        findings.append(f"{manifest_path}: no [package] table")
        package = {}
    if not str(package.get("license", "")).strip():
        findings.append(f"{manifest_path}: [package] has no license")
    if not str(package.get("description", "")).strip():
        findings.append(f"{manifest_path}: [package] has no description")
    if name and folder.name != name:
        findings.append(f"{folder}: the folder is not named for the project '{name}'")
    if not (folder / "LICENSE").is_file():
        findings.append(f"{folder}: no LICENSE file")
    paths = package.get("paths", [])

    unit_paths = manifest.get("exports", {}).get("unit_paths", [])
    units = []
    for unit_path in unit_paths:
        for source in sorted((folder / unit_path).rglob("*.adam")):
            units.append(source)
            match = MODULE.search(source.read_text(encoding="utf-8"))
            if match is None:
                findings.append(f"{source}: no module line")
                continue
            module_name = match.group(2)
            if name and module_name != name and not module_name.startswith(name + "."):
                findings.append(f"{source}: unit '{module_name}' is not named with the prefix '{name}'")

    tests_relative = f"tests/{name}_tests.adam"
    tests = folder / tests_relative
    if not tests.is_file():
        findings.append(f"{folder}: no test program {tests_relative}")
    elif "@unitTestMode on;" not in tests.read_text(encoding="utf-8"):
        findings.append(f"{tests}: no '@unitTestMode on;'")
    if not selected(paths, tests_relative):
        findings.append(f"{manifest_path}: package.paths does not select {tests_relative}: "
                        "a package's zip ships its tests")

    for triple, target in sorted(manifest.get("targets", {}).items()):
        for library in target.get("libraries", []):
            relative = str(library).replace("\\", "/").strip("/")
            if not (folder / relative).is_file():
                findings.append(f"{manifest_path}: [targets.{triple}] names {relative}, "
                                "which the package does not hold")
            elif not selected(paths, relative):
                findings.append(f"{manifest_path}: package.paths does not select {relative} "
                                f"([targets.{triple}] links it)")

    if args.entry:
        entry = json.loads(args.entry)
        said = {
            "name": name,
            "version": str(project.get("version", "")),
            "description": str(package.get("description", "")),
            "library": str(package.get("library", "")),
            "library_version": str(package.get("library_version", "")),
            "license": str(package.get("license", "")),
            "minimum_adam_version": str(package.get("minimum_adam_version", "")),
        }
        for field, value in said.items():
            if entry.get(field, "") != value:
                findings.append(f"index entry: {field} is '{entry.get(field, '')}', the zip's "
                                f"project.toml says '{value}'")

    for finding in findings:
        print(finding)
    for unit in units:
        print(f"UNIT {unit.as_posix()}")
    print(f"TESTS {tests.as_posix()}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
