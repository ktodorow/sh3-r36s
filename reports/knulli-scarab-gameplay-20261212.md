# Knulli Scarab gameplay — 2026-12-12

Original Knulli Scarab userland now runs SH3 through installed player entry.
Keyboard movement, turning, pause, return to title and normal exit tested.
Retained gameplay sample: **29.89 FPS over 128.468 seconds**, with audio active.
Game exits 0 and VM frontend returns. Changes remain local and uncommitted.

## Scope and launcher change

H700 RG35XX Plus / 2024 / H / SP target; original 32-bit RG35XX excluded.
Existing spec's launcher → session → frontend and host CLI boundaries retained.
Follow-up to [initial compatibility probe](knulli-vm-compatibility-20261212.md).

Installed Game launcher checks availability of `systemd-run`. When absent,
it waits for foreground preflight/native process, preserves exit status and
removes its owned quiet-session temporary directory. Knulli's emulator launcher
owns frontend suspension/return. It does not invoke sudo or systemctl inside
Knulli. R36S retains existing detached service and independent frontend recovery.

Previous large-controller-database and display/audio forwarding fixes retained.
Native bytes, GLES renderer, 30 FPS cap, 320×240 internal / 640×480 output,
saves and user clock policy unchanged. No automatic player-session deadline.

## Actual VM environment

Original Scarab root: KNULLI `20260511`, Batocera 42 / Buildroot, glibc 2.40.
Native process OS and maps captured from `/proc/<pid>/root` and `/proc/<pid>/maps`.
Maps show Scarab's `/lib/libc.so.6` and ELF loader, rather than Debian libc.
Runtime memory, signal, thread and timer diagnostics pass inside Scarab.

VM kernel and Xorg remain adapted Debian host's. Scarab's hardware SDL 2.32.8
cannot open X11 (`GLES context unavailable: x11 not available`). VM has no Mali
device. VM-only bundle therefore supplies Debian 12 SDL 2.26.5, Mesa 22.3.6,
llvmpipe LLVM 15.0.6 and dependency closure. Bundle excludes libc, loader, libm,
pthread/dl/rt/resolver replacements; target libc remains loaded. Provider files
and hashes recorded in bundle manifest and native maps. No firmware libraries
changed; this bundle never enters handheld player ZIP.

Reviewed `scarab-run` starts original root. Saved VM harness manages adapted
Debian frontend outside chroot; installed normal player script runs inside
Scarab without systemd. Harness is not a handheld dependency. Scarab's default
PipeWire socket is unavailable in chroot, so harness supplies run-local ALSA
configuration for virtual HDA card. Playback evidence: RUNNING, stereo S16_LE,
44100 Hz. ALSA underrun and control-enumeration warnings occurred; audible output
quality not certified. Root-owned diagnostic state remains isolated; collection
copies evidence with readable host ownership without changing source saves.

## Gameplay FPS

Opening Lakeside Amusement Park gameplay, room 210. Inputs include forward
movement and turning in both directions; before/after screenshots show changed
character and camera position. No scripted game timer, CPU sampler, GL tracing,
GPU counters or continuous frame captures. Native frame/present CSV and periodic
stats enabled; discrete X11 input screenshots collected. Fresh isolated session,
startup/cutscene and initial gameplay warmup excluded. No matched optimization
comparison or hardware-performance claim.

Measured completed presents between SDL elapsed **103988–232456 ms**, after
first gameplay screenshot and before pause/quit. All 3840 frames report room 210
and 320×240 internal size. Output log confirms 640×480 drawable.

| Metric | Observed |
| --- | ---: |
| Duration | 128.468 s |
| Frames / average FPS | 3840 / 29.8907 |
| Whole-second frame counts | 27–31 |
| Whole seconds below 25 FPS | 0 |
| Frame interval p50 / p95 / p99 | 33.35 / 35.49 / 37.54 ms |
| Longest frame interval | 117.24 ms |
| Intervals over 40 / 100 ms | 25 / 1 |

Whole-second counts reflect bucket boundaries and pacing jitter; cap stays 30.
Isolated stall means sample is not perfectly paced. These CPU software-rendered
VM numbers cannot predict actual H700 GPU FPS. Physical H700 Mali, controls,
panel, memory/thermal behavior, audio and longer gameplay still need hardware.
Physical R36S was not retested in this follow-up; existing R36S lifecycle fixtures
and unchanged native/profile provide regression coverage, not new hardware proof.

## Evidence

All runs under `r36s-dumps/sh3/`; listed host execution and collection statuses 0.

| Run ID | Result |
| --- | --- |
| `20261212T203817665721Z-318beb` | Original runtime PASS; original SDL X11 unavailable |
| `20261212T204144912039Z-88692e` | Fresh identity/helper inventory; helper hashes unchanged |
| `20261212T204158931516Z-d9e173` | Exact updated ZIP install, existing data/state preserved |
| `20261212T204206098553Z-2792cc` | First original-Scarab game launch; VM private graphics |
| `20261212T204349594794Z-e05d29` | First visible gameplay |
| `20261212T204515011732Z-d293f0` | First normal game exit 0 / frontend active |
| `20261212T204748760800Z-f80788` | Retained audio-active launch, unchanged player ZIP |
| `20261212T204809363443Z-46bde6` | Virtual ALSA playback RUNNING |
| `20261212T204938396342Z-8f9895` | Gameplay window start; OS, maps, native hash, ALSA |
| `20261212T205129271930Z-44dbf2` | Movement/turning changes camera and character position |
| `20261212T205149300264Z-3ed50e` | Gameplay window end, complete timing CSV snapshot |
| `20261212T205249259870Z-28f793` | Game native/session exit 0, harness success, frontend active, no native left |

Intermediate audio experiments `20261212T204528504820Z-496ba3` and
`20261212T204643387646Z-be6d2e` preserved. Explicit stops used to replace failed
VM audio configuration; they are not normal-exit evidence. First launch's
unreadable root-owned save-copy warning led to corrected evidence copying.
Original evidence and player state preserved.

Summary JSON: `.port-cache/knulli-compatibility/scarab-gameplay-fps.json`.
Retained game's full logs and final CSVs also collected in final exit run.
Input actions each have separate timestamped run and screenshot.

## Local player ZIP and validation

ZIP: `dist/compatibility/knulli/sh3-r36s-knulli-compat.zip`.
SHA-256: `1064a16ad9c2db4feec9fdf73b2cbf64e75239a20256b09825c2578c929555a6`.
Byte-identical to installed/tested candidate archive.
Native SHA-256: `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05`.
Native unchanged from public v0.1.3. No README, diagnostic launcher, VM libraries,
game assets or saves. Only two inner launcher scripts and source-commit metadata
differ from public ZIP. Ordinary player menu is unchanged and remains untimed.
Production allowlisted packager reused in Linux ARM64 Docker image
`ce0db40069a4`; no new image or native build. CRC and packaged shell syntax pass.
Recipe: `.port-cache/knulli-compatibility/package-player.py`.
Audit: `dist/compatibility/knulli/package-check.json`.

TDD reproduced missing non-systemd lifecycle as launcher exit 127, then verified
foreground native failure/status, frontend ownership and preserved saves.
Quiet normal exit also verifies persistent state and temporary cleanup. Host CLI
requires reviewed helpers and explicit VM bundle before Scarab launch. Saved VM
harness fixture verifies failure return and frontend recovery. Requested input
hold initially measured 0.26 s instead of 1 s; bounded 250/1000/2000 ms support
now passes. Audio session configuration and bundle packaging also checked through
external OS/tool boundary. Each change reviewed and relevant regressions rerun.

ARM64 Docker suite: **117 cases, 116 passed, 1 permission case skipped as root**.
Skipped rollback case separately passes under Docker `--user 1000:1000`.
Logs: `.port-cache/knulli-compatibility/final-validation.txt` and
`final-unprivileged-validation.txt`. `git diff --check` passes.
Fixture results do not replace device evidence above.

## Research

Current [official PortMaster template](https://portmaster.games/contribute/porting/script-templates/)
uses foreground native execution followed by `pm_finish`.
[Scarab frontend service](https://github.com/knulli-cfw/knulli-linux/blob/c1c7de479e56691c6665723046d9f25500e5ee74/package/emulationstation/knulli-emulationstation/S31emulationstation)
uses SysV lifecycle. Existing pinned upstream SH3/SH2, Cuphead/Delver and
PortMaster findings remain in canonical research and initial probe report.

New blocker searches: `knulli SDL2 SDL_VIDEO_DRIVER_X11 mali`, `SDL2 Linux
SDL_VIDEODRIVER x11`, and Knulli H700 native PortMaster launchers. Official
[SDL driver guide](https://wiki.libsdl.org/SDL2/FAQUsingSDL) confirms driver
availability depends on compile options. First-party
[Knulli SDL patch](https://github.com/knulli-cfw/knulli-linux/blob/knulli-main/board/patches/sdl2/sdl2_add_video_mali_gles2.patch)
documents Mali-specific build path; installed failure establishes VM blocker.
Comparable [H700 Half-Life 2 port](https://github.com/LennartHennigs/half-life-2-portal-h700/tree/b10447207c37f3d29eaf8fcace7bdea1d0d51605)
reports native Knulli/GLES operation; distinct engine, not SH3 hardware proof.
No exact SH3/Knulli physical acceptance report found. External content treated
as research; no fetched scripts executed or temporary reference clones created.
CCE returned stale cache matches for some source queries; known relevant files
reviewed directly where retrieval failed. No secrets entered reports/index.

No commit, push, release, GitHub comment or issue closure performed. Prior local
clone diagnostics and compatibility fixes preserved for owner review.
