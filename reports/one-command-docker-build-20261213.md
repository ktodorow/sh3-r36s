# One-command Docker release build

Owner requested one Dockerfile/command producing built port. Acceptance uses
existing build CLI → player ZIP boundary (AC13); no renderer, launch profile,
clock policy or device workflow changes. No selected implementation issue.

`scripts/build/Dockerfile` gains explicit `release` target; default target remains
reusable development environment. Same pinned compiler, glibc 2.28 SDK, native
build script and allowlisted packager. `.dockerignore` limits source context.
Only selected `sh3.exe` mounts read-only from named `game` context; generated
sources, intermediate builds and debug symbols stay in temporary mounts.
Export contains ZIP and checksum. Default metadata labels source `local-build`;
maintainers can supply `SOURCE_COMMIT` and `SOURCE_DATE_EPOCH` build arguments.

TDD: real Docker CLI fixture first failed because `release` target was absent.
After implementation, exported ZIP contains runnable AArch64 fixture, valid
checksum and empty game-data folder, with diagnostics samples disabled and no
README/private inputs. Private source-context canaries remain inaccessible.
Observed nested-mount setup failure fixed by preparing source mountpoints first.
Retained test uses production native build and package scripts; generated game
code alone is replaced with tiny fixture. This does not certify gameplay.

Validation passed:

- Clean real game build completed in approximately 500 seconds, reusing existing
  pinned toolchain layers. Owner input hash unchanged; only 3.34 MB EXE transferred
  from game context. Source context was 9.31 MB, excluding private installs.
- Output: `dist/docker-command-test/sh3-r36s-30fps.zip`, 9,186,965 bytes,
  SHA256 `363da1aa0bffd44d791d480d5a8d86e4c0a94d036de94cf6d6bb76e306619c2a`.
  All 14 members and checksum verified; no README, game files or debug symbols.
- Native SHA256 `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05`:
  byte-identical to published v0.1.4. All packaged launcher helpers also identical.
  ELF AArch64, normal ARM64 loader, maximum direct GLIBC requirement 2.27.
- `SH3_REAL_BUILD_TESTS=1 PYTHONPATH=tests python3 -m unittest test_build_cli test_docker_release -v`:
  all 13 pass, including old/new loader execution, ABI rejection, incremental
  build recovery, LTO reset, release packaging and scoped cleanup.

Evidence: `.port-cache/docker-release-20261213/full-build.log`, `verification.json`,
`abi.json`, `readelf.txt`, `inputs.json`, `regressions.log` and exit-status files.
No device rerun: runtime and launchers match existing release exactly. This build
task does not expand hardware acceptance or publish a release.

Source checks, 2026-12-13:

- [Docker named contexts](https://docs.docker.com/build/concepts/context/#named-contexts)
  and [local exporter](https://docs.docker.com/build/exporters/local-tar/): separate
  owner input, mount only required file and export final stage directly to host.
- [Docker Build requirements](https://docs.docker.com/build/concepts/overview/)
  and [ARM64 emulation](https://docs.docker.com/build/building/multi-platform/#qemu)
  checked when adding concise Docker prerequisites and usage before publication.
- [PortMaster build environments](https://portmaster.games/contribute/porting/build-environments/):
  libc baseline affects older-firmware compatibility. Retain project's tested
  2.28 SDK for clone 2.30 rather than adopt general Ubuntu 22.04 baseline.
- [Cuphead build notes, a2e39b5bc192e7bee2d2655a324355c0b9b994b7](https://github.com/wild1walker/portmaster-cuphead/blob/a2e39b5bc192e7bee2d2655a324355c0b9b994b7/docs/building.md):
  reuse source/game-data separation; Unity conversion and dependencies do not
  apply to SH3 native build. No reference scripts executed or cloned.
- Searches `site:github.com/PortsMaster "GLIBC_2.34" "issue"` and
  `site:github.com PortsMaster docker glibc build issue` produced no directly
  matching PortMaster build report. Existing returned clone logs establish
  project's older-libc requirement; unrelated software reports were not applied.
