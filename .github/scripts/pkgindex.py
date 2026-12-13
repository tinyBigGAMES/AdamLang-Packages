# Adam(tm) Programming Language - AdamLang-Packages
# Copyright (c) 2026-present tinyBigGAMES(tm) LLC. All Rights Reserved.
# SPDX-License-Identifier: MPL-2.0
# ---
# pkgindex.py: index.toml read, checked and written, shared by the scripts beside it
# (index_check.py, index_publish.py, readme_table.py), so they hold one copy of its rules.
#
# index.toml (format = 1): one [[package]] per package, one [[package.version]] per release.
#   [[package]]          name (letters, digits, _; not starting with a digit), description,
#                        owner (the GitHub user or organization who publishes it), license
#                        (as its project.toml names it), library (the library it wraps,
#                        optional), official (true: made by the maintainers; absent: endorsed)
#   [[package.version]]  version (SemVer 2.0.0), minimum_adam_version (SemVer: the oldest adam
#                        the release needs; required on a new release by index_check.py,
#                        absent on releases published before it), library_version (optional,
#                        only with library),
#                        url (https, the release zip), hash (adam-tree-v1, as adam package
#                        export printed it), signature (optional https url of the zip's
#                        .minisig; every official release added since the index-only repo has one)
# Any other key is a finding (a typo must not pass). load() checks every rule and returns
# the header lines (up to `format = 1`) and the packages; index_text() writes the one fixed
# form: the header, then the packages sorted by name, each release in its listed order.
# fits() and adam_versions() say which Adam releases a release is tested with (check.yml).

import json
import re
import tomllib

FORMAT_LINE = "format = 1"
SEMVER = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
HASH = re.compile(r"^adam-tree-v1:[0-9a-f]{64}$")
# A GitHub user or organization name: 1 to 39 letters, digits and single hyphens, not at an end
OWNER = re.compile(r"^(?=.{1,39}$)[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$")
# Where a published release lives: a release <name>-<version> of this repo
REPO = "tinyBigGAMES/AdamLang-Packages"
RELEASE_DOWNLOAD = f"https://github.com/{REPO}/releases/download/"

PACKAGE_KEYS = ("name", "description", "owner", "license", "library", "official", "version")
VERSION_KEYS = ("version", "minimum_adam_version", "library_version", "url", "signature", "hash")


class Finding(Exception):
    """A rule index.toml breaks."""


def quote(text: str) -> str:
    """A TOML basic string: JSON's string form is one (\" \\ and control bytes escaped)."""
    return json.dumps(text, ensure_ascii=False)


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


def is_pre(version_text: str) -> bool:
    """True for a pre-release (a version with a pre-release part)."""
    return semver_key(version_text)[3] != (1,)


def headline(entry: dict) -> dict:
    """The release a name alone takes: the newest full one; with pre-releases only, the newest."""
    versions = entry["version"]
    full = [record for record in versions if not is_pre(record["version"])]
    return max(full or versions, key=lambda record: semver_key(record["version"]))


def fits(minimum: str, adam_version: str) -> bool:
    """True when an adam of adam_version meets a release's minimum_adam_version ("": any adam)."""
    return not minimum or semver_key(minimum) <= semver_key(adam_version)


def adam_versions(added: list, latest: str) -> list:
    """The Adam releases added releases are tested with: each one's minimum_adam_version and
    the latest release, oldest first, each once."""
    wanted = {record["minimum_adam_version"] for record in added
              if record.get("minimum_adam_version")}
    wanted.add(latest)
    return sorted(wanted, key=semver_key)


def published_url(name: str, version: str, file_name: str) -> str:
    """The url a file of release <name>-<version> has once it is published here."""
    return f"{RELEASE_DOWNLOAD}{name}-{version}/{file_name}"


def is_published(name: str, version: str, url: str) -> bool:
    """True when url is the zip on this repo's release <name>-<version>."""
    return url == published_url(name, version, f"{name}-{version}.zip")


def _text(table: dict, key: str, where: str, required: bool) -> str:
    value = table.get(key)
    if value is None:
        if required:
            raise Finding(f"{where}: no {key}")
        return ""
    if not isinstance(value, str) or not value.strip():
        raise Finding(f"{where}: {key} must be a non-empty string")
    return value


def _unknown(table: dict, known: tuple, where: str):
    for key in table:
        if key not in known:
            raise Finding(f"{where}: unknown key '{key}' (known: {', '.join(known)})")


def load(text: str, where: str = "index.toml"):
    """index.toml's header lines and its packages, every rule checked (Finding on the first broken)."""
    lines = text.splitlines()
    if FORMAT_LINE not in lines:
        raise Finding(f"{where}: no '{FORMAT_LINE}' line")
    header = lines[: lines.index(FORMAT_LINE) + 1]
    try:
        index = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise Finding(f"{where}: cannot be read: {error}")
    _unknown(index, ("format", "package"), where)
    if index.get("format") != 1:
        raise Finding(f"{where}: format must be 1")
    packages = index.get("package", [])
    if not isinstance(packages, list):
        raise Finding(f"{where}: package must be an array of tables ([[package]])")
    names = set()
    for entry in packages:
        name = str(entry.get("name", ""))
        at = f"{where}: package '{name}'"
        if not NAME.match(name):
            raise Finding(f"{where}: a [[package]] has no valid name ('{name}')")
        if name.lower() in names:
            raise Finding(f"{at} is listed twice")
        names.add(name.lower())
        _unknown(entry, PACKAGE_KEYS, at)
        _text(entry, "description", at, True)
        if not OWNER.match(_text(entry, "owner", at, True)):
            raise Finding(f"{at}: owner '{entry['owner']}' is no GitHub user or organization name")
        _text(entry, "license", at, True)
        library = _text(entry, "library", at, False)
        if not isinstance(entry.get("official", False), bool):
            raise Finding(f"{at}: official must be true or false")
        versions = entry.get("version", [])
        if not isinstance(versions, list) or not versions:
            raise Finding(f"{at}: no [[package.version]]")
        seen = set()
        for record in versions:
            version = str(record.get("version", ""))
            vat = f"{at} version '{version}'"
            if not SEMVER.match(version):
                raise Finding(f"{vat}: not SemVer 2.0.0")
            if version in seen:
                raise Finding(f"{vat}: listed twice")
            seen.add(version)
            _unknown(record, VERSION_KEYS, vat)
            minimum = _text(record, "minimum_adam_version", vat, False)
            if minimum and not SEMVER.match(minimum):
                raise Finding(f"{vat}: minimum_adam_version '{minimum}' is not SemVer 2.0.0")
            if _text(record, "library_version", vat, False) and not library:
                raise Finding(f"{vat}: library_version needs the package's library")
            if not _text(record, "url", vat, True).startswith("https://"):
                raise Finding(f"{vat}: url must start with https://")
            signature = _text(record, "signature", vat, False)
            if signature and not signature.startswith("https://"):
                raise Finding(f"{vat}: signature must start with https://")
            if not HASH.match(_text(record, "hash", vat, True)):
                raise Finding(f"{vat}: hash must be adam-tree-v1: and 64 lowercase hex digits")
    return header, packages


def releases(packages: list) -> dict:
    """Every release by (name, version): (its package, its record)."""
    found = {}
    for entry in packages:
        for record in entry["version"]:
            found[(entry["name"], record["version"])] = (entry, record)
    return found


def index_text(header: list, packages: list) -> str:
    """index.toml in its one fixed form."""
    lines = list(header)
    for entry in sorted(packages, key=lambda item: (item["name"].lower(), item["name"])):
        lines += ["", "[[package]]", f"name = {quote(entry['name'])}"]
        lines.append(f"description = {quote(entry['description'])}")
        lines.append(f"owner = {quote(entry['owner'])}")
        lines.append(f"license = {quote(entry['license'])}")
        if entry.get("library"):
            lines.append(f"library = {quote(entry['library'])}")
        if entry.get("official", False):
            lines.append("official = true")
        for record in entry["version"]:
            lines += ["", "[[package.version]]", f"version = {quote(record['version'])}"]
            if record.get("minimum_adam_version"):
                lines.append(f"minimum_adam_version = {quote(record['minimum_adam_version'])}")
            if record.get("library_version"):
                lines.append(f"library_version = {quote(record['library_version'])}")
            lines.append(f"url = {quote(record['url'])}")
            if record.get("signature"):
                lines.append(f"signature = {quote(record['signature'])}")
            lines.append(f"hash = {quote(record['hash'])}")
    return "\n".join(lines) + "\n"
