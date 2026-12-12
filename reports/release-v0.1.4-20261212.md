# Silent Hill 3 preview v0.1.4 — launcher compatibility

Owner approved publication on December 12. Earlier local-review preference is
superseded for reviewed public fixes and clean README. Broader issue closure
not requested. Private clone diagnostic tooling remains local and outside ZIP.

## Release contents

- Knulli runs installed port in foreground when `systemd-run` is absent;
  firmware launcher owns frontend return. R36S retains detached service.
- Older systemd accepts unprefixed `ExecStopPost` with
  `PermissionsStartOnly=yes`; game retains normal-user credentials and frontend
  recovery retains privileges. Fixes clone's rejected transient-command prefix.
- Oversized PortMaster controller mappings use SDL mapping file, avoiding
  process-environment overflow. Short mappings retain inline behavior.
- Detached sessions preserve frontend's existing display/audio selection.
- Player README now contains setup, controls, build link and credits. Removed
  version/feature list and executable/testing notes; release detail stays here.
  Installation identifies ArkOS/dArkOS and Knulli Ports directories.

Existing native game binary and renderer unchanged from v0.1.3. GLES,
30 FPS cap, 320×240 internal / 640×480 output, user clock policies and persistent
`sh3/state/` retained. Existing EXE-layout compatibility and fade fix retained.
No CPU/GPU/memory speed requirement or automatic tuning added.

Normal menu defaults to diagnostics off, clears inherited research settings,
and has no native quit deadline or service runtime cap. Published v0.1.3 was
already untimed in normal play; separate earlier private diagnostics caused
reported one-minute close. No private diagnostic wrapper ships in v0.1.4.

## Validation

No new runtime behavior introduced during release assembly; retained fixes have
observed TDD cycles documented in [Knulli gameplay report](knulli-scarab-gameplay-20261212.md).
Documentation/package-identity changes validated by diff and artifact checks.

Reused ARM64 Docker image `sha256:ce0db40069a46e58ae265baf5efe3c0a2553786e29885234be27ae26812fef9c`;
explicit `--platform linux/arm64`, offline packaging/tests. No native compilation,
new image, builder, shared library replacement or firmware change.

Release suite: 102 cases discovered; 101 pass, one permission case skips as root.
Skipped rollback case separately passes under Docker `--user 1000:1000`.
Includes preflight, frontend lifecycle, Knulli CLI and player package checks.
Logs: `.port-cache/release-publish-20261212/launcher-package-tests.txt` and
`unprivileged-policy-test.txt`. Existing failure/crash/frontend recovery, quiet
play, save preservation and stock-clock fixtures pass.

Exact final ZIP passes installed-menu smoke through older-systemd/R36S and
non-systemd/Knulli paths. Each stays live for 65 seconds before simulated player
quit, then exits 0. Inherited timer, physical-control test and profiler settings
are cleared; diagnostics remain off, no native deadline/service runtime cap,
quiet output, persistent state, saves and clocks preserved, frontend returned.
No diagnostic run directory remains. Log: `player-smoke.txt` in release evidence.
Fixture substitutes native/OS boundaries and does not establish hardware gameplay.

All 14 archive members match original-Scarab gameplay-tested candidate except
`sh3/release.json` source-commit identity. Candidate SHA-256:
`1064a16ad9c2db4feec9fdf73b2cbf64e75239a20256b09825c2578c929555a6`.
CRC, shell syntax, executable/directory permissions, empty game-data folder and
manifest verified. No README, diagnostic launcher, VM libraries, game files,
saves, caches, credentials, debug symbols or raw dumps. Native ABI gate passes:
maximum direct GLIBC requirement 2.27, SDK baseline 2.28.

Original Scarab gameplay sample remains 29.89 FPS over 128.468 seconds with
keyboard movement/turning and active virtual audio. Native/session exits 0 and
frontend returns. This software-rendered VM sample does not predict physical
H700 FPS. Physical H700 Mali, controls, panel, audio, thermals and longer gameplay
remain unverified. No new physical R36S run for packaging-only follow-up.
Original FMVs still skipped; campaign and wider integrated acceptance remain open.

Current [Knulli installation guide](https://knulli.org/systems/portmaster/) and
[PortMaster script template](https://portmaster.games/contribute/porting/script-templates/)
rechecked December 12; existing research applicability retained. No new blocker,
external scripts executed or temporary reference clones created.

## Artifact and source identity

- Player source: [1c56f1e](https://github.com/ktodorow/sh3-r36s/commit/1c56f1e5e1a65d755b7828464f769edd7823f093) on `dev`.
- Research implementation: [e5b2475](https://github.com/ktodorow/sh3-r36s/commit/e5b2475).
- Native build base remains `aa43b12a4caefbace8979cc64d369a954990148e`; native build
  manifest stays separate from current package source identity.
- ZIP: `dist/release/sh3-r36s-30fps.zip`.
- ZIP SHA-256: `789c144efe8d9679d41a441396a49397d3e0b7881071c248da3d6d912367f9e2`.
- Native SHA-256: `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05`.
- Build input SHA-1: `d851669ef609b3164e3581aa8dcfbfaec866cb79`.
- Local release evidence: `.port-cache/release-publish-20261212/` with saved
  packaging recipe, inputs, source hashes, tests and exact-archive smoke.
- Published [v0.1.4-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.4-r36s-30fps); preview status retained.

Issues #15 and #19 read with all comments (none); neither acceptance satisfied
by this narrow compatibility release. No closure authorized or performed.

## Publication verification

Published tag resolves to player source `1c56f1e5e1a65d755b7828464f769edd7823f093`.
Both source branches pushed and verified. GitHub ZIP and checksum downloaded;
bytes match final local package exactly. Native hash, manifest source identity,
all 14 members, CRC and empty game-data directory verified again. No README or
diagnostic launcher included. Published notes match prepared 48-word text.

Local audit: `published-release.json`, `published-verification.json` and
`download/` under release evidence. Issues #15/#19 remain OPEN; no task closure
or issue comment performed. Private diagnostic work preserved locally.
