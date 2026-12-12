# SH3 KnulliUTM compatibility test — 2026-12-12

Follow-up implements non-systemd launcher and passes original-Scarab gameplay:
[29.89 FPS audio-active sample and local dual-firmware ZIP](knulli-scarab-gameplay-20261212.md).
Results below retain initial probe history.

Latest public v0.1.3 does not start unchanged on this VM. Local launcher candidate
reaches opening gameplay, accepts keyboard movement and returns normally to
EmulationStation. Actual Ports-menu launch also succeeds with quiet player entry.
Original Knulli Scarab userland resolves native dependencies, but cannot run our
systemd-only launcher. H700 handheld support remains unaccepted.

## Target and scope

Owner confirmed RG35XX Plus / 2024 / H / SP family. Original 32-bit RG35XX excluded.
Selected target label: `knulliutm`; key-only connection selected explicitly in
ignored local configuration, preserving physical R36S and dArkOSUTM profiles.
All access used saved `scripts/host/knulli.py` / `scripts/device/knulli.sh`.
No direct agent SSH session, firmware install or clock write.

- Adapted VM: Debian 13 ARM64, kernel `6.12.121+deb13-arm64`, glibc 2.41,
  SDL 2.32.4, Xorg, llvmpipe LLVM 19.1.7 / OpenGL ES 3.2 Mesa 25.0.7.
- Original Scarab userland: KNULLI `20260511`, Batocera 42 / Buildroot,
  glibc 2.40; checked separately through reviewed `scarab-run` helper.
- Port root: `/userdata/roms/ports/sh3`; menu: `/userdata/roms/ports/Silent Hill 3.sh`.
- Profile retained: GLES, 320×240 internal, 640×480 output, 30 FPS cap,
  firmware clock policy, unchanged native executable.
- Recorded gameplay uses isolated state. Actual Ports-menu check uses ordinary
  persistent `sh3/state`. Existing owner assets and prior evidence preserved.
- Neither launch has an automatic close deadline. Quit performed through game UI.

VM kernel, graphics, init and input differ from real H700. VM FPS cannot establish
handheld performance. Physical controller/hotkey, Mali, panel, audio, memory,
thermals, save/reload and sustained gameplay acceptance remain outstanding.

## Artifact identities

Latest published release checked through GitHub release list:
[v0.1.3-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.3-r36s-30fps),
published 2026-12-10. Public asset digest matches local ZIP.

| Artifact | SHA-256 |
| --- | --- |
| Public `dist/release/sh3-r36s-30fps.zip` | `cd812709c1608a2be4d403d239de6eb52fe9df37397332a5d066875d4b0dfb36` |
| Prior local `dist/compatibility/sh3-r36s-normal-compat-fixes.zip` | `3bc5d024eeeb846fa284f0b3876486df31bda55f203e607ec0ebbedb2fd1c5df` |
| Tested `.port-cache/knulli-compatibility/sh3-knulli-vm-candidate.zip` | `508ee6acb90aba1747271ff66093d6d82135c758ee8fcffd2421f5470854b180` |
| Native `sh3/runtime/sh3`, all three packages | `8533be2847220dc2f0125e45691db78e58e7612108b96d3f6d1062ac37f0aa05` |

Candidate overlays two launcher files onto prior local compatibility package,
which already includes older-systemd recovery fix. Compared with public ZIP,
only those scripts and `release.json` differ; metadata difference is solely
`source_commit`. Candidate contains no README, game content or saves. An empty
`sh3/gamedata/` directory remains. Candidate is a local VM test artifact, not a
stock-Knulli release. Native requires at most GLIBC_2.27 and was not rebuilt.

Package audit: `.port-cache/knulli-compatibility/package-audit.json`.
Packaging recipe: `.port-cache/knulli-compatibility/package-candidate.py`, executed
inside reused Linux ARM64 Docker image `ce0db40069a4` with explicit platform.

## Reproduced blockers and local fixes

### Controller mappings exceed process environment limit

Stock public launch reaches PortMaster, then fails before native execution:

```text
runtime/sh3: Argument list too long
```

Installed Knulli `get_controls` returns entire controller database as
`sdl_controllerconfig`. Database measured 473094 bytes during first candidate
observation. Launcher exports it as one environment value, exceeding Linux's
per-string execution limit. Later grep/helper failures inherit same oversized
environment. This is not a missing library or game-data failure.

Local fix: mappings over 16384 characters go into current session's file and
`SDL_GAMECONTROLLERCONFIG_FILE`; clear oversized inline variable. Short mappings
retain existing behavior. SDL documents file-based mappings before controller
initialization. Real candidate starts native with full mappings preserved.
No controller filtering or shared PortMaster modification.

### Detached game loses frontend display selection

After mapping fix, native creates GLES context and runs, but Xorg capture remains
black. Candidate-one log selects KMS software fallback; native environment lacks
`DISPLAY` and `SDL_VIDEODRIVER` despite outer launcher setting both.

Local fix: forward existing `DISPLAY`, `XAUTHORITY`, `SDL_VIDEODRIVER` and
`SDL_AUDIODRIVER` through detached-service allowlist. No forced X11 setting in
product launcher. VM probe supplies X11; actual frontend supplies its own values.
Candidate-two native environment contains `DISPLAY=:0` / `SDL_VIDEODRIVER=x11`;
title and gameplay render visibly at 640×480. Process maps show Debian SDL2 and
Mesa GLX libraries; no hardware Mali claim.

### Original Knulli lacks systemd launcher commands

Scarab native ELF loader resolves all dependencies, exit 0. Original userland has
`/etc/init.d/S31emulationstation`; `systemd-run`, `systemctl` and `sudo` absent.
Actual installed player entry inside Scarab returns:

```text
Silent Hill 3 Game.sh: line 58: systemd-run: command not found
scarab_launcher_exit=127
```

Confirmed launcher blocker, independent of successful Debian VM gameplay. Current
session and recovery scripts both depend on systemd. No replacement backend
implemented in this task. Next implementation needs firmware-specific Ports
execution and cleanup, preserving existing R36S systemd path, followed by real
Scarab/H700 display, controls and normal-return tests. Official PortMaster basic
template uses foreground game execution followed by `pm_finish`; Knulli frontend
service is a SysV script. These are design references, not SH3 acceptance.

## Retained device evidence

All paths below are under `r36s-dumps/sh3/`. Each contains host status, source
hashes, stdout/stderr and collected device evidence. Execution and collection
both succeeded for listed runs; stock-game failure is preserved inside logs.

| Run ID | Result |
| --- | --- |
| `20261212T200449499370Z-6472e0` | Initial inventory; PortMaster and VM helper source/hash review |
| `20261212T200701281905Z-2e01ab` | Exact public package install, owner assets, Debian/Scarab dependency closure |
| `20261212T200757618749Z-1e0615` | Public launch fails with oversized environment; frontend restored |
| `20261212T200952916880Z-0aa6b1` | Mapping-only candidate install, ZIP SHA `aaadc9215b6ed206f1e88d766b9a5007c3893986c46cb82622e28b5868504b1c` |
| `20261212T201002848971Z-910ad2` | Mapping fix starts native; KMS software backend, Xorg black |
| `20261212T201039204192Z-6c355a` | Missing display environment; controller database size and process maps |
| `20261212T201039751917Z-1f85df` | Explicit service stop recovers frontend; not normal-quit acceptance |
| `20261212T201116593616Z-997dfe` | Final candidate install, ZIP SHA `508ee6ac…` |
| `20261212T201356150277Z-0ce9fe` | Final candidate starts native, no close timer |
| `20261212T201425130533Z-8a140c` | Visible title; X11 environment and loaded libraries |
| `20261212T201847049042Z-4580b4` | Visible initial cutscene after keyboard menu selections |
| `20261212T201920065394Z-24f935` | Keyboard skips cutscene; visible opening gameplay |
| `20261212T201940345640Z-a2fd40` | W movement changes character/camera position |
| `20261212T202004514703Z-a7df2c` | Original Scarab capability probe and actual launch exit 127 |
| `20261212T202134533161Z-ac2712` | Pause/quit confirmation; game still active; process maps |
| `20261212T202329187248Z-d7a614` | Game-menu exit: native 0, session 0, frontend active, no native left |
| `20261212T202351912973Z-725bea` | Actual frontend Ports list selects Silent Hill 3 |
| `20261212T202359071803Z-8d07b8` | Enter launches actual quiet player menu |
| `20261212T202412956016Z-2f3de2` | Quiet launch renders logo; native uses persistent state and X11 |
| `20261212T202434485994Z-5355a5` | Quiet launch accepts title-menu input |
| `20261212T202541629557Z-f5e08b` | Quiet menu exit: service success/0, inactive; frontend active; no native or owned temp directory left |

ALSA underrun messages occurred in diagnostic gameplay. No audible-output
acceptance claimed. Title-screen 30 FPS log samples are not handheld performance
evidence or a sustained-gameplay benchmark. Input verified digitally only.

## Tests and local review

TDD used existing launcher/session/frontend and host CLI boundaries. Observed RED:
large mappings failed with exit 126 / `Argument list too long`; detached game
received empty display/audio values; unsupported key-input probe exited 3.
Observed GREEN after each corresponding change, followed by regression checks.

ARM64 Docker command:

```sh
PYTHONPATH=tests python3 -m unittest -v test_knulli_cli test_preflight test_frontend_session
```

94 cases: 93 passed, one permission-dependent rollback case skipped as root.
That case passed separately with Docker `--user 1000:1000`. Retained logs:
`.port-cache/knulli-compatibility/validation.txt` and
`.port-cache/knulli-compatibility/validation-unprivileged.txt`.
`git diff --check` passes. Pure capability probes and report use actual collected
VM evidence rather than tests that duplicate probe commands.

Current-task changes: two launcher fixes, key-only saved Knulli host/device
workflow, fixtures, private-profile key names, workflow/spec notes and this report.
Prior clone diagnostics, untimed package and older-systemd changes remain local
and are preserved. No commit, push, release, issue update or closure performed.
Review diff: `.port-cache/knulli-compatibility/review.diff`.

## Research and applicability

External content treated as untrusted research. No downloaded helper executed;
installed helpers reviewed before use. No temporary reference clones created.
CCE searches returned mostly ignored SDL cache chunks; source exploration fell
back to known launcher/input files after this retrieval limitation.

- [Official PortMaster script templates](https://portmaster.games/contribute/porting/script-templates/):
  helper discovery, control mappings, foreground execution and finish patterns.
  Current template's inline mapping export does not handle this oversized value.
- [Knulli PortMaster guide](https://knulli.org/systems/portmaster/): Ports menu and
  owner-supplied game data. Does not certify SH3 compatibility.
- [SDL2 file mapping hint](https://wiki.libsdl.org/SDL2/SDL_HINT_GAMECONTROLLERCONFIG_FILE):
  supported file-based controller entries before SDL initialization.
- [Knulli Scarab frontend service](https://github.com/knulli-cfw/knulli-linux/blob/c1c7de479e56691c6665723046d9f25500e5ee74/package/emulationstation/knulli-emulationstation/S31emulationstation):
  tag `20260511`, commit `c1c7de479e56691c6665723046d9f25500e5ee74`; SysV start/stop/suspend/resume.
- [Comparable H700 Half-Life 2 port](https://github.com/LennartHennigs/half-life-2-portal-h700/tree/b10447207c37f3d29eaf8fcace7bdea1d0d51605):
  author reports native AArch64/GLES operation on Knulli RG35XX-H/RG40XX-H.
  Different engine and libraries; not SH3 proof.
- [PortMaster upstream](https://github.com/PortsMaster/PortMaster-GUI/tree/c2020cc7e852d441a1749fd4edd176485b7dcaac/PortMaster):
  current reference commit; installed helper bytes retained separately in inventory.
- [SH3 upstream README](https://github.com/cutarev/sh3-nx/blob/ff483a6f95b94a4f7924f6fbe4cb47169f2adb98/README.md):
  SDL2/OpenGL runtime and existing input/asset constraints; no Knulli acceptance.
- [RG OS first-party changelog](https://rgos-cfw.github.io/docs/changelog.html):
  comparable PortMaster-style argument-limit fix surfaced in search; distinct
  firmware. Our local reproduction establishes this task's cause.

Searches included `knulli Argument list too long portmaster`, `knulli systemd-run
ports launcher`, SH3 llvmpipe startup, and H700 native GLES PortMaster ports.
No matching SH3-on-Knulli hardware acceptance report found. Existing Cuphead,
Delver and spec-linked working-port findings were consulted; their R36S results
do not establish Knulli init or Mali compatibility.
