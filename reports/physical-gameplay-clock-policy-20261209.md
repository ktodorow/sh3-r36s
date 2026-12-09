# Physical R36S clock-policy smoke — 2026-12-09

> Publication update: owner requested release on December 9. See [v0.1.2 release record](release-v0.1.2-20261209.md) for published scope and validation. Local-only statements below describe original review stage; issue closure remains unapproved.

Owner requests short gameplay test on physical handheld after local clock-policy
change. Later question asks whether to select device maximum dynamically.
Recommendation below is advice only; no maximum-clock mode enabled or implemented.
All repository changes stay local and uncommitted per owner's review choice.

## Target and package

Selected saved physical profile through ignored `.env`; privately verified active
tuple equality and preserved VM profile. No connection values recorded here.
Fresh inventory confirms RK3326 R35S/R36S, AArch64 kernel 4.4.189, Debian 13.6,
firmware 11072026, glibc 2.41 and SDL 2.32.4. Collected PortMaster helper bytes
match previously reviewed physical inventory `20261208T105455327450Z-3a5519`.
VM not used.

Reused public-preview native SHA-256
`b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`.
Existing `scripts/host/build.py:package_release` packages current allowlisted
launcher/helpers and unchanged binary inside reused Docker image
`sh3-r36s-build:e6a3402e8f1b23bd`, explicit `--platform linux/arm64`.
No native compilation, owner-data mount or private-config mount.

Local test ZIP SHA-256
`5d35c92acdd66fb2fbd7f29d7b65d7439647eb0a5f058f9db6d92b3baa96d0f8`.
Package inputs, exact source hashes and ZIP retained under ignored
`.port-cache/physical-gameplay-20261209/`. Initial Docker packaging attempt failed
because nested writable mountpoint was absent in read-only source tree; creating
empty mountpoint fixed packaging. Public ZIP remains unchanged.

Saved `release` workflow installs test copy through reviewed physical inventory,
without upload, trial or VM flags. Replaced launcher/helper files backed up in run.
Installed ordinary play entry now preserves user clock policies. Existing game
EXE/data and persistent saves/settings/cache retained.

## Runs and observations

All paths under local `r36s-dumps/sh3/`; sanitized `target-identity.json` accompanies
each run. IDs use UTC; report date uses owner's local date.

| Phase | Run ID | Result |
| --- | --- | --- |
| Before inventory | `20261208T221809773292Z-cd80de` | execution 0, collection 0 |
| Install and 120-second smoke | `20261208T222033665104Z-60747d` | execution 0; device, launcher and service collection 0 |
| Read-only inventory during native session | `20261208T222054159132Z-8c81b0` | execution 0, collection 0; native PID present, frontend stopped |
| After inventory | `20261208T222405488897Z-64566b` | execution 0, collection 0; frontend present, no native PID |

Actual renderer: Mali-G31 / OpenGL ES 3.2 v1.r13p0. Requested/drawable output
640×480; preview internal profile requests 320×240, 30 FPS cap. All captured
backbuffers remain 640×480 by design; backbuffer size does not establish actual
internal 3D render size. Later per-frame profiling confirms 320×240 internal.
This is opening
sequence and short Lakeside-room smoke, not sustained combat or campaign pass.

Read-only observations reach room 210 from 78.094 to 120.158 seconds with health
100; 15 distinct positions across collected scene observations. Room/health
observations alone do not prove player control; opening cutscene also sets both. Final
`launcher/shots/frame03000.ppm` (PNG copy for inspection) shows Heather and scene
geometry. Inputs are saved automated confirm/movement keys, not a fresh physical
button/action check. Scene movement alone does not establish exact response to
each scheduled input or animation correctness.

Final four native FPS samples: 29.5, 29.5, 29.6, 29.6. Earlier room-210 samples
include 24.3, 22.5 and 27.5. Later image review locates22.5 inside scripted
opening cutscene with blur/effects, not ordinary controllable gameplay. Sparse screenshots and concurrent read-only inventory
perturb workload; native aggregate samples do not supply completion-frame tails
or dip durations. No stable-30 acceptance or matched governor comparison claimed.
One ALSA underrun appears after frame2940 at116.102 seconds, during late
scene rather than startup. Listening quality not assessed remotely.

Normal window-close deadline produces native/launcher exit 0. Frontend returns
active; no native process or port mount remains. All 59 recorded firmware-library
hash checks pass. Two existing real-evidence checks pass:
`ExecutableCompatibilityEvidenceTests` and `FrontendSessionEvidenceTests`.
These are interpreted evidence assertions; no executable artifact built.

## Policy and data preservation

Nine governor/min/max attributes match before, during native session and after:

| Domain | Governor | Min–max |
| --- | --- | --- |
| CPU | `ondemand` | 1008–1512 MHz |
| GPU | `simple_ondemand` | 400–520 MHz |
| Memory/DMC | `dmc_ondemand` | 528–786 MHz |

No power-apply/restore reports created by this untuned session. Mid-session
inventory observes native process and unchanged policies; it is one snapshot,
not continuous clock tracing. Three snapshots record SoC temperatures 55.0,
58.181 and 73.333°C respectively; these are observations, not peak temperatures
or thermal-limit acceptance.

Installer preservation report: all 89 file records unchanged, including installed
EXE, data entries and player state. EXE SHA-256 remains
`a51f956bd5be21fd704c4d19cf0674a175d002081da43b1d377be83226c36e5e`.
Seven persistent save/settings/cache file hashes match before and after complete
test. Large game assets verified by installer file identity/timestamps rather
than full content hash. No original data uploaded or replaced.

Key local evidence in smoke run: `device/smoke-result.json`,
`device/release-preservation.json`, `device-settings-verification.json`,
`live-observations.json`, `fps-observations.json`, `launcher/stderr.txt`,
`launcher/shots/`, `service/frontend-restored.txt` and `status.json`.

## Dynamic-maximum recommendation

Keep user policy as normal-play default. Optional performance mode can select
advertised `performance` governors while retaining current CPU/GPU/DMC limits,
then restore exact prior governors on exit. Unsupported tuning must retain usable
firmware policy rather than prevent game launch. Existing research helper offers
explicit governor opt-in without fixed speed ceilings; no player-facing mode added.

CPU governor requests highest frequency within `scaling_max_freq`, per
[Linux CPUFreq documentation](https://www.kernel.org/doc/html/latest/admin-guide/pm/cpufreq.html#performance).
Upstream Linux 4.4 [devfreq performance governor](https://github.com/torvalds/linux/blob/v4.4/drivers/devfreq/governor_performance.c)
uses configured `max_freq`, or driver's available maximum when limit is zero;
[devfreq core](https://github.com/torvalds/linux/blob/v4.4/drivers/devfreq/devfreq.c)
applies min/max constraints. Vendor-driver behavior still needs actual-device
comparison. Highest advertised frequency and currently allowed maximum are
different: a 600 MHz table entry must not silently replace user's 520 MHz cap.
Higher clocks consume more power and may increase heat; measure useful gain in
matched gameplay before considering any default change. This smoke does not
measure performance-mode benefit.

Current reference checks: [official PortMaster Basic template](https://portmaster.games/contribute/porting/script-templates/),
[first-hand SH3 startup failure](https://www.reddit.com/r/R36S/comments/1yfwmm2/silent_hill_3_for_the_r36s_30fps/),
and [Cuphead launcher at 44a9db45aed325051ecac386f0ebd2ed0c354dc5](https://github.com/wild1walker/portmaster-cuphead/blob/44a9db45aed325051ecac386f0ebd2ed0c354dc5/pm/cuphead/Cuphead.sh).
Launch/data/cleanup patterns apply; other engines' setup tuning and ABI do not
establish SH3 compatibility. Searches included official template, same SH3
frequency rejection and comparable Cuphead launcher. No external script executed
or reference clone created.

Canonical spec and linked research, #15 and all comments on blockers #7/#8/#12
reviewed. Controls/persistence history accepted; FMV blocker remains open. This
bounded smoke does not close integrated lifecycle or full-port acceptance.
No testable source behavior changed during this follow-up; reused saved host,
device and packaging scripts. TDD not applicable to report-only additions.
No commit, push, publication, tracker update or issue closure.
