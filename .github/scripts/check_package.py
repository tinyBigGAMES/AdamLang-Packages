# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# check_package.py <packages/name>: the repo's own rules for one package, the ones
# adam itself does not check (adam check, the tests and export run in the workflow):
#   - project.toml has [project] name and version and a [package] table with a
#     non-empty license and description (the index, the README table and adam
#     package search show it); the folder is named for the project
#   - a LICENSE file sits beside project.toml
#   - every unit under exports.unit_paths is named with the project's prefix
#     (<name> or <name>.<more>), so two packages never clash
#   - a test program tests/<name>_tests.adam is there, with @unitTestMode on
# Prints one line per finding; exit 1 on any. Also prints the unit files, one per
# line after "UNIT ", and the test program after "TESTS ", for the workflow.

import re
import sys
import tomllib
from pathlib import Path

MODULE = re.compile(r"^\s*module\s+(exe|dll|lib|unit|mem)\s+([A-Za-z_][A-Za-z0-9_.]*)\s*;", re.M)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_package.py <packages/name>")
        return 2
    folder = Path(sys.argv[1])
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

    tests = folder / "tests" / f"{name}_tests.adam"
    if not tests.is_file():
        findings.append(f"{folder}: no test program tests/{name}_tests.adam")
    elif "@unitTestMode on;" not in tests.read_text(encoding="utf-8"):
        findings.append(f"{tests}: no '@unitTestMode on;'")

    for finding in findings:
        print(finding)
    for unit in units:
        print(f"UNIT {unit.as_posix()}")
    print(f"TESTS {tests.as_posix()}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
