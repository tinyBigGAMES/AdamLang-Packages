<p align="center">
  <img src="media/logo.jpg" alt="Adam">
</p>

<p align="center">
  <a href="https://discord.gg/Wb6z8Wam7p"><img src="https://img.shields.io/discord/1457450179254026250?style=for-the-badge&amp;logo=discord&amp;label=Discord" alt="Discord"></a>
  <a href="https://bsky.app/profile/tinybiggames.com"><img src="https://img.shields.io/badge/Bluesky-tinyBigGAMES-blue?style=for-the-badge&amp;logo=bluesky" alt="Follow on Bluesky"></a>
  <a href="https://www.facebook.com/groups/adamlang"><img src="https://img.shields.io/badge/Facebook-AdamLang-1877F2?style=for-the-badge&amp;logo=facebook&amp;logoColor=white" alt="Join the Facebook group"></a>
</p>

# AdamLang-Packages

The package index for the [Adam programming language](https://adamlang.org): `index.toml`
lists every package and release that `adam package search` finds and
`adam package add <name>[@<version>]` takes. This repo holds the index only; each package's
files and binaries live in its release zip, made by `adam package export` and hosted here as a
GitHub release `<name>-<version>`.

## How it works

Adam has no central registry it depends on. A project names a dependency by an HTTPS URL to a
zip and the content hash of what is inside it:

```toml
[dependencies.physics]
url = "https://github.com/tinyBigGAMES/AdamLang-Packages/releases/download/physics-1.0.0/physics-1.0.0.zip"
hash = "adam-tree-v1:<64 lowercase hex digits>"
```

The hash is SHA-256 over the package's files, not the zip's bytes, so a package always means
exactly the same code. The index only saves you typing: `adam package add physics` writes the
same two lines from it.

## Official, endorsed, or any URL

- **Official**: made by the Adam maintainers (tinyBigGAMES). `adam package search` marks it
  `[official]` and lists it first. Each official release zip is also signed with Adam's
  release key: its `.minisig` sits beside the zip on the release.
- **Endorsed**: any other package in the index. Its release was reviewed and checked (below)
  and its zip is hosted here, so it never goes away. Search shows it `by <owner>`.
- **Any URL**: a package does not have to be in the index at all.
  `adam package add <url> --hash <hash>` takes a zip from anywhere; the hash still proves
  its files.

## Packages

The table is made from `index.toml` by `python .github/scripts/readme_table.py`.

<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->
| Package | Version | Wraps | What it does | Owner | License |
|---|---|---|---|---|---|
| SDL3 | 0.1.0 | SDL3 3.4.22 | SDL3 bindings: windows, input, audio, GPU and 2D rendering, linked statically | [tinyBigGAMES](https://github.com/tinyBigGAMES) (official) | MPL-2.0 WITH AdditionRef-Adam-Runtime-Exception |
| Tweening | 0.1.1 | - | Back, Elastic and Bounce easing curves and a Tween, built on System.Math | [tinyBigGAMES](https://github.com/tinyBigGAMES) (official) | MPL-2.0 WITH AdditionRef-Adam-Runtime-Exception |
| zstd | 1.0.0 | zstd 1.6.0 | zstd bindings: Zstandard fast lossless compression, multithreaded, linked statically | [tinyBigGAMES](https://github.com/tinyBigGAMES) (official) | MPL-2.0 WITH AdditionRef-Adam-Runtime-Exception |
<!-- packages:end -->

## Submitting a package

1. **Make it.** `adam init <Name> package --license <license> --id github.com/<you>/<Name>
   --author <you> --description <text>` makes a package folder: `project.toml`, `src/`, a
   test program `tests/<Name>_tests.adam` and `LICENSE`. Write the package and its tests;
   `adam build tests/<Name>_tests.adam -r` runs them.
2. **Fill in `project.toml`.** `[package] description` says what it does in one line (with
   `library` and `library_version` when it wraps a library). `paths` must select everything
   the zip needs, its tests too: the check runs them from the zip. Native libraries go in
   `lib/<triple>/` and are named in `[targets.<triple>] libraries`.
3. **Export.** `adam package export` writes `<Name>-<version>.zip` and says its hash; from
   adam 0.4.0 on it also prints the `index.toml` entry for your pull request.
4. **Host the zip.** Attach it anywhere with a stable HTTPS URL, for example a release of
   your own GitHub repo.
5. **Open a pull request** that adds the entry to `index.toml`, with `url` set to where you
   host the zip and `owner` set to your GitHub user name. Change nothing else.
6. **The check** runs on Windows and Linux with the official Adam release: it fetches your
   zip the way a user's project would (size limits, safe unpack, the hash proven), checks
   the rules below and that the entry matches the zip's `project.toml`, runs `adam check`
   on every unit, and builds and runs your test program from the zip.
7. **Merge.** Once a maintainer merges it, the zip is copied onto this repo's release
   `<Name>-<version>` and the entry's `url` points there. Same hash, so nothing breaks.
8. **New versions.** Bump `[project] version`, export, host, and open a pull request adding
   only a new `[[package.version]]` under your package. Only its owner (or a maintainer)
   adds versions to a package.

## The rules

Every release:

- uses an open-source license that allows redistribution, named in its `project.toml`
  (`license`) and in a `LICENSE` file;
- says what it does in one line (`description`);
- names its units with its own prefix (its `[project]` name), so two packages never clash;
- ships a test program `tests/<name>_tests.adam` with `@unitTestMode on;` inside its zip, its
  test blocks proving the package (its exit code is the number of failed tests);
- holds every library its `[targets.<triple>]` tables name;
- matches its index entry: name, version, description, library, library_version and license
  are what its `project.toml` says.

And the index:

- a published release never changes: its `url`, `hash` and `signature` stay as they are;
- a new package's `owner` is the author of its pull request;
- `owner` and `official` are set only by the maintainers (`.github/MAINTAINERS`), and
  `official` only from a branch of this repo, never a fork;
- a zip stays within the download limits adam sets for every package (`max_zip_mib` and the
  others): the check fetches it with them.

The repo itself (this README, the index, the workflows) is under the Mozilla Public License 2.0.
