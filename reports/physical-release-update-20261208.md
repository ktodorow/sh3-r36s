# Physical R36S player update — 2026-12-08

> Publication update: owner requested release on December 9. See [v0.1.2 release record](release-v0.1.2-20261209.md) for published scope and validation. Local-only statements below describe original review stage; issue closure remains unapproved.

Owner requests existing physical installation updated with published compatibility
and fade correction, preserving uploaded EXE/data. `.env` configured locally for
physical profile; prior verified VM tuple preserved. No private connection values
recorded here. TCP 22 connection succeeds after owner enables services and corrects
host. Earlier inventory attempts `20261208T105230406465Z-dd9e66` and
`20261208T105350452671Z-40fe0b` failed before deployment with connection refused;
evidence collection also failed, separately recorded in each local status JSON.

## Selected target and artifact

Fresh inventory `20261208T105455327450Z-3a5519` confirms actual Rockchip RK3326
R35S/R36S, AArch64 kernel 4.4.189, Debian 13.6, glibc 2.41, SDL 2.32.4, firmware
11072026. Mali device node present; inventory does not create rendering context.
All collected PortMaster helper bytes match previously reviewed physical inventory
`20261115T154933591873Z-6a4eec`. VM helper versions differ; physical inventory used
for deployment review gate. Sanitized identity retained alongside run IDs.

Reused published [v0.1.1-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.1-r36s-30fps),
clean dev source `ae3b6d2f47c0640261d42fb6bd69af749e5512aa`.
ZIP SHA-256 `d62ef82e371b8d50687e05700874c944ab5a4ded5ab91fe099166dba846c29a5`;
native SHA-256 `b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`.
No native compilation or new release publication. ZIP has 15 player/helper/doc
members; no supplied EXE/data or persistent player state.

Saved invocation uses release action with this ZIP and fresh physical reviewed
inventory. No upload, trial source or VM flags. Installer backs up replaced port
files in run directory, checks active game is absent, and uses isolated state for
120-second normal-close smoke through installed Ports entry.

## Preservation evidence and local checks

Extended existing saved installer to record `release-preservation.json`: EXE
SHA-256 plus device/inode/size/mtime/ctime for files in installed EXE/data and
persistent state before and after deployment. Install fails if these differ.
Large game assets are not content-hashed by this check; unchanged identities and
timestamps establish files were not replaced during deployment. Game-data content
is excluded from evidence archives. EXE receives additional content-hash check.

Existing deployment CLI test observed RED due missing preservation report, then
GREEN after minimal implementation. Test also compares original file inode and
timestamps and retained byte contents independently. Refactor review kept one
read-only manifest helper, without new test boundary or native changes. Five
release checks pass; combined release/device CLI suite passes all 45 checks.
`git diff --check` passes. These fixtures verify workflow, not device behavior.

Task-owned changes: `scripts/device/release.py`, `tests/test_release_install.py`,
`scripts/README.md`, this report. Prior unrelated inspection changes remain local.
No commits, pushes, tracker updates or release changes for this deployment task.

## Physical result

Release run `20261208T105629256779Z-7a3986` completed successfully. Execution,
deployment, device evidence collection, launcher collection and service collection
all returned zero. `release-install.json` confirms physical profile and expected
native SHA-256. `release-preservation.json` reports all 89 before/after records
identical: installed EXE, 81 data entries and seven persistent-state entries.
EXE remains original installed SHA-256
`a51f956bd5be21fd704c4d19cf0674a175d002081da43b1d377be83226c36e5e`
(3,338,240 bytes), checked again after smoke. No game files uploaded or replaced.

Installed Ports launcher ran for 120 seconds using isolated session state.
Physical renderer opened Mali-G31 / OpenGL ES 3.2 at requested/drawable 640×480;
published profile retains 320×240 internal rendering and 30 FPS cap. Captured
`launcher/shots/frame03120.png` visually confirms Heather in opening Lakeside
scene. Launcher and native process exited zero after normal window-close request;
no game process remained, frontend returned and CPU/GPU/DMC governors restored.
Selected-EXE evidence regression passes against collected physical run.

Evidence: local `r36s-dumps/sh3/20261208T105629256779Z-7a3986/`, especially
`device/release-preservation.json`, `device/smoke-result.json`,
`launcher/stderr.txt`, `service/power-restore.json` and sanitized
`target-identity.json`. Earlier physical inventory remains separately preserved.

Scope remains update/startup/gameplay/exit smoke, not full physical acceptance.
Sparse screenshots do not independently prove fade stability. Instrumented run
includes loading/transition FPS dips and one ALSA underrun; neither sustained
performance nor physical panel/audio/control quality accepted here. Existing FMV
limitation remains. Current physical install is ready for owner play testing.

## Reference checks

Current official [PortMaster install guide](https://portmaster.games/installation/installing-ports/)
separates port package and commercial game files. First-hand comparable
[Cuphead release notes](https://github.com/wild1walker/portmaster-cuphead/releases/tag/2026.11.01.2)
(commit `a2e39b5bc192e7bee2d2655a324355c0b9b994b7`) describe updating runtime over
working install while retaining built game and saves; different engine/ABI,
pattern only. Official [dArkOS SSH FAQ](https://github.com/christianhaitian/dArkOS/wiki/Frequently-Asked-Questions)
confirms Remote Services opt-in after reboot and default SSH port 22. Searches
included `site:portmaster.games updating ports user game files`,
`site:github.com/PortsMaster/PortMaster-New "update" "game files"`,
`site:github.com/wild1walker/portmaster-cuphead "gamedata"`, dArkOS remote services
and ArkOS connection-refused issues. No SH3-specific preservation failure report
found. No external helper downloaded or executed.

CCE recall/search available but returned stale previous report and dump/cache
copies; actual tracked source and current evidence used. Decision recording became
unresponsive and was abandoned; report retains decision/evidence locally.
