<p align="center">
  <img src="media/logo.jpg" alt="Adam">
</p>

<p align="center">
  <a href="https://discord.gg/Wb6z8Wam7p"><img src="https://img.shields.io/discord/1457450179254026250?style=for-the-badge&amp;logo=discord&amp;label=Discord" alt="Discord"></a>
  <a href="https://bsky.app/profile/tinybiggames.com"><img src="https://img.shields.io/badge/Bluesky-tinyBigGAMES-blue?style=for-the-badge&amp;logo=bluesky" alt="Follow on Bluesky"></a>
  <a href="https://www.facebook.com/groups/adamlang"><img src="https://img.shields.io/badge/Facebook-AdamLang-1877F2?style=for-the-badge&amp;logo=facebook&amp;logoColor=white" alt="Join the Facebook group"></a>
</p>

# 📦 AdamLang-Packages

The package index for the [Adam programming language](https://adamlang.org): `index.toml`
lists every package and release that `adam package search` finds and
`adam package add <name>[@<version>]` takes. This repo holds the index only; each package's
files and binaries live in its release zip, made by `adam package export` and hosted here as a
GitHub release `<name>-<version>`.

## ⚙️ How it works

Adam has no central registry it depends on. A project names a dependency by an HTTPS URL to a
zip and the content hash of what is inside it:

```toml
[dependencies.physics]
url = "https://github.com/tinyBigGAMES/AdamLang-Packages/releases/download/physics-1.0.0/physics-1.0.0.zip"
hash = "adam-tree-v1:<64 lowercase hex digits>"
```

🔒 The hash is SHA-256 over the package's files, not the zip's bytes, so a package always means
exactly the same code. The index only saves you typing: `adam package add physics` writes the
same two lines from it.

## 🏷️ Official, endorsed, or any URL

- **Official**: made by the Adam maintainers (tinyBigGAMES). `adam package search` marks it
  `[official]` and lists it first. Each official release zip is also signed with Adam's
  release key: its `.minisig` sits beside the zip on the release.
- **Endorsed**: any other package in the index. Its release was reviewed and checked (below)
  and its zip is hosted here, so it never goes away. Search shows it `by <owner>`.
- **Any URL**: a package does not have to be in the index at all.
  `adam package add <url> --hash <hash>` takes a zip from anywhere; the hash still proves
  its files.

## 📚 Packages

Each name links to its release. All of them are official, made by the Adam maintainers, unless a
list says who made them; a package's license is in its zip and in `index.toml`.

<!-- packages:begin (made by .github/scripts/readme_table.py from index.toml) -->

| Package | What it does | Version |
|---|---|---|
| [Box2D](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/Box2D-1.0.0) | A 2D rigid body physics engine for games | 1.0.0 |
| [cgltf](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/cgltf-1.0.0) | glTF 2.0 loading and writing | 1.0.0 |
| [Emerge](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/Emerge-1.0.0) | A mind for any program that chooses again and again: tell it what it can do and how it went, and it learns what works | 1.0.0 |
| [ENet](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/ENet-1.0.0) | Reliable UDP networking for games | 1.0.0 |
| [flecs](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/flecs-1.0.0) | A fast entity component system | 1.0.0 |
| [GLFW](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/GLFW-1.0.0) | windows, OpenGL and Vulkan contexts, input and monitors | 1.0.0 |
| [LDTK](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/LDTK-1.0.0) | LDtk projects read over System.JSON: worlds, levels, IntGrid, tile, auto-layer and entity layers, fields, tilesets, enums | 1.0.0 |
| [llama](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/llama-1.1.0) | llama.cpp: run GGUF models (text generation, chat, embeddings, decision models) on a Vulkan GPU or the CPU | 1.1.0 |
| [Lua](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/Lua-1.0.0) | A powerful, efficient, lightweight, embeddable scripting language | 1.0.0 |
| [miniaudio](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/miniaudio-1.0.0) | Audio playback and capture, decoding, mixing and effects | 1.0.0 |
| [MojoAL](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/MojoAL-1.0.0) | OpenAL 1.1 3D audio over SDL3 | 1.0.0 |
| [SDL3](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/SDL3-1.0.0) | windows, input, audio, GPU and 2D rendering | 1.0.0 |
| [SDL3_mixer](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/SDL3_mixer-1.0.0) | Sound and music loading, playback and mixing over SDL3 audio | 1.0.0 |
| [SDL_gp](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/SDL_gp-1.0.0) | A fast 2D painter over SDL3's GPU API | 1.0.0 |
| [SQLite](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/SQLite-1.0.0) | A self-contained, serverless, zero-configuration SQL database engine | 1.0.0 |
| [TMX](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/TMX-1.0.0) | Tiled TMX maps read over System.XML: tilesets, tile, object, image and group layers, templates | 1.0.0 |
| [Tweening](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/Tweening-1.0.0) | Back, Elastic and Bounce easing curves and a Tween, built on System.Math | 1.0.0 |
| [zstd](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/zstd-1.1.0) | Zstandard fast lossless compression, multithreaded | 1.1.0 |

<details>
<summary><b>The stb libraries</b> (15 packages)</summary>

| Package | What it does | Version |
|---|---|---|
| [stb_c_lexer](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_c_lexer-1.0.0) | A lexer for C-like languages | 1.0.0 |
| [stb_divide](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_divide-1.0.0) | Integer division and modulus that round the same way on every compiler | 1.0.0 |
| [stb_ds](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_ds-1.0.0) | Typesafe dynamic arrays and hash maps | 1.0.0 |
| [stb_dxt](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_dxt-1.0.0) | A DXT1 / DXT5 (BC1 / BC3) texture block compressor | 1.0.0 |
| [stb_easy_font](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_easy_font-1.0.0) | A small bitmap font drawn as quads into a vertex buffer | 1.0.0 |
| [stb_herringbone_wang_tile](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_herringbone_wang_tile-1.0.0) | Herringbone Wang tile map generation | 1.0.0 |
| [stb_hexwave](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_hexwave-1.0.0) | band-limited audio waveforms | 1.0.0 |
| [stb_image](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_image-1.0.0) | An image loader (JPEG, PNG, TGA, BMP, PSD, GIF, HDR, PIC, PNM) | 1.0.0 |
| [stb_image_write](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_image_write-1.0.0) | An image writer (PNG, BMP, TGA, JPEG, HDR) | 1.0.0 |
| [stb_include](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_include-1.0.1) | #include directive processing for text files | 1.0.1 |
| [stb_leakcheck](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_leakcheck-1.0.0) | Allocation tracking that reports the blocks never freed | 1.0.0 |
| [stb_perlin](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_perlin-1.0.0) | Perlin noise (plain, ridged, fractal, turbulence) | 1.0.0 |
| [stb_rect_pack](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_rect_pack-1.0.0) | Rectangle packing for texture atlases | 1.0.0 |
| [stb_truetype](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_truetype-1.0.0) | TrueType / OpenType font parsing and glyph rasterizing | 1.0.0 |
| [stb_vorbis](https://github.com/tinyBigGAMES/AdamLang-Packages/releases/tag/stb_vorbis-1.0.0) | An Ogg Vorbis audio decoder | 1.0.0 |

</details>

<!-- packages:end -->

## 🚀 Submitting a package

1. **Make it.** `adam init <Name> package --license <license> --id github.com/<you>/<Name>
   --author <you> --description <text>` makes a package folder: `project.toml`, `src/`, a
   test program `tests/<Name>_tests.adam`, a starter example `examples/hello` and `LICENSE`
   (with Adam's own license, `RUNTIME-EXCEPTION.md` beside it). Write the package and its
   tests; `adam build tests/<Name>_tests.adam -r` runs them.
2. **Fill in `project.toml`.** `[package] description` says what it does in one line (with
   `library` and `library_version` when it wraps a library). `minimum_adam_version` names the
   oldest Adam release it works with. `paths` must select everything the zip needs, its tests
   and examples too: the check runs the tests from the zip. Native libraries go in
   `lib/<triple>/` and are named in `[targets.<triple>] libraries`.
3. **Export.** `adam package export` writes `<Name>-<version>.zip`, says its hash and
   prints the `index.toml` entry for your pull request.
4. **Host the zip.** Attach it anywhere with a stable HTTPS URL, for example a release of
   your own GitHub repo.
5. **Open a pull request** that adds the entry to `index.toml`, with `url` set to where you
   host the zip and `owner` set to your GitHub user name. Change nothing else.
6. **The check** runs on Windows and Linux: it fetches your zip the way a user's project
   would (size limits, safe unpack, the hash proven), checks the rules below and that the
   entry matches the zip's `project.toml`, runs `adam check` on every unit, and builds and
   runs your test program from the zip. It does this with every Adam release that meets your
   `minimum_adam_version`: that release itself and the latest. A minimum naming an Adam that
   has no release yet is held until that release ships.
7. **Merge.** Once a maintainer merges it, the zip is copied onto this repo's release
   `<Name>-<version>` and the entry's `url` points there. Same hash, so nothing breaks.
8. **New versions.** Bump `[project] version`, export, host, and open a pull request adding
   only a new `[[package.version]]` under your package. Only its owner (or a maintainer)
   adds versions to a package.

## 🔢 Versions

A package's `version` is its own API's, by [semantic versioning](https://semver.org): MAJOR for
a change that breaks callers, MINOR for an addition, PATCH for a fix. `adam init` starts it at
`1.0.0`. `library_version` records the release of the library it wraps and moves on its own:
wrapping a newer library is not by itself a new MAJOR.

## 🎮 Examples in a package

A package can ship its own examples in `examples/`, beside `tests/`. Each example is a small
project of its own that names the package by path:

```toml
[dependencies.physics]
path = "../.."
```

so it builds against the package's own files. Include `examples` in `paths`; `adam package
export` leaves out each example's build output, `.adam` folder and `project.lock`.

## 🔗 A package that uses another package

Name the dependency once, in its final form: the URL of its published release and its hash,
exactly as any project would. Publish the dependency first; the check fetches it like
everything else, so a dependency that is not published yet fails the check.

## ⏭️ Tests that need a GPU, a window or audio

A test that needs what a machine may lack says so with `when` after its name:

```adam
test "draws a frame" when GPUReady() begin
  ...
end;
```

The check machines may lack them, so such a test is reported `NOT RUN` there with its
condition, and only failed tests fail the check. On your own machine,
run the tests with `-- --all-must-run` and a test not run fails instead.

## 📏 The rules

Every release:

- uses an open-source license that allows redistribution, named in its `project.toml`
  (`license`) and in a `LICENSE` file;
- says what it does in one line (`description`);
- names its units with its own prefix (its `[project]` name), so two packages never clash;
- ships a test program `tests/<name>_tests.adam` with `@unitTestMode on;` inside its zip, its
  test blocks proving the package (its exit code is the number of failed tests);
- holds every library its `[targets.<triple>]` tables name;
- matches its index entry: name, version, description, library, library_version, license
  and minimum_adam_version are what its `project.toml` says.

And the index:

- a published release never changes: its `url`, `hash` and `signature` stay as they are;
- a new package's `owner` is the author of its pull request;
- `owner` and `official` are set only by the maintainers (`.github/MAINTAINERS`), and
  `official` only from a branch of this repo, never a fork;
- a zip stays within the download limits adam sets for every package (`max_zip_mib` and the
  others): the check fetches it with them.

The repo itself (this README, the index, the workflows) is under the Mozilla Public License 2.0.
