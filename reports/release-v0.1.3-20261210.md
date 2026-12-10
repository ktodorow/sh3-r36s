# R36S preview v0.1.3 — older firmware compatibility

Owner requested public release on December 10, superseding earlier local-review
choice for glibc fix. Publication authorized; issue closure not requested.
Release: [v0.1.3-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.3-r36s-30fps).
Player source: [6d28438](https://github.com/ktodorow/sh3-r36s/commit/6d28438aec61fe4e3621189b50287222df5fa9e7)
on `dev`. Research implementation: [9a66312](https://github.com/ktodorow/sh3-r36s/commit/9a66312).
Private diagnostic changes stay local and outside player package.

## Change and scope

Native build uses pinned glibc 2.28 ARM64 sysroot with existing GCC12/O2/non-LTO
settings. Direct native requirement falls from GLIBC_2.34 to GLIBC_2.27; build
rejects requirements newer than 2.28 before promotion/packaging. Explicit dl/rt
links retain old-libc support. SDK never ships or replaces firmware libraries.
Build guide and current download link updated on both branches.

Game/runtime/renderer sources, frame cap, render dimensions and launcher helpers
unchanged from v0.1.2. No performance tuning or clock-policy changes. Quiet normal
launcher retained; no private diagnostic entry, automatic logging, README, game
data, saves, caches, private configuration, debug symbols or raw dumps in ZIP.
Credits/licenses and empty `sh3/gamedata/` directory retained.

## Validation

[Compatibility report](glibc-compatibility-20261209.md) records original observed
RED–GREEN–REFACTOR cycles and complete evidence/limits. Real build regressions
12/12, launcher/diagnostic regressions 41/41 and actual native runtime tests 5/5
passed during implementation. Same native passes memory/thread/signal/timer core
probes under actual glibc 2.28 and 2.44 loaders; graphics not covered by those
container probes. Broad development graphics-diagnostic suite did not pass,
including intentionally absent private shader samples; it is not release acceptance.

Physical R36S dArkOS/glibc 2.41 launch runs
`20261209T194637375426Z-a56570` and `20261209T194910273398Z-b7846a` both passed
execution, collection, native/launcher exit and frontend cleanup. Post-inventory
`20261209T195209234685Z-a8b786` confirms saves/settings/cache hashes and nine
CPU/GPU/DMC policy fields unchanged. Exact native hash retained below. No new
hardware or gameplay/performance acceptance claimed for release packaging.

Release preparation changes documentation and package identity only; no new
executable behavior, so new TDD slice unnecessary. Existing package-output
regression rerun in reused Linux ARM64 Docker image: 1/1 pass. ABI guard rerun:
maximum direct GLIBC requirement 2.27. Packaging ran offline inside same image
with explicit `--platform linux/arm64` and 14-member allowlist. Every member byte
except `sh3/release.json` matches physically tested quiet compatibility package;
compared with v0.1.2, only native and release identity differ. Permissions, CRC,
empty game-data directory, manifest commit and checksum verified.

Rechecked official [PortMaster build guidance](https://portmaster.games/contribute/porting/build-environments/),
[first-hand old-ArkOS report](https://github.com/christianhaitian/arkos/issues/1322)
and [comparable OpenJKDF2 port](https://github.com/juanvillacortac/openjkdf2-portmaster)
on December 10. Existing pinned-source applicability retained in compatibility
report. No external scripts executed or reference clones created. CCE recall,
search and decision recording unavailable (`Transport closed`); reviewed known
local sources directly. No private connection settings accessed for packaging.

## Artifact identity

- Player ZIP: `dist/release/sh3-r36s-30fps.zip`.
- ZIP SHA-256: `cd812709c1608a2be4d403d239de6eb52fe9df37397332a5d066875d4b0dfb36`.
- Native SHA-256: `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05`.
- Code-generation input SHA-1: `d851669ef609b3164e3581aa8dcfbfaec866cb79`.
- Native build evidence: `.port-cache/builds/20261209T194524502265Z`.
- Native build base commit `aa43b12a4caefbace8979cc64d369a954990148e`;
  retained source hashes match corresponding runtime/build source on `dev`.
- Packaging image: `sha256:ce0db40069a46e58ae265baf5efe3c0a2553786e29885234be27ae26812fef9c`.
- Local release evidence: `.port-cache/release-publish-20261210/`, including
  `package.py`, `player-package/identity.json`, `package-regression.txt` and
  `native-abi.txt`. Native build manifest stays separate from package identity.

## Remaining limits

Reported clone's glibc loader blocker removed from native requirements. Its exact
SDL/GLES, controls and alternate executable still need tester's own diagnostic
run. No claim covers every historic/future glibc or firmware. Original FMVs still
skipped; complete campaign and wider audiovisual/performance acceptance remain
open. Short release notes preserve these preview limits. No issue closure.

## Publication verification

Published preview, tag and both assets verified on GitHub. Tag resolves to player
source `6d28438aec61fe4e3621189b50287222df5fa9e7`; `dev` and `research` source
commits pushed and verified remotely. Downloaded ZIP and `SHA256SUMS` exactly
match local final package; all 14 members, native hash, empty game-data folder
and release manifest checked again. No README or private diagnostics included.
Published notes exactly match prepared short text.

Issues #13, #14 and #19 verified OPEN; no issue closure performed. Local audit:
`published-release.json`, `published-verification.json` and `download/` under
release evidence folder. Private diagnostic source changes remain uncommitted.
