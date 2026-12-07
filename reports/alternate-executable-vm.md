# Alternative executable VM trial — 2026-12-07

Retained-import compatibility patch boots original and supplied alternative
executables with same native player. Separate low-resolution fade fix removes
confirm-triggered diagonal drift. Baseline failure and RED/GREEN evidence below;
final clean release validation recorded in publication section. No EXE hash
whitelist or claim of arbitrary executable compatibility.

## Input identity

| Input | Bytes | SHA-1 |
| --- | ---: | --- |
| Previously used `sh3.exe` | 3,338,240 | `d851669ef609b3164e3581aa8dcfbfaec866cb79` |
| Alternative `sh3.exe` | 4,939,777 | `db37e5545d7d5eed7e92abd4e0b9a4f77bbdad47` |

Original SHA-256: `a51f956bd5be21fd704c4d19cf0674a175d002081da43b1d377be83226c36e5e`.
Alternative SHA-256: `2c512253fbef95219513dcb7127b8c127cd14f1a73f9cd21689224a66b3c8ae7`.

All 79 actual `data/` files match prior source byte for byte by SHA-256. Prior
source alone contains `data/.DS_Store`. Alternative source contains 80 game files,
5,213,602,848 bytes including executable. All 80 hashes match after trial.

PE entry points differ: original `0x00662A6E`, alternative `0x071F9BF7`.
Alternative also has additional/different sections and import layout. Identity
trial did not patch, unpack or rebuild source executable. Later native builds
patch an ignored analysis copy; owner originals stay unchanged.

## Target and fixed runtime

Confirmed dArkOSUTM: Debian 13 trixie, AArch64,
`6.12.118+deb13-arm64`, glibc 2.41. Renderer reached by control run:
llvmpipe LLVM 19.1.7, OpenGL ES 3.2 Mesa 25.0.7-2+deb13u1.

Both trials use `dist/release/sh3-r36s-30fps.zip`, native executable SHA-256
`8ddd69647492f11e9763c89f559bff54c676c6ab2b7cc5bdb0760735ecdca492`,
release source commit `dc18e2921b5584b69726155b2b73ed3046977167`.
Settings: 320×240 internal, 640×480 output, 30 FPS cap, isolated player state,
scripted keys, sparse screenshots, 120-second orderly-close deadline.

Saved host/device workflow selects source using existing `SH3_DATA_DIR` support.
Alternative files stay in run-owned `payload/asset-upload/`; installed original
`gamedata/` remains available for control. Private source selection restored after
upload. VM-specific menu omits handheld governors and uses frontend Ports wrapper.
No shared firmware library changes. These first trials used existing binary;
compatibility candidate described below uses a new Docker ARM64 build.

## Observed results

| Run | Source | Native exit | Frontend restored | Game left running |
| --- | --- | ---: | --- | --- |
| `20261207T143109772962Z-58407b` | Alternative | 1 | yes | no |
| `20261207T143159342391Z-a06775` | Original control | 0 | yes | no |

Alternative `launcher/stderr.txt`:

```text
loaded /roms2/ports/sh3/runs/20261207T143109772962Z-58407b/payload/asset-upload/sh3.exe: entry 071F9BF7, 65 imports without a bridge
FATAL: indirect call to non-code address 002AECA4
```

Alternative preflight accepted executable presence and 79 assets. Saved smoke
wrapper returned 3 for failed native execution; execution and collection statuses
are separate. Device, launcher and service evidence collection all succeeded.

Control loaded `/roms2/ports/sh3/gamedata/sh3.exe`, entry `00662A6E`, and created
640×480 drawable. `launcher/shots/frame02640.ppm` shows rendered game scene;
`control-frame02640.png` is local format conversion for review. Deadline exit and
frontend cleanup succeeded. Successful visible run therefore used original EXE.

Local evidence root: `r36s-dumps/sh3/`. Each run above contains
`device/smoke-result.json`, `launcher/stderr.txt`, `service/stderr.txt` and sanitized
`target-identity.json`. Alternative run additionally contains
`game-source-identity.json` and `source-preserved.json`. Fresh reviewed inventory:
`20261207T142652918537Z-6546d1`; pretrial installed-file inspection:
`20261207T142715470539Z-b16a83`.

Identical asset hashes mean this trial adds no evidence for a different data
layout. No full campaign, performance, or physical R36S acceptance claimed.

## Diagnosed call and compatibility patch

Compiled CRT entry is `0x00662A6E`. First external call, instruction
`0x00662A8E`, reads original IAT slot `0x0068A06C` and returns to `0x00662A94`.
Intended function is **`KERNEL32.dll!GetVersionExA`**, Windows OS-version query,
already implemented by `src/win32/kernel32.c`.

Both files retain raw `0x002AECA4` in that original slot. This is RVA of import
hint/name record, not function address: string at image base + RVA + 2 is
`GetVersionExA`. Baseline loader binds only active PE import directory. Original
directory RVA is `0x002AE730`; alternative redirects it to `0x06EF2000`.
Alternative active `GetVersionExA` slot is `0x072F2608`. Thus loader binds new
slot while statically compiled code reads old, unbound slot. Fatal guard correctly
rejects import-name RVA as code.

Local byte comparison: `.rdata`, `.data` and `.data1` have identical bytes and
virtual addresses. `.text` differs in 24,565 of 2,658,304 bytes. Original imports:
242; alternative active imports: 286. All original API names occur in alternative
active table. Full local comparison, including section hashes and slot maps:
`.port-cache/alternate-input-20261207/layout-comparison.json`.

Patch generates original slot/value/name metadata during existing Docker build.
After binding active imports, loader restores retained original slots only where
raw value and retained import name match compiled source. Already-bound slots
and nonmatching layouts remain untouched. No single-address skip, fatal-guard
removal, EXE replacement or source-file modification. Static compilation still
uses identified original executable. This supports import-layout variations;
changed game logic/address layouts may require separate generated code.

Future inputs use same automatic structural path, regardless of hash. No
alternative SHA-1/SHA-256 appears in runtime patch and no new hash allowlist is
needed. Original EXE's imports are already bound and skipped. A previously unseen
EXE with matching retained imports gets same repair; hash differences alone say
nothing about layout compatibility. Arbitrary changed code, relocated game
globals or encrypted embedded tables are outside proven coverage. Do not select
fallback merely from hash mismatch or turn invalid pointers into skipped calls.

Fresh inventory `20261207T144610312451Z-b312dd` confirms selected VM identity and
byte-identical reviewed PortMaster helpers. Repeated baseline alternative run
`20261207T144702085979Z-f5ddd7` reproduces fatal `002AECA4`, native exit 1,
successful collection and frontend recovery. New smoke provenance records actual
alternative SHA-256 and confirms executable unchanged. Real launcher regression
`ExecutableCompatibilityEvidenceTests` observed RED on native exit 1 versus 0.

Candidate build evidence: `.port-cache/builds/20261207T144815730510Z/`.
Reused pinned Linux ARM64 Docker image, O2, non-LTO, no diagnostic shader samples.
Source base `6344cf876f9abf66e52dc98bc04fada46bfdeac5` plus local changes. Candidate
native SHA-256 `5aa4100a744ac01096ffee5a662e45dd87387ef986781b083a9f71b57f97c5d3`;
ZIP SHA-256 `c4be8aa2884fedf8ed67e1d09bf942e3815ade2f8bc9772767ef15357b82af17`.
Local package: `dist/release/sh3-r36s-30fps.zip`. Original release ZIP preserved at
`.port-cache/alternate-input-20261207/original-player.zip`.

Patched alternative run `20261207T145646555697Z-8f9926` passes same real launcher
regression: native and launcher exit 0, all collection stages 0, original
alternative EXE hash unchanged, frontend restored, no game process left. Loader
logs `restored 242 compiled import slots from retained import names`. Last capture
`launcher/shots/frame03480.ppm`, converted to `alternative-frame03480.png` for
visual review, shows Heather at Lakeside entrance with rabbit bench/sign and
rendered scene. Drawable 640×480, internal 320×240, same llvmpipe runtime. Orderly
close triggered by saved 120-second deadline. ALSA underruns occur in log; this
startup test does not certify audio or performance. No later fatal observed.

Original regression `20261207T145917265423Z-dfded0` passes with **same native
SHA-256**. Original source SHA-256 unchanged, native/launcher exit 0, all collection
stages 0, frontend restored and no game left. No retained imports restored because
normal active-table binding already covers original slots. Visually reviewed
`control-frame03480.png` shows same Lakeside entrance scene. Both actual runs pass
`ExecutableCompatibilityEvidenceTests`; this completes RED → GREEN for tested
compatibility slice. Refactor review retained small metadata generator/loader
boundary without further runtime changes. Other EXE variants remain untested.

Runtime/build patch for local review:
`.port-cache/alternate-input-20261207/runtime-compatibility.diff` (tracked runtime
and CMake/native changes plus new import generator). Workflow/test/documentation
changes available in local worktree; earlier unrelated uncommitted changes kept.

## Local changes and checks

Extended existing uncommitted release workflow with `--trial-game-data`, isolated
source forwarding and archive exclusion for uploaded owner assets.
`--trial-game-run` reuses earlier isolated upload without another 5 GB copy.
Smoke records actual EXE SHA-256 and checks preservation after exit. Behavior
tests cover selected source, preservation of installed data, log-only asset
archiving and reused upload. Existing release-install work and unrelated edits
preserved.

Each new behavior observed RED before implementation, then GREEN; refactor review
retained simple existing boundaries. Validation:

```sh
python3 -m unittest tests.test_release_install tests.test_device_cli tests.test_build_cli -q
SH3_REAL_BUILD_TESTS=1 python3 -m unittest tests.test_build_cli -q
bash -n scripts/device/run.sh scripts/device/archive-evidence.sh
git diff --check
```

54 unique host tests passed across these commands: initial suite 51 passed and
3 optional Docker fixtures skipped; subsequent 9-test build suite passed all,
including those 3 real ARM64 Docker fixtures. Two real VM evidence regressions
also passed. Actual VM runs provide runtime evidence; fixtures establish
workflow behavior only. Report-only change uses factual/evidence review, no TDD.
Initial review kept changes local; owner subsequently approved publishing and
closing this task, then requested clean `dev` and tagged public ZIP. No existing
issue selected for this ad hoc compatibility test; broader open full-port issues
are outside closure scope.

## Reference checks

Current official [PortMaster SDL2 templates](https://portmaster.games/contribute/porting/script-templates/)
and [packaging guide](https://portmaster.games/contribute/porting/packaging/) support
launcher/data separation. Upstream static-recompilation description helps interpret
executable sensitivity; it does not prove exact cause of this crash.

Repository HEAD identities checked on 2026-12-07; README paths reviewed as research:

- [sh3-nx README](https://github.com/cutarev/sh3-nx/blob/ff483a6f95b94a4f7924f6fbe4cb47169f2adb98/README.md), commit `ff483a6f95b94a4f7924f6fbe4cb47169f2adb98`.
- [sh2-nx README](https://github.com/cutarev/sh2-nx/blob/7e69609f3a063fbe24c41d6aa560f14ede578746/README.md), commit `7e69609f3a063fbe24c41d6aa560f14ede578746`.
- [PortMaster Cuphead README](https://github.com/wild1walker/portmaster-cuphead/blob/44a9db45aed325051ecac386f0ebd2ed0c354dc5/README.md), commit `44a9db45aed325051ecac386f0ebd2ed0c354dc5`; launcher/data pattern only, different runtime.

Searches included `site:github.com/cutarev/sh3-nx "indirect call"`,
`"sh3.exe" "db37e5545d7d5eed7e92abd4e0b9a4f77bbdad47"`,
`site:github.com/cutarev/sh2-nx "exe" "version"`, SH3 different-EXE issues,
and official PortMaster user-data templates. No matching first-hand report or fix
for this hash/fatal address found. No external script downloaded or executed.

Additional blocker research found primary
[SH3 Quest VR import metadata](https://github.com/moistman42069/SilentHill3-Quest-VR/blob/fe6c14b59c3904dce0a5bc612a7abb9008133987/tools/exe_ref.py)
and [runtime loader](https://github.com/moistman42069/SilentHill3-Quest-VR/blob/fe6c14b59c3904dce0a5bc612a7abb9008133987/src/runtime/rt_core.c),
commit `fe6c14b59c3904dce0a5bc612a7abb9008133987`. It preserves compile-source
import metadata and selected embedded `.text` data for protected EXE variants.
This independently supports import-layout diagnosis and identifies possible
later embedded-table risk; Android/Quest claims do not establish this port's
ABI, VM or hardware acceptance. Read source through primary URLs only; no clone,
downloaded helper execution or copied implementation. Our patch restores imports
from locally generated metadata; it does not yet restore embedded code data.
[Microsoft GetVersionExA documentation](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-getversionexa)
confirms function purpose. Official
[PortMaster porting guide](https://portmaster.games/contribute/porting/what-can-be-ported/)
and current SDL templates reviewed again before runtime change.

CCE session recall/context retrieval timed out repeatedly. Known current files
reviewed directly as fallback; stale search results were not treated as source.
Final decision/code-area recording failed with `Transport closed`; report retains
findings locally.

## Confirm-triggered diagonal transition regression

Owner reported image sliding toward bottom-right when confirming menus instead
of remaining anchored during fade. Existing AC06 covers fades; existing installed
launcher → game → frontend boundary remains unchanged. Objective: preserve image
position during fades at published 320×240 internal / 640×480 output. No change
to fade timing, input mapping, frame cap or selected quality profile.

Saved `menu-fade-320` and `menu-fade-640` scene plans replay identical fresh
24-second confirm sequence, capture every second frame, isolated state, original
EXE and same native `5aa4100a…`. Actual captured stage is publisher-logo fade;
title/difficulty menu is not reached within this short probe. Runs:

- `20261207T151251060043Z-a3acff`: 320×240 internal, 640×480 output. Logo
  centroid moves 25.05 output pixels while over 92% of detected logo remains.
- `20261207T151330005064Z-e503a3`: 640×480 internal/output, matched control.
  Logo remains anchored. Both runs exit and collect successfully.

`FadePositionEvidenceTests` examines actual 640×480 PPM outputs during same
confirm-triggered fade, tolerating four pixels of raster/threshold variation.
Observed RED on 320 probe (`25.0px` translation), GREEN on unchanged 640 control.
No synthetic frame fixtures or renderer internals establish this result.

Ranked hypotheses after reproduction: repeated frame-blend pixel alignment,
internal/output size mismatch, framebuffer capture artifact. Failure limited
to 320 profile supports resolution-sensitive pixel sampling. Original EXE also
reproduces; alternate import table is not required. Earlier settled-scene
comparisons did not measure dense transition frames. Older 640 profiles avoiding
this symptom is supported by control, not a complete historical bisection.

Primary first-hand report
[WidescreenFixesPack #285](https://github.com/ThirteenAG/WidescreenFixesPack/issues/285)
describes same bottom-right sliding; contributor identifies `PixelationFix` as
correction. Full issue and all comments reviewed. Historical implementation:
[dllmain.cpp, commit 25d38664a817e2f713ae6116b7600247e44b3811](https://github.com/ThirteenAG/WidescreenFixesPack/blob/25d38664a817e2f713ae6116b7600247e44b3811/source/SilentHill3.WidescreenFix/dllmain.cpp),
lines 332–388, adjusts final/blend quad far edges by half pixel. Current
[Widescreen.ixx, commit 55df271e7e7f25831becc7e69f86617d43e9837a](https://github.com/ThirteenAG/WidescreenFixesPack/blob/55df271e7e7f25831becc7e69f86617d43e9837a/source/SilentHill3.FusionFix/Widescreen.ixx)
also aligns present quad near edges. These Windows fixes are research references;
actual GLES test determines applicability. Current official PortMaster packaging
and SDL templates plus Cuphead reference checked again; no engine-specific SH3
transition fix found there. No external helper executed.

First narrowed candidate byte patches original frame-blend coordinate stores at
`0x41C0D6` and `0x41C0F4` through existing manual-cave mechanism. Both near and
far edges of feedback quads align at half pixel. Preserves native dimensions,
texture coordinates, blending and fade clocks; consumes original two x87 values
per replaced instruction span. Does not change global shader coordinates or
unrelated final-present quad. Private source EXE remains untouched.

First narrowed candidate `fd7150f08c2f2939861ab24b50b0615f88b3b1f5b8d7b4f1c55bb22fbdb9cbec`
was built in `.port-cache/builds/20261207T151644816624Z/`. Repeat
`20261207T152459649995Z-a9df97` still fails regression: drift 18.83 pixels.
Thus correcting blend stores alone is insufficient; final image-copy quad also
participates in feedback. Candidate rejected, no release published from it.
Follow-up adds upstream's third site at `0x426121`, including near-edge alignment,
through manual cave `0x401EC8`. Preserves original EDX/EAX width bits and consumes
one original x87 height value. No global shader offset changed.


Final correction build `.port-cache/builds/20261207T152625368681Z/` succeeds in
same reusable Linux ARM64 Docker environment, O2/non-LTO, diagnostic samples OFF.
Native SHA-256:
`b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`.

- **GREEN 320:** `20261207T153415387815Z-387f44`, maximum visible logo-centroid
  drift **0.1894 output pixels** versus 25.05 baseline; regression threshold 4.
- **GREEN 640 control:** `20261207T153455862112Z-1c7015`, same final native;
  dense fade regression passes, maximum drift 0.1571 output pixels, without
  changing resolution or fade clock.
- Both real runs exit and collect successfully, source remains unchanged.
  Reviewed 15.5-second logo capture remains centered; later capture shows title
  menu, confirming scene progression. Earlier short-probe stage description
  applies to baseline observation, not a claim that every transition was measured.

Refactor review checks replaced instruction spans, x87 pop counts, preservation
of final-copy width register bits and non-overlapping manual cave addresses.
Small existing manual-replacement boundary retained; no further runtime change.
Both final dense regressions stay GREEN. Final host suite: 54 tests, 51 passed,
3 optional Docker fixtures skipped; earlier explicit real-Docker run passed all
9 build tests including those 3. Shell syntax and diff whitespace checks pass.

## Clean dev and release artifact

Clean `dev` commits `eac1925` (retained imports) and
`ae3b6d2f47c0640261d42fb6bd69af749e5512aa` (anchored fades) contain runtime/build
changes and player/developer guidance. Tests, reports, research and saved device
workflows stay on `research`; unrelated local inspection edits stay uncommitted.
Clean dev Docker build `20261207T150807727764Z` already produced byte-identical
compatibility-only native `5aa4100a…` before transition correction.

Final Docker candidate was built from recorded research snapshot. Compared all
96 tracked clean-dev runtime/generator/assets/build-input files against recorded
snapshot hashes; all match. All 69 compile units are accounted for (generated
units refreshed from final build). Packaged **same tested binary** through dev's
existing allowlisted `package_release`, without second compilation. Provenance:
`.port-cache/release-publish-20261207/final-source-provenance.json`.
`release.json` identifies exact matching clean dev source commit above; this is
not a claim of a separate final Docker invocation after dev commit.

Final ZIP `sh3-r36s-30fps.zip`: 9,187,060 bytes, SHA-256
`d62ef82e371b8d50687e05700874c944ab5a4ded5ab91fe099166dba846c29a5`.
Audit: exactly 15 allowlisted files, valid ZIP CRCs, native ELF64 little-endian
AArch64, native digest matches metadata, diagnostic samples disabled, no host
user paths. No original EXE/data, saves, caches, private config, debug symbols or
deployment/research tools. Owner supplies PC EXE/data and full
[PortMaster installation](https://portmaster.games/installation/installing-portmaster/).
Manual GitHub release package, not an official PortMaster catalog submission.


Final clean-ZIP alternative run `20261207T153619457416Z-83904f` passes actual
`ExecutableCompatibilityEvidenceTests`: native/launcher exit 0, all collection
stages 0, source SHA-256 unchanged, frontend restored, no remaining game process.
Native hash matches release metadata `b4e7c722…`; loader restores 242 retained
imports. Visually reviewed `final-scene.png` / raw `frame03480.ppm` shows Heather
at Lakeside entrance after scripted new-game progression. This is same final
ZIP intended for tag; VM-only launcher adaptation leaves ZIP itself unchanged.


Final clean-ZIP original control `20261207T153832799095Z-627936` passes same
actual regression and uses identical final native digest. Native/launcher and
all collection stages exit 0; original EXE hash unchanged, frontend restored,
no remaining game process. Visually reviewed final frame reaches same Lakeside
entrance. No retained import restoration required for original active table.
These two final smoke runs plus both final dense fade regressions establish
requested VM acceptance for scoped compatibility/fade update. They do not pass
physical R36S, full campaign, sustained frame pacing, or original FMV criteria.


## Publication verified

Published [v0.1.1-r36s-30fps](https://github.com/ktodorow/sh3-r36s/releases/tag/v0.1.1-r36s-30fps)
as public preview (not draft). Annotated tag and remote `dev` both resolve to
[ae3b6d2f47c0640261d42fb6bd69af749e5512aa](https://github.com/ktodorow/sh3-r36s/commit/ae3b6d2f47c0640261d42fb6bd69af749e5512aa).
Downloaded both release assets afresh; ZIP and SHA256SUMS match tested local
package byte for byte. Downloaded archive passes CRC/member/ELF/metadata audit;
GitHub asset digest also matches `d62ef82e…`. Local published copy available at
`dist/release/sh3-r36s-30fps.zip`. Download audit stored at
`.port-cache/release-publish-20261207/published-audit.json`.

Broader issues #10–#19 remain open. Scoped compatibility/release closeout records
this report, published commits and release evidence; no full-port closure claimed.
