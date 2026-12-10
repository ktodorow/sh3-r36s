# Older-libc compatibility build

Publication update: owner requested public release on December 10, superseding
local-review choice for glibc fix. See [v0.1.3 release record](release-v0.1.3-20261210.md).
Private diagnostic scripts and ZIP remain outside public player package.
Earlier local-only statements below describe original review stage.

Objective: remove native GLIBC_2.32/2.33/2.34 dependency blocking reported
arkos4clone Ubuntu 19.10/glibc 2.30 system. One native ARM64 binary, built against
glibc 2.28, intended for that system and newer firmware. No device-library or
clock-policy replacement. No gameplay/rendering/performance tuning.

Existing build CLI → ELF/package and installed launcher → session → frontend test
boundaries retained. Documentation-only updates need no executable TDD; validate
links and consistency. Implementation uses observed RED–GREEN–REFACTOR cycles.

## Research and applicability

- [Official PortMaster build environments](https://portmaster.games/contribute/porting/build-environments/):
  generic Ubuntu 22.04 baseline does not cover this clone. Even 20.04's glibc
  2.31 exceeds tester's 2.30; use older libc SDK rather than generic image alone.
- [Comparable OpenJKDF2 port](https://github.com/juanvillacortac/openjkdf2-portmaster/tree/5f7ea5cfdb7d9ea3a466af21710761b22a886bdd),
  README.md at commit `5f7ea5cfdb7d9ea3a466af21710761b22a886bdd`: explicitly
  checks native requirement ≤2.30, reports current peak 2.29. Supports old-ABI
  build/check pattern; its engine/driver/hardware claims do not certify SH3.
- [First-hand ArkOS report](https://github.com/christianhaitian/arkos/issues/1322):
  records 2.30-era system, different port/crash; context only. SH3 tester's actual
  loader error is direct evidence for this task.
- [Debian buster ARM64 package index](https://archive.debian.org/debian/dists/buster/main/binary-arm64/Packages.xz):
  libc6/libc6-dev `2.28-10+deb10u1`, linux-libc-dev `4.19.249-2`. Exact package
  paths/SHA-256 pinned in Dockerfile. Extract data only; no maintainer scripts or
  replacement of builder/device libc. Keep GCC12 and existing O2/semantic flags.
- [glibc upstream status](https://sourceware.org/glibc/) identifies 2.44 as current
  stable. Validation package: Debian experimental ARM64 libc6 `2.44-4`,
  [official package index](https://deb.debian.org/debian/dists/experimental/main/binary-arm64/Packages.xz),
  SHA-256 `bc2d9ce6c15c2ef692030abb7b3bca47ceb34a174b717171941cbccc41745c2d`.
  Extract portably inside Docker; never install on device/builder system.
- Old-libc validation needs an old-ABI SDL dependency too; stock builder SDL
  itself needs newer libc. Built [official SDL 2.26.5](https://www.libsdl.org/release/SDL2-2.26.5.tar.gz)
  against old SDK, archive SHA-256
  `ad8fea3da1be64c83c45b1d363a6b4ba8fd60f5bde3b23ec73855709ec5eabf7`.
  Reviewed CMake/build entry points before execution. Audio/video/controller
  backends disabled for core runtime probes; validation library never ships or
  replaces firmware SDL. This test does not verify graphics/input/audio.

CCE searches returned mostly third-party/cache chunks instead of current build
files. Reviewed known build/test paths directly. No reference clone downloaded.

## Evidence

- `.port-cache/glibc-compat-20261209/red.txt`: real ARM64 build fixture requires
  GLIBC_2.34 on original build; expected ≤2.28 assertion fails.
- `green.txt`: same thread/stat/timer/dladdr fixture runs successfully under SDK
  glibc 2.28 loader and builder glibc 2.36 after sysroot change.
- `legacy-native-before.txt`: actual shipped native SHA-256
  `b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`
  fails under 2.28 loader with missing GLIBC_2.29/2.32/2.33/2.34. Validation SDL
  itself peaks at GLIBC_2.27, isolating native dependency failure.
- `gate-red.txt`: accidental absolute builder-libc link accepted before guard;
  rejection test fails because build returned 0.
- `cache-red.txt`: old CMake cache ignores newly introduced toolchain file.
  Explicit sysroot plus startup-object `-B` in compile/link flags fixes warm
  caches too; final 12/12 regression run includes this migration. Initial full
  game build `20261209T193021720541Z` stopped with status 137 after detecting
  ignored toolchain, before final artifact promotion. Generated source preserved.
- Full build `20261209T194028636942Z` then exposed SDL header lookup absent from
  libc-only SDK. `sdl-header-red.txt` reproduces through real CLI fixture. Expose
  only builder SDL/architecture SDL header folders in SDK; do not add host
  `/usr/include` or newer libc headers. Regression now includes SDL/OpenGL headers.
- Build-level guard then rejects newer requirements before replacing prior final
  native artifact or producing ZIP. `build-regressions.txt`: 12/12 real-build and
  orchestration/package tests pass. `launcher-regressions.txt`: 41/41 diagnostic
  and launcher tests pass inside ARM64 Docker. Packager now reuses recipe-derived
  project image; observed RED from stale unavailable image ID in `packager-red.txt`.
- Fresh physical inventory attempt `20261209T192612327798Z-05b630`: host down;
  deployment failed, collection failed separately. No hardware acceptance yet.
- After owner powered device on, inventory `20261209T193443186150Z-289fdf`
  passes: physical R36S, dArkOS 11072026, Linux 4.4.189, AArch64/glibc 2.41.
  Installed helper contents match previously reviewed inventory
  `20261209T132956303050Z-3fbb34`; `inventory-check.json` records comparison.
- Original public ZIP preserved at
  `.port-cache/glibc-compat-20261209/accepted-before-compat.zip`, SHA-256
  `5ccd9e6ab77a514f7ba1d46d6c19330527181935eaf808ad7f4276b65c2f9161`.

## Scope limits

Tester PortMaster reaches native exec; missing `utils/pm_launch.txt` alone is not
proof of broken install. Full GUI/offline bundles are not certified by checklist.
After libc blocker is removed, clone's SDL/GLES and alternative EXE still need
its own diagnostic run. A compatible native symbol floor does not certify every
library or every glibc release. No clone hardware access available locally.

## Retained candidate

- Successful full build: `.port-cache/builds/20261209T194524502265Z`, status 0.
- Native SHA-256: `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05`.
  Actual maximum GLIBC requirement **2.27**; SDK baseline 2.28. Interpreter
  `/lib/ld-linux-aarch64.so.1`; needs SDL2, libm, pthread, dl, rt, libc. No bundled
  libc or SDL. Runtime/game source hashes and O2/non-LTO flags match prior artifact.
- `legacy-native-after.txt` and `current-libc-after.txt`: same retained native
  passes memory, alternate-stack signal handling, TLS/pause-resume threads,
  monotonic/multimedia timers under actual glibc **2.28 and 2.44** loaders.
  `*-resolution.txt` records resolved libraries; JSON records artifact identity.
  Graphics not covered by these core runtime probes.
- Private tester ZIP:
  `dist/diagnostics/sh3-r36s-private-glibc-compat-diagnostics.zip`, SHA-256
  `78762fe55086b9d8f1217347126faddf2d157ee8e3f007f5c2ad18755f4118e9`.
  17 allowlisted entries; diagnostics automatically on via normal menu. No README,
  owner data, saves, debug symbols or private config. Copy/paste
  `sh3/SH3-DIAGNOSTICS.txt` after run.
- Quiet candidate ZIP: `dist/compatibility/sh3-r36s-glibc-compat.zip`, SHA-256
  `2b411188dc076a0ae8e84864f5284bfe2624ffd9d5ab9ee9004d2454b4ffef9c`.
  Build also wrote `dist/release/sh3-r36s-30fps.zip`; original accepted ZIP remains
  preserved separately above. No publishing or commits performed.

## Runtime and hardware checks

- `native-runtime-tests.txt`: 5/5 actual candidate launcher/runtime tests pass in
  ARM64 Docker. Build regression after fixture refactor also passes
  (`refactor-green.txt`); fixture creates actual old host-toolchain cache rather
  than editing production compiler arguments.
- Broad development suite `.port-cache/runtime-tests/20261209T194723157524Z`:
  301 discovered, 205 skipped, 32 graphics-diagnostic failures and one missing
  `/work/README.md` harness mount error. This release intentionally excludes
  owner-derived shader samples; 31 graphics failures explicitly report
  `sample=UNAVAILABLE`, remaining presentation observer exits before repeated
  samples. Prior shipped binary reproduces same worker/context failure and
  sample absence (`baseline-gles.txt`). Broad suite does **not** pass; it is not
  claimed as release validation. Targeted relevant checks and actual device
  launch supply compatibility evidence. No renderer changes made for this issue.
- Physical private candidate launch `20261209T194637375426Z-a56570`: execution and
  collection 0; native and launcher exit 0; frontend restored, no process left,
  owner EXE preserved. Mali-G31 native GLES3.2, 640×480 drawable; 60-second
  diagnostic deadline observed. Actual native hash matches retained candidate.
  Copy/paste report `launcher/diagnostics.txt` produced automatically.
- Quiet launcher/candidate restore `20261209T194910273398Z-b7846a`: execution,
  collection, launcher/native exit all 0; frontend restored, no game process left,
  EXE preserved. Same retained native remains installed with ordinary launcher.
- Post-test inventory `20261209T195209234685Z-a8b786` passes. Saved verifier
  `.port-cache/glibc-compat-20261209/verify-handheld.py` compares actual post-run
  state against pre-test inventory: all persistent save/settings/cache file
  hashes and all nine CPU/GPU/DMC governor/min/max fields unchanged after both
  runs. `handheld-check.json` records final assertions and run/artifact identities.

Tester handoff: extract private ZIP over existing Ports install, run normal
Silent Hill 3 menu entry, then copy entire `sh3/SH3-DIAGNOSTICS.txt`. Old libc
startup blocker fixed in retained candidate; reported clone's specific SDL/GLES,
controls and alternate EXE need tester run before clone acceptance. Owner device
and container results do not certify that clone. No firmware/device libraries,
clock limits, governors, rendering profile or frame cap changed by this task.
