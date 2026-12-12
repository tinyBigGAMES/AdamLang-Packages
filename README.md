# AdamLang-Packages

Community packages for the [Adam programming language](https://adamlang.org): each one an
`adam package export` zip on its own release, pinned by URL and content hash. Contributions welcome.

> Adam's package manager is in development. This repo is where its packages will live; the first
> ones arrive with it.

## How it works

Adam has no central registry. A project names a dependency by an HTTPS URL to a zip and the
content hash of what is inside it:

```toml
[dependencies.physics]
url = "https://github.com/tinyBigGAMES/AdamLang-Packages/releases/download/physics-1.0.0/physics-1.0.0.zip"
hash = "adam-tree-v1:<64 lowercase hex digits>"
```

The hash is SHA-256 over the package's files, not the zip's bytes, so a package always means
exactly the same code.

## Layout

- `packages/<name>/` holds one package: its `project.toml` (with a `[package]` table), its
  sources and its `LICENSE`.
- Each release of a package is a zip made by `adam package export`, attached to a GitHub
  release tagged `<name>-<version>`.

## Packages

`index.toml` lists every package and release, each added by the release workflow (never by
hand); `adam package search <text>` reads it, and `adam package add <name>[@<version>]` takes a
release's url and hash from it. The table below is
made from it by `python .github/scripts/readme_table.py` (each package's newest release and the
license its `project.toml` names); a pull request whose table differs fails its check.

<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->
| Package | Version | Wraps | What it does | License |
|---|---|---|---|---|
| [Tweening](packages/Tweening/) | 0.1.0 | - | Back, Elastic and Bounce easing curves and a Tween, built on System.Math | MPL-2.0 WITH AdditionRef-Adam-Runtime-Exception |
<!-- packages:end -->

## Contributing

Add a package by pull request into `packages/<name>/`. Every package:

- uses an open-source license that allows redistribution, named in its `project.toml`
  (`license`) and in a `LICENSE` file in its folder;
- says what it does in one line, `description` in its `[package]` table (with `library` and
  `library_version` when it wraps a library): the index, the table above and
  `adam package search` show it;
- names its units with its own prefix (its `[project]` name), so two packages never clash.
- ships a test program `tests/<name>_tests.adam` with `@unitTestMode on;`, its test blocks
  proving the package (its exit code is the number of failed tests).

Every pull request is checked on Windows and Linux with the official Adam release (its sha256 and
minisign signature checked first): the rules above, `adam check` of every unit, the test program
built and run, and two exports that must give the same hash. A maintainer then tags
`<name>-<version>`, and the release workflow exports the zip and attaches it to that release,
with the url and hash a dependency pins, then adds the release to `index.toml` and the table
above on `main`. A published zip is never replaced.

The repo itself (this README, the index) is under the Mozilla Public License 2.0.
