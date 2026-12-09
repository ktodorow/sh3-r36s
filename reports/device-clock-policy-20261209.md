# Preserve user device clock settings

> Publication update: owner requested release on December 9. See [v0.1.2 release record](release-v0.1.2-20261209.md) for published scope and validation. Local-only statements below describe original review stage; issue closure remains unapproved.

Owner requests removing CPU/GPU/memory speed requirements and running game under
user's device settings. This supersedes narrower capped-table fix in
[prior report](governor-launch-fallback-20261208.md). Changes remain local and
uncommitted on `research`; no device connection, deployment or release update.

Subsequent owner-requested [physical smoke test](physical-gameplay-clock-policy-20261209.md)
installs local test copy, reaches live scene and confirms unchanged policies and
clean return. Initial implementation evidence below predates that deployment;
public ZIP remains unchanged.

## Scope and acceptance

Canonical [spec](../docs/specs/silent-hill-3-r36s.md), device-clock update and
AC03/AC13. Existing installed launcher → session → frontend test boundary remains
confirmed. Normal player launch must preserve governors and min/max limits during
game and after failure, including when recording is enabled or a tuning request
is inherited. Existing preview rendering/FPS preset stays unchanged.

Read #15 and every comment on blockers #7/#8/#12. Controls and persistence history
remain accepted; integrated FMV lifecycle #12 remains open. This standalone policy
change neither implements FMVs nor closes #15. No tracker mutation authorized.

## Change

- `ports/Silent Hill 3 Play.sh` explicitly clears governor selection for player
  sessions, including `SH3_DIAGNOSTICS=1`. No normal-launch sysfs governor access,
  tuning warnings, clock checks or new policy ownership journal.
- `ports/performance-governors.py` retains explicit research opt-in only. Removes
  CPU 1512 / GPU 520 / DMC 786 MHz ceilings, CPU hardware-maximum check and
  available-frequency/positive-bound validation. No frequency table is required.
  Min/max values are snapshots for external-change detection only. Helper still
  writes governors only, never numeric limits, OPP tables, voltages or permissions.
- Advertised-governor checks, all-domain prevalidation, run/boot ownership, locking,
  write readback, rollback and independent crash recovery remain. Existing pending
  recovery still requires resolution; this change does not discard owned state.
- Player README, canonical requirement and scripts guide describe new defaults.
  Release packager already sources `Silent Hill 3 Play.sh`; no packager change.
  Existing VM installation filter still supports older archives.

## RED–GREEN–REFACTOR

Reused `sh3-r36s-build:e6a3402e8f1b23bd`, image
`sha256:f4367c32d07811f7cb5bb3d993f991d14b0160e6d4ff29ee0d24ac281b189529`.
Every Docker invocation uses explicit `--platform linux/arm64`, read-only source
and owner-data mounts. Only Python/shell fixture runtime executes; no compilation.

Evidence under ignored `.port-cache/governor-fallback/`:

1. `device-settings-default-red.txt`: real player launcher switches all three
   fixture governors to `performance` during game, violating expected original
   `ondemand` / `simple_ondemand` / `dmc_ondemand` values.
2. `device-settings-default-green.txt`: clearing player selection passes new
   observation and retained quiet/default checks. Refactor documents intentional
   clearing and extends recording-on/inherited-request coverage.
   `device-settings-default-refactor.txt`: three checks pass. Missing tuning
   capability no longer produces normal-play warning or blocks game.
3. `device-settings-ceilings-red.txt`: explicit diagnostic skips tuning under
   higher CPU cap; runtime observes original governors, violating opt-in request.
4. `device-settings-ceilings-green.txt`: removing speed checks passes diagnostic
   and four retained rollback/conflict cases. Refactor keeps one limit snapshot,
   documents firmware ownership and verifies CPU 1800 / GPU 600 / DMC 900 MHz
   fixture caps plus zero devfreq minima without changing them.
5. `device-settings-refactor.txt`: seven checks pass, including partial-write
   rollback as unprivileged user, killed-session restoration, external policy
   conflict and foreign ownership.

Final evidence under ignored `.port-cache/device-settings/`:

- `linux-root-init-regression.txt`: 90 launcher/preflight/release-install checks,
  89 pass and permission-denied fixture skips as root. That fixture passes in
  unprivileged seven-check run above, covering all 90 cases across both users.
- Initial combined runs without Docker `--init` hit existing release installer's
  process-preservation guard after crash fixtures. `isolated-release-install.txt`
  passes alone; enabling Docker init reaping makes complete root run pass.
  Unprivileged broad run also hits existing mock-sudo UID assumption in inventory;
  same inventory check passes under root. Product/test setup for those cases was
  not changed by this task.
- `review.patch`: diff against saved local starting files, preserving prior work.
  Four unrelated modified implementation/test files match saved baseline hashes.
- Shell syntax and `git diff --check` pass. Docs use requirements/link/diff checks;
  executable TDD does not apply to prose changes.

Re-run main suite from repository root:

```sh
python3 .port-cache/device-settings/run-tests-root.py linux-root-init-regression test_frontend_session test_preflight test_release_install
```

## Research and applicability

Rechecked current [official PortMaster Basic template](https://portmaster.games/contribute/porting/script-templates/),
[first-hand SH3 startup failure](https://www.reddit.com/r/R36S/comments/1yfwmm2/silent_hill_3_for_the_r36s_30fps/),
and [Cuphead launcher at 44a9db45aed325051ecac386f0ebd2ed0c354dc5](https://github.com/wild1walker/portmaster-cuphead/blob/44a9db45aed325051ecac386f0ebd2ed0c354dc5/pm/cuphead/Cuphead.sh).
Official Basic template has no per-game clock-speed contract. Reporter reproduces
old SH3 rejection before native startup. Cuphead provides lifecycle precedent;
its engine, setup clock policy and ABI-specific workarounds do not transfer.
SH3/SH2 lineage and Delver findings reviewed through full spec-linked research;
neither reference proves this project's firmware compatibility or FPS.

Searches: `site:portmaster.games/contribute/porting/script-templates "Basic" "pm_finish"`,
`"Silent Hill 3" "unverified frequency" R36S`,
`site:github.com/wild1walker/portmaster-cuphead "Cuphead.sh"`.
External content treated as untrusted research; no downloaded script executed.
CCE returned mostly stale ignored copies, so known edit paths read directly.
No reference clones created.

## Limits

Fixtures verify launcher behavior and policy preservation. Physical firmware,
governor behavior, game performance, frame pacing and thermals need handheld
acceptance; no FPS result claimed. Existing public ZIP and installed device files
remain unchanged. Separate player/research policies are intentional: research
governor changes still require explicit opt-in.
