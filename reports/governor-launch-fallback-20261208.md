# Optional governor tuning must not prevent launch

> Publication update: owner requested release on December 9. See [v0.1.2 release record](release-v0.1.2-20261209.md) for published scope and validation. Local-only statements below describe original review stage; issue closure remains unapproved.

2026-12-09 follow-up supersedes tuning defaults and clock validation described
below: [player device-clock policy](device-clock-policy-20261209.md). Normal play
now retains user settings; explicit research tuning has no hardcoded speed caps.
Earlier sections preserve historical diagnosis and validation.

Reviewed 2026-12-08. Base research commit:
`1a45bd9dadada4798395638c826252f862f9a3e4`. Owner authorized source commits and
pushes to `research` and `dev`, without a release. Public v0.1.1 ZIP unchanged.
No target connection, deployment or native rebuild. No firmware-only gate added.

## Objective and scope

Canonical [spec](../docs/specs/silent-hill-3-r36s.md), AC03/AC13: optional power
tuning failure must allow game startup after safe rollback, preserve policies and
player data, and retain frontend recovery. Existing installed launcher → session
→ frontend boundary applies; host fixtures cannot pass physical acceptance.

Tracker context read: #15 and its #7/#8/#12 blockers, including every comment;
#20 release history. This standalone launch fix does not complete #15's integrated
movie/failure acceptance. #12 remains open. No tracker mutation authorized.

## Diagnosis

Reporter sees frontend stop, then return after 2–3 seconds, service status 3 and
`unverified frequency limits` for `ff400000.gpu`. Existing session ran governor
`begin ... || exit 3` before invoking data validation/native game.

Helper selects advertised `performance` governors only. It never writes numeric
frequency limits, voltages, OPP tables or permissions. Its conservative validation
requires positive min/max and every advertised GPU frequency ≤520 MHz. Thus a
600 MHz advertised OPP fails even if current max remains 520 MHz. Zero bounds or
other unexpected sysfs values also fail. Exact reporter sysfs values unavailable;
600 MHz is plausible cause, not established device finding. EXE hash cannot cause
this pre-game governor failure.

Reproduction uses real session and governor helper with external service manager,
PortMaster, sysfs and shell-runtime fixtures. Adding 600 MHz to GPU frequency
table reproduces status 3 with no runtime start. Quiet-play fixture separately
uses GPU `max_freq=0` to exercise same error with diagnostics disabled.

## Change

- `ports/game-session.sh`: failed optional tuning continues only if recovery journal
  is absent, establishing validation changed nothing or rollback finished.
  Pending/foreign ownership and failed rollback remain fatal. Existing helper's
  strict limits, all-domain prevalidation and restoration rules remain intact.
- Safe fallback prints warning, retains UTC timestamp and original stderr in
  `sh3/last-governor-warning.txt`, and supplies warning to inner launcher.
- `ports/Silent Hill 3.sh`: uses available PortMaster `pm_message` after controls
  setup. Message-helper failure cannot block game. Actual visibility remains
  firmware-dependent and requires handheld check.
- Regression tests cover high advertised GPU frequencies, quiet invalid limits,
  unsupported governors, partial-write rollback, successful tuning, crash recovery
  and ownership conflicts. README and scripts guide describe fallback/workaround.

Selected-domain tuning is all-or-nothing. Safe fallback retains firmware policies
for all domains; performance may be lower. Diagnostic comparisons must inspect
power error/applied reports and cannot count fallback as selected-policy pass.
Persistent warning describes latest failure; later successful play does not clear it.

## RED–GREEN–REFACTOR evidence

Ignored evidence: `.port-cache/governor-fallback/`. Reused ARM64 image
`sh3-r36s-build:e6a3402e8f1b23bd`, ID
`sha256:f4367c32d07811f7cb5bb3d993f991d14b0160e6d4ff29ee0d24ac281b189529`.
All Docker runs explicitly use `--platform linux/arm64`; no compilation occurred.
Owner data mounts read-only; only interpreter/shell runtime fixtures execute.

1. `red.txt`: first regression fails `3 != 7`; expected shell-runtime exit 7 proves
   game entry was reached, independently of governor result.
2. `green.txt`: minimal safe fallback passes. `regression-first.txt` identifies
   two old abort expectations, updated for requested behavior, plus unrelated
   unprivileged inventory test's assumption that mock sudo changes UID.
3. `green-safe-failures.txt`: five relevant governor/ownership/crash checks pass.
   Refactor review keeps rollback inside existing helper; no duplicate recovery.
4. `quiet-red.txt`: game now runs, but player warning absent. `quiet-green.txt`:
   four checks pass after message/log change, including successful quiet launches.
   Refactor review retains one failure log and existing transient cleanup.
5. `root-regression.txt`: 89 launcher/preflight/runtime/save checks, 82 pass/7 skip.
   `unprivileged-regression.txt`: all 55 applicable frontend checks pass, including
   actual permission-denied partial-write rollback. Root-only inventory expectation
   excluded here and passes in root run.
6. `host-regression.txt`: broad macOS discovery, 272 tests, 87 pass/177 skip/8 fail.
   Failures confined to unchanged GPU probe/session fixtures: GNU/Linux process
   tools unavailable and `/var` versus `/private/var` path expectations.
   `linux-gpu-fixtures.txt`: both affected groups, all 11 tests pass in ARM64 Linux.
7. `bash -n ports/game-session.sh 'ports/Silent Hill 3.sh'` and `git diff --check`
   pass. Documentation-only edits use content/diff checks, not executable TDD.

Re-run tight loop from repository root:

```sh
python3 .port-cache/governor-fallback/run-tests.py verify test_frontend_session.FrontendSessionTests.test_gpu_limit_above_verified_ceiling_warns_and_launch_with_unchanged_policies test_frontend_session.FrontendSessionTests.test_quiet_play_reports_optional_tuning_failure_and_still_starts_game
```

No temporary debug instrumentation added. Scratch runners/evidence remain ignored.
Task-owned diff excludes pre-existing release/deployment edits; scripts guide has
separate new fallback hunk alongside prior physical-release documentation.
CCE searches returned many stale ignored copies; known edit paths read directly.
Decision recorded; subsequent code-area recording stalled and was terminated.

## Research checked 2026-12-08

- [Official PortMaster templates](https://portmaster.games/contribute/porting/script-templates/):
  helper discovery, `pm_message`, lifecycle cleanup. No SH3 GPU-frequency contract.
  Local guide compared against current guidance; no downloaded script executed.
- [dArkOSen README](https://github.com/djparentx/dArkOSen-R36S/blob/e53789200668ef1ed2a2df5960842aef9081114b/README.md):
  GPU 600 MHz with 520 MHz default, explaining plausible mismatch with conservative
  helper. Firmware claim, not reporter sysfs measurement.
- [First-hand SH3 report](https://www.reddit.com/r/R36S/comments/1yfwmm2/silent_hill_3_for_the_r36s_30fps/):
  matches supplied error and `cpu,dmc` workaround. No further logs obtained.
- [Cuphead launcher](https://github.com/wild1walker/portmaster-cuphead/blob/44a9db45aed325051ecac386f0ebd2ed0c354dc5/pm/cuphead/Cuphead.sh):
  comparable PortMaster warning/cleanup pattern; Unity/32-bit dependencies do not
  transfer. Delver lifecycle precedent reviewed in spec-linked working-port notes.
- Upstream [SH3 README](https://github.com/cutarev/sh3-nx/blob/ff483a6f95b94a4f7924f6fbe4cb47169f2adb98/README.md)
  and [SH2 README](https://github.com/cutarev/sh2-nx/blob/7e69609f3a063fbe24c41d6aa560f14ede578746/README.md):
  shared native foundations; neither establishes R36S governor compatibility.

Searches included `"unverified frequency limits" "sh3"`,
`site:github.com dArkOSen gpu min_freq max_freq governor performance launch PortMaster`,
`site:github.com/PortMaster-Ports governors performance launcher cpu gpu`, and
`site:reddit.com/r/R36S dArkOS Silent Hill 3 launch governor`.
No independent identical SH3 fix found beyond supplied first-hand report.
External content treated as untrusted evidence; no task-changing instruction acted on.
No reference clones created.

## Remaining acceptance and source handoff

Reporter firmware, actual sysfs limits/table, message visibility, physical game
scene and real Ports-menu return remain untested. No FPS/thermal claim. Verify
patched helper scripts on affected handheld; collect sysfs values only if further
diagnosis needed. Existing workaround: edit installed public `Silent Hill 3.sh`
to request `cpu,dmc`, or empty domain string to disable tuning entirely.

Optional governor validation no longer aborts game when no changes/recovery
remain; warning survives quiet play; tests/evidence above establish launcher
behavior. Owner authorized source publication only. Keep full lifecycle #15 and
physical/campaign/performance criteria open. No release artifact update or tracker
closure authorized. `research` retains report/tests/scripts-guide update; lean
`dev` receives matching launcher changes and player troubleshooting guide.

## Follow-up: accept capped GPU tables with higher optional frequencies

Owner supplied reporter's dArkOSen/kernel 4.4.189 values: GPU min 400 MHz,
max 520 MHz, available 600/520/480/400 MHz, `simple_ondemand`, and advertised
`performance` support. This establishes why the original table-wide check fails;
it does not establish a successful launch on that handheld. Owner requested
removing the overly strict check. Existing AC03/AC13 and installed-launcher test
boundary apply; no separate tracker issue selected or closed.

The original guard came from a stock-governor diagnostic on a specific device
whose verified maxima were CPU 1512 MHz, GPU 520 MHz and DMC 786 MHz. Selecting
`performance` must preserve numeric limits, own its changes and restore prior
governors. An unused higher OPP does not violate that contract:
[Linux 4.4 devfreq ABI](https://github.com/torvalds/linux/blob/v4.4/Documentation/ABI/testing/sysfs-class-devfreq)
defines the available-frequency list independently of configured min/max limits.
[dArkOSen README, e537892](https://github.com/djparentx/dArkOSen-R36S/blob/e53789200668ef1ed2a2df5960842aef9081114b/README.md)
documents optional 600 MHz GPU operation with a 520 MHz default. These are
build/configuration facts, not a universal dArkOS versus dArkOSen rule.

`ports/performance-governors.py` now checks configured min/max against the
advertised maximum and verified ceiling, allowing a higher unused OPP. Positive,
ordered limits, advertised governors, verified ceilings, all-domain prevalidation,
ownership, readback and exact restoration remain checked. The helper still writes
governors only. An active 600 MHz GPU cap retains safe firmware-policy fallback;
this fix does not opt into an unverified overclock profile.

RED–GREEN–REFACTOR evidence remains in ignored `.port-cache/governor-fallback/`:

- `capped-table-red.txt`: new installed-menu regression reproduces rejection using
  reporter's exact GPU table, limits and governors. Runtime starts under original
  governors instead of requested `performance`; observed failure is behavioral.
- `capped-table-green.txt`: minimal limit-check change passes; runtime observes
  all three `performance` governors while GPU limits remain 400/520 MHz. Runtime
  failure returns to frontend and restores every original sysfs value.
- `capped-table-regression-before-update.txt`: five retained failure/restoration
  checks pass; one old test still expects rejection of the now-supported table.
  Its fallback case now explicitly configures a 600 MHz cap.
- `capped-table-refactor.txt`: eight unprivileged ARM64 checks pass, including
  above-ceiling fallback, zero-limit quiet fallback, partial-write rollback,
  external-policy conflicts, journal ownership and killed-session restoration.
  Refactor adds a short comment explaining why advertised OPPs may exceed the cap.
- `capped-table-linux-regression.txt`: root ARM64 launcher/preflight suite runs
  84 checks, 83 pass and the permission-denied fixture skips. That fixture passes
  in the unprivileged eight-check run above, covering all 84 across both users.

Existing ARM64 Docker image reused with explicit `--platform linux/arm64`,
read-only source/data mounts, and no compilation. Current PortMaster templates,
first-hand SH3 report and comparable Cuphead source were checked again; prior
research findings above still apply. Documentation uses content/diff validation;
no executable behavior added by this report.

Changes remain local and uncommitted. No VM or physical connection, deployment,
package rebuild, publication or tracker update performed. Affected R36S still
needs installed-menu gameplay and frontend-return confirmation; no FPS claim.
