# R36S preview v0.1.2 — clock-policy fixes

Owner requested publishing accumulated fixes on December 9, superseding earlier
local-review choices. Publication authorized; broader issue closure unapproved.
Release: [v0.1.2-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.2-r36s-30fps).
Player source: [122eee0](https://github.com/ktodorow/sh3-r36s/commit/122eee0b4473a25cc4a0e8ad1f90081f941cef65)
on `dev`. Research keeps specs, reports, tests and device orchestration.

## Accumulated changes

Original inventory contained 20 uncommitted files: 16 modified and four new
reports. No native game-code changes. Release preparation refreshes README and
adds this record; historical reports retain original local-review statements
with publication update linking here.

- Player launch clears governor requests, preserving CPU/GPU/memory policies even
  when diagnostics record or parent environment requests tuning.
- Optional research tuning removes fixed CPU/GPU/DMC clock ceilings and
  frequency-table checks. Device limits remain snapshots for external-change
  detection; helper never writes numeric limits. Ownership, locking, advertised
  governor validation, rollback and recovery checks remain. Previously committed
  optional-tuning fallback also ships for first time in public ZIP.
- Isolated fresh-scene replay can freeze game-created options and shader caches
  without importing saves or modifying owner state. Repeatable startup, combat
  and sustained routes support profiler-free checks.
- Saved device updater checks protected game/state identities and archives only
  project-owned obsolete diagnostic menu entries. Assets use metadata identity;
  EXE uses SHA-256. These updater features belong to research workflow, not public
  ZIP extraction.
- Launcher/CLI/updater tests, clock-policy spec, physical evidence and scripts
  guide cover resulting behavior. Native binary, renderer, automatic game
  settings and existing user graphics preferences remain unchanged.

## Validation

Executable behavior already followed observed RED → GREEN → REFACTOR during
implementation. README exclusion added through same package-output boundary: observed failure
with README members, removed both README files while retaining empty game-data
folder, then observed pass. Refactor review required no further behavior changes.
Evidence: `readme-red.txt`, `readme-green.txt`; retained package/build/preflight
regression: 42 tests in 1.834s, 39 passed and three opt-in real-build tests skipped.
All run inside explicit ARM64 Docker; earlier native binary remains unchanged.

Reused Docker image
`sha256:f4367c32d07811f7cb5bb3d993f991d14b0160e6d4ff29ee0d24ac281b189529`,
Debian 12 Linux ARM64, explicit `--platform linux/arm64`. No new native compile,
image or builder. Current launcher/device suites rerun: 113 tests in 26.082s,
one expected root/read-only-sysfs skip; preflight suite: 27 tests in 1.419s, all
passed. Total 140 run, 139 passed, one skipped. Local evidence:
`.port-cache/release-publish-20261209/{workflow-regression,preflight-regression}.txt`.
Earlier complete combined run and per-slice TDD logs preserved under
`.port-cache/performance-dips-20261209/` and `.port-cache/governor-fallback/`.

[Physical FPS report](physical-performance-dips-20261209.md) records controlled
park/hospital/mall/church results: 29.8–30 FPS average, all 1,230 measured one-second
gameplay bins above 25 FPS. Separate 15-minute hospital route without intrusive
profiling averaged 29.8687 FPS. Acceptance limited to tested 320×240 internal /
640×480 output / 30 cap / Noise Off / Flare Low / Shadow No / Blood Little profile.
True 640×480 internal render did not meet target; original 22.5 observation was
opening cutscene. No forced clocks or native optimization retained.

Physical install/smoke run `20261209T002450141088Z-3bde75` preserved 89 protected
game/state paths, original EXE hash and firmware; game launched, frontend returned
and process/mount cleanup passed. Final inventory
`20261209T002845583655Z-3c7ac1` confirmed all nine governor/min/max attributes
unchanged and no remaining game process/mount. Earlier exact package test ZIP:
`f7982aee59112775a326f5b68af31ea745b7db73546f4ab5207518f1397e99c4`.

## Package identity

Final ZIP `sh3-r36s-30fps.zip` SHA-256:
`5ccd9e6ab77a514f7ba1d46d6c19330527181935eaf808ad7f4276b65c2f9161`.
Native player SHA-256:
`b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`.
Same O2/non-LTO release binary as v0.1.1; private shader samples disabled.
Code-generation input SHA-1: `d851669ef609b3164e3581aa8dcfbfaec866cb79`.
Frozen native build manifest remains separate from package source identity.

Packaging ran inside reused ARM64 Docker image with network disabled and explicit
14-member allowlist (13 files and empty game-data folder). No owner EXE/assets, saves, caches, private configuration,
dumps or debug symbols included. ZIP checksum, executable permissions and manifest
source commit checked. All runtime/launcher/helper member bytes equal physically
tested ZIP. README files removed, empty `sh3/gamedata/` directory added and
`sh3/release.json` identity refreshed. No new runtime substituted after physical
acceptance. README stays in repository; short install instructions stay on
release page. Package inputs,
member parity and hashes saved in ignored
`.port-cache/release-publish-20261209/player-package/` and `package-parity.json`.

## Remaining limits

Occasional ALSA recoveries reproduced during profiler-free hospital route;
separate audio work remains open. Shader first-use pauses and cutscene dips
remain possible. Original FMVs still skipped. Full campaign, paired audiovisual
checks and whole-port acceptance remain open. No issue closure requested or
claimed. Normal update preserves owner options; minimum acceptance profile is
recommendation, not an automatic overwrite.

## Publication verification

Published preview and both assets verified on GitHub. Packaged source and release tag
resolve to `122eee0b4473a25cc4a0e8ad1f90081f941cef65`; research implementation/report
commit [47594ad](https://github.com/ktodorow/sh3-r36s/commit/47594adc9608a9aef45b78679877ea2d915e5be3)
pushed and verified. Downloaded published ZIP and checksum exactly match local
final package above. Downloaded archive has no README files and retains tested
native hash. Published notes verified against prepared short text and explicitly
state no game performance tweaks; minor launcher script and packaging fixes only.

Issues [13](https://github.com/ktodorow/sh3-r36s/issues/13) and
[14](https://github.com/ktodorow/sh3-r36s/issues/14) verified OPEN. No issue closure
performed. Local publication audit: `published-release.json`,
`published-verification.json`, `download/` under ignored release evidence folder.

Post-release owner request removes Launch troubleshooting section from repository
README on both branches. README excluded from ZIP; this documentation cleanup
does not change released assets or runtime.
