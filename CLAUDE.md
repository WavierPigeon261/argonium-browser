# Argonium Browser — project reference

Fork of **ungoogled-chromium-windows** (upstream tracks Chromium 156.0.8078.x as of Nov 2026),
rebranded as **Argonium**. Windows only. Upstream merges come in as `Update to <ver> (#NNN)` commits;
Argonium's own work is everything from commit `1d26710` (Oct 2026) onward.

## Context-saving rules
- **Never read** `domain_substitution.list` or `pruning.list` (~1.1 MB each, generated upstream data). Use `grep` if needed.
- `ungoogled-chromium/` is a git submodule (often uninitialized in worktrees). It holds the *upstream* patches,
  `flags.gn`, `domain_regex.list`, `downloads.ini`. Don't browse it unless a task needs upstream patch context.
- The 27 `windows-*.patch` files that are **not** listed under "Argonium patches" below are upstream build fixes — ignore them unless a build breaks in that area.
- `build/` (source tree + download cache) is gitignored and huge; only exists after a local build.

## Layout
| Path | What |
|---|---|
| `build.py` | Full build: download → prune → unpack → stage extensions → apply patches → domain substitution → branding → gn → ninja (`chrome`, `chromedriver`, `mini_installer`). |
| `package.py` | Zips build output via `FILES.cfg`; Argonium adds the 5 bundled extension files and fails if any is missing. |
| `patches/series` | Order of Windows patches (applied after upstream `ungoogled-chromium/patches`). Argonium patches are grouped at the end. |
| `patches/ungoogled-chromium/windows/` | All Windows patches (flat folder, upstream + Argonium). |
| `assets/branding/` | Argonium application/document/PDF icons, `icons/vector/Argonium.svg`, raster logo exports, `fonts/Poppins-Bold.ttf` + `OFL.txt`. |
| `assets/extensions/downloads.ini` | Pinned CRX downloads (version/url/sha256 — update together). `README.md` explains extension design. |
| `flags.windows.gn` | GN args appended to upstream `flags.gn`. |
| `downloads.ini` | Windows toolchain/source downloads (upstream). |
| `revision.txt` | Windows-repo revision number for version tag (`devutils/print_tag_version.sh`). |
| `.github/workflows/` | CI: `reusable-build.yml` + per-arch wrappers, `publish-release.yml`. |
| `devutils/` | `set_quilt_vars.sh` (quilt env for refreshing patches), `check_patch_files.sh`. |

## Argonium customizations (what lives where)

### 1. Branding — `windows-argonium-branding.patch`
- `chrome/app/theme/chromium/BRANDING`: PRODUCT_* names → "Argonium".
- `chrome/app/chromium_strings.grd`: `IDS_PRODUCT_NAME` / `IDS_SHORT_PRODUCT_NAME`.
- `chrome/install_static/chromium_install_modes.h`: product path, app name/ID,
  file associations, URL scheme, and Active Setup identity use Argonium values
  for a separate Windows install/profile.
- Plus `build.py::_apply_custom_branding()` (runs **after** patches, not a patch):
  - copies Argonium application/document/PDF icons into Chromium resources
  - copies Poppins font + license into `chrome/browser/resources/new_tab_page/` (as `Poppins-Bold.ttf`, `Poppins-OFL.txt`)
  - replaces product-facing Chromium strings in `chrome/app/generated_resources.grd`,
    while preserving upstream authorship and domain attribution

### 2. New Tab Page wordmark — `windows-argonium-new-tab.patch`
- Replaces the Google logo with an Argonium text wordmark in Poppins Bold.
- Files: `new_tab_page/BUILD.gn` (adds font + license to `static_files`), `ui/webui/resources/tools/build_webui.gni`
  (adds `*.ttf` to `non_preprocessed_files_filter` so the binary font isn't mangled), `new_tab_page/logo.html`, `logo.css` (`#logo` styles),
  `shared_vars.css` (`@font-face` — must be document-level; Chromium ignores `@font-face` inside Lit shadow roots).
- New Tab defaults to DuckDuckGo. Legacy `spectre.ntp.*` shortcut and search settings
  are copied to the Argonium storage keys when first read.
- Depends on `build.py` having copied the font in (patch only references it).

### 3. Bundled extensions + Web Store — `windows-argonium-bundled-extensions.patch`
- **uBlock Origin** (GitHub-signed, ID `fkgkibajhfbepljeaefdnfnegdcjomkh`) → `<out>/extensions/`, normal external pref ext (removable).
- **Chromium Web Store** (ID `ocaahdebbfolfmndjeplogmgcagdmblk`) → `<out>/extensions/required/`, loaded as
  `kExternalComponent` (not removable).
- Touches:
  - `chrome/browser/extensions/default_extensions/BUILD.gn` — copy targets + `group("default_extensions")`; adds the two `<id>.json` external manifests (CRX filename + version — **keep in sync with `assets/extensions/downloads.ini`**).
  - `chrome/installer/mini_installer/chrome.release` — ships `Extensions\required\`.
  - `chrome/common/chrome_paths.{h,cc}` — new `DIR_ARGONIUM_REQUIRED_EXTENSIONS` = `DIR_EXTERNAL_EXTENSIONS/required`.
  - `chrome/browser/extensions/external_provider_impl.cc` — registers the two `ExternalPrefLoader` providers (Win only).
  - `chrome/browser/extensions/extension_management.cc` — `IsOffstoreInstallAllowed` allows CRX downloads from `clients2.google.com/service/update2/crx` and `clients2.googleusercontent.com/crx/blobs/` (URL-only: the helper opens them via `chrome.tabs.create`, which sends **no referrer**; user still gets the install prompt). This file is NOT in `domain_substitution.list`, so the hostnames survive.
  - Both providers call `set_auto_acknowledge(true)`; without it Windows' `prompt_for_external_extensions` installs uBlock disabled.
  - `extensions/browser/webstore_installer.cc` — restores `DownloadCrx` / `StartCrxInstaller` bodies that upstream ungoogled patches stub out.
- `build.py::_stage_bundled_extensions()` downloads + sha256-checks CRXs (before patching) and copies them into `default_extensions/` as `Argonium-uBlock-Origin.crx` / `Argonium-Chromium-Web-Store.crx`.
- `package.py` explicitly adds those files to the release zip.

### 4. Misc
- `windows-disable-private-verification-tokens.patch` is **upstream** (added in `fc387c7`, Sep 2026).

## Working on patches
- Patches are plain unified diffs, `a/`/`b/` prefixes, applied in `series` order on top of upstream ungoogled patches — **context must match the post-upstream-patch tree**, not vanilla Chromium.
- The Argonium patches were regenerated (Dec 2026) as exact `diff -u` output against the post-upstream tree, so they apply with no fuzz. Keep it that way: after editing one, run the preflight; an "applied with fuzz" warning means the context has drifted. Hand-edited hunk headers are easy to get wrong; the preflight catches bad `@@` line counts as "malformed".
- Expected preflight warnings: `third_party/typescript/windows-amd64/...` and `tools/gn/build/...` come from `downloads.ini` archives, not gitiles, so their sections are skipped.
- Before the regen, hunks were hand-written; on a Chromium bump, these are the likeliest to fail. Past breakages: NTP patch context (`bb95d68`), font preprocessing (`9213878`), `GURL` accessor API change in 156 (`a9cc418`).
- When rolling an extension: edit `assets/extensions/downloads.ini` (version/url/sha256) **and** `external_version` in the matching `<id>.json` hunk of `windows-argonium-bundled-extensions.patch`.
- Adding a new Argonium patch: drop it in `patches/ungoogled-chromium/windows/`, append to `patches/series`.
- Full builds take hours (CI timeout 3.5h per ninja step); you can't validate patches without a source tree in `build/src`.
- To check a Chromium API without a source tree: `curl -s "https://chromium.googlesource.com/chromium/src/+/refs/tags/<ver>/<path>?format=TEXT" | base64 -d`.

## CI debugging
- **Preflight job** (`preflight` in `reusable-build.yml`, runs before `build-1` on ubuntu): `devutils/preflight_patches.py`
  fetches only the ~760 Chromium files the patches touch (gitiles, DEPS-aware for `third_party` repos, cached by version),
  applies upstream + our series with build.py's flags, and checks series entries, extension versions vs
  `assets/extensions/downloads.ini`, and branding assets. Run locally: `python devutils/preflight_patches.py`
  (needs the submodule; `--sanity-only` skips downloads). Patch failures show `<patch> hunk #N failed on <file>` + the `.rej`.
- `build-x64` is manual (`workflow_dispatch`) and split into resumable stages `build-1..16`; a failure shows up in whichever stage hit it.
- `gh run view --log-failed` often fails here. Use instead:
  `gh api --allow-escape-sequences repos/WavierPigeon261/argonium-browser/actions/jobs/<job_id>/logs | sed 's/\x1b\[[0-9;]*m//g' > <scratch>/job.log`, then grep for `FAILED:|error:|Traceback`.
- Patch-apply failures show up within ~40 min (stage 1); compile errors appear much later.
