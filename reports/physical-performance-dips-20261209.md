# Physical R36S FPS-dip investigation — 2026-12-09

> Publication update: owner requested release on December 9. See [v0.1.2 release record](release-v0.1.2-20261209.md) for published scope and validation. Local-only statements below describe original review stage; issue closure remains unapproved.

Gameplay FPS assessment passes owner December9 rule for tested lowest-profile
scenarios on physical R36S. Original22.5 observation is opening cutscene; true640
gameplay remains too slow, retained320 fallback meets measured FPS floor without
forced clocks. Shader first-use stalls and audio recoveries remain separately
reported. No Full port or whole-issue13/14 completion claimed. No publication,
commit, tracker write or closure authorized. Existing local changes preserved.

## Boundary and controls

Canonical spec AC07/AC08, issue13/14 bodies/comments and historical blockers6/9
reviewed. Installed launcher → game → clean frontend return remains boundary.
No test-boundary change. Physical RK3326 R35S/R36S, dArkOS11072026, Linux4.4.189,
AArch64 Debian13.6/glibc2.41/SDL2.32.4, Mali-G31 GLES3.2 v1.r13p0. Explicit
physical .env profile selected privately; saved VM profile preserved. Inventory
`20261208T223601899429Z-62d643` execution/collection0; helpers byte-match prior
review. All device access through saved scripts. No VM timing substituted.

Original native SHA256
`b4e7c7224a6b3af79de926b5e033895dcd07d831e5e9211172e58cf3177e587c`;
O2/non-LTO, release/no private shader samples. Frozen full package under
`.port-cache/performance-dips-20261209/runtime-current/`.
Task-start dirty-file snapshots/hashes under same task directory `before/` and
`before-hashes.json`. Baseline release ZIP preserved in `release-before/`,
SHA256 `d62ef82e371b8d50687e05700874c944ab5a4ded5ab91fe099166dba846c29a5`.

Normal CPU ondemand, GPU simple_ondemand, DMC dmc_ondemand; existing limits
1008–1512MHz CPU,400–520MHz GPU,528–786MHz DMC. No default governor/limit
changes. Diagnostics may explicitly select advertised performance governors,
retaining caps and restoring prior policies. No overclock, frequency-table,
voltage, driver/library or thermal-control changes.

Final FPS profile is320×240 internal /640×480 output,30FPS cap, Noise Effect Off,
Lens Flare Low, Shadow No and Blood Little. This is conditional lowest-profile
acceptance, not a promise for arbitrary user graphics preferences. Minimum
game-created data.sys SHA256
`c41256a3920705ed09996ceb11bb474c8e437de524eff52819c4adc782c573d0`;
UI labels independently checked in November15 research, loaded option/internal
size readbacks checked in each current route. Owner MuchBlood options remain
preserved; no preset or save overwritten by these isolated checks.

## Original symptom and corrected interpretation

Smoke `20261208T222033665104Z-60747d` logs24.3/22.5/27.5FPS around89–100s.
Image frame2280 shows scripted opening cutscene with blur/effects. Room210,
health100 and zero coordinates do not establish player control. Previous smoke
report corrected accordingly. Its ALSA underrun occurs after frame2940 at116.102s,
not startup. Backbuffer640×480 is deliberate output mode, independent of actual
internal3D320×240; a backbuffer-size bug is ruled out by source and per-frame
internal-size observations.

Original smoke uses fresh isolated state, rather than ordinary retained player
preferences/caches. Repeating it reintroduces first-launch work and NoiseOn
default; it is not representative warmed gameplay.

Full cold replay largest observed SDL completion gap is1.820582s at42.312s
(room227), below owner2s single loading-pause limit. Later75–120s analysis has
1.185195s maximum; do not confuse narrower window with full cold run. Park
checkpoint first-load maxima.752693s at640 and.733865s at320. These are individual
completion gaps, not total application startup or scene-loading duration.

Original smoke also had first10/every120-frame screenshots and concurrent
inventory. Screenshot overhead was plausible but cannot explain all slowdown:
no-image fresh replay below reproduces sustained dips.

## Current physical measurements

All run paths `r36s-dumps/sh3/<ID>/`. Same native and untuned governors unless
stated. Frame cadence measured at actual worker SDL swap completion, with producer
CPU, workerCPU, swap wall/nestedCPU, room/internal size and source identities.
No GPU queries, extra synchronization or screenshots. Producer/worker scopes
can overlap and must not be added as whole-frame time. SDL swap completion is
not direct physical-panel presentation timestamp.

| Run / window | Native/profile | Completion FPS | Complete1s/5s floor | p50/p95/p99/max ms |
| --- | --- | ---: | ---: | --- |
| `20261208T223710208850Z-42a57c`,75–180s | O2, warm room210 movement/combat route |29.98085|28/29.6|33.311/34.442/35.607/59.754|
| `20261208T224142682691Z-d1c898`,75–120s | O2, fresh defaults/cold application caches, original smoke keys |23.60046|1/4|33.683/55.509/62.629/1185.195|
| `20261208T225522885251Z-73fa1a`,75–120s | O2, same fresh defaults/keys, only application caches warm |28.15586|19/24.6|33.470/49.644/56.416/398.067|
| `20261208T230101430584Z-d84791`,75–120s | O2, same warm caches/keys, installed NoiseOff/MuchBlood options |28.94585|19/26.2|33.415/38.570/55.713/408.500|
| `20261208T230412891063Z-b20489`,75–120s | O3/LTO, same warm caches/keys/player options |28.61020|19/25.6|33.455/45.078/58.166/385.554|
| `20261208T230803128077Z-f93225`,75–120s | O2, same caches/options/keys, GPU-only performance governor |29.60014|20/27.8|33.340/34.793/38.178/374.779|
| `20261208T231138980794Z-bc5af7`,75–120s | O2, same caches/options/keys, CPU-only performance governor |28.61208|18/25.6|33.458/44.198/55.504/421.095|
| `20261208T231508089985Z-ce5e37`,75–120s | O2, same caches/options/keys, DMC-only performance governor |29.55895|20/28|33.368/34.468/45.292/350.381|
| `20261208T232405566503Z-a06e16`,75–180s | O2, minimum options, park gameplay, true640, GPU-only governor |24.40210|19/21.4|39.995/48.899/52.188/77.348|
| `20261208T232807560111Z-194398`,75–180s | O2, minimum options, park gameplay,320, automatic governors |29.95855|28/29.4|33.337/34.329/35.624/68.090|
| `20261208T233218326267Z-b4f874`,75–990s | O2, minimum options, hospital gameplay,320, automatic governors |29.82569|28/28.8|33.360/35.213/37.542/74.747|
| `20261208T234950738096Z-8ab909`,75–180s | O2, matched minimum options/park inputs,640, automatic governors |20.61040|16/17.4|46.704/59.497/61.855/87.822|
| `20261208T235445460041Z-b8fea9`,75–180s | O2, minimum options, mall gameplay,320, automatic governors |29.95170|28/29.6|33.354/35.003/36.808/47.455|
| `20261208T235858007936Z-9038cd`,75–180s | O2, minimum options, church gameplay,320, automatic governors |29.91616|27/29|33.342/34.689/36.432/52.540|

Four320 routes contain1230 complete one-second gameplay bins; none is25FPS or
below. Longest contiguous run at/below25 is0s. Matched640 park has all105 complete
seconds at/below25, sustained105s. Individual long frames still exist: hospital
maximum74.747ms, reported rather than hidden by average or one-second bins.
Derivation `.port-cache/performance-dips-20261209/gameplay-dip-durations.json`.

Warm route49 distinct sampled positions, room210, health100. Loaded handgun
ammunition falls6→3→2, reload0→10 with reserve30→20, then firing10→7→6:
shots/reload established through game memory, not replayed keys alone. Single
ALSA recovery occurs early around
13s before gameplay window, not inside measured75–180s. Fresh replay cold
loading227→210 around75–81s contains1.185/1.139/1.119/1.002/.911s completions,
corresponding workerCPU around.855–1.057s. Whole-run synchronous CompileShader
wait1.639s and LinkProgram wait7.810s show expensive first-use source compilation;
waits include prior queue work, not pure named-call cost. Later111.4/111.9s
frames include.263/.448s tails. Warm-cache contrast reduces source compilation
from142 shader/71 link calls to2/1, waits51.994/287.974ms, and loads71 program
records (25 eagerly built in65ms). Room210 begins73.530s versus76.570s cold.
Matched room-entry-relative13–21s window remains slow: cold23.124FPS/floor20,
warm24.654FPS/floor22. Thus shader compilation explains loading/first-use stalls,
but cannot explain all sustained cutscene deficit. Warm default still has one
398.067ms first-use tail around117s; no blanket claim all shaders cached.

Fresh90–98s actual per-second FPS20,24,24,25,23,25,22,24 reproduces sustained
original cutscene deficit below agreed25 floor. This is separate from loading.
Producer meanCPU28.76ms, worker20.19ms, swap13.64ms/nestedCPU.474ms. At113–120s,
completion30FPS, worker11.36ms and producer26.77ms: workload is scene-dependent.
Sampler538 samples in slow window,493 native; exact-build addr2line names
recomp_fp_round2471 samples, filter25, matrix19, integer conversion16. This
suggests compiler/CPU headroom candidate, not proof sole bottleneck.

Five-second monitor reads: GPU400MHz in every baseline/warm-route sample;
DMC528MHz except one786MHz sample per run; CPU scales1008–1512MHz. Slow startup
has only5/24 CPU1512 reads versus22/36 warm-route reads. No per-frame frequency
or continuous thermal assertion inferred. Max sampled SoC baseline76.153°C at
startup, later falls; warm route75.384°C. No observed sustained thermal collapse.

GPU-only intervention selects advertised performance governor while retaining
400/520MHz bounds; all24 monitor samples become520MHz. CPU remains automatic
(only8/24 max1512MHz samples), DMC mostly528MHz. Same room-entry-relative13–21s
cutscene improves26.309→29.862FPS, complete1s floor24→29; wider8–25s window
29.931FPS/floor29, p99=35.915ms. Producer28.821ms/worker19.670ms CPU remain similar
to controls while swap wall drops to10.190ms. This establishes GPU-clock/policy
sensitivity, not need for600MHz or proof that firmware load0 alone diagnoses
driver bug. Existing cap520MHz suffices for this measured cutscene. Warmed
first-use frame374.779ms at117s remains separate. Journal confirms GPU-only
change and exact simple_ondemand restore, no errors; bounds unchanged. No normal
player default change. Owner later clarifies cutscene-only dips do not block
acceptance; gameplay matters. Final gameplay runs retain normal device policies.

CPU-only follow-up holds1512MHz in all24 samples; GPU stays400MHz and DMC mostly
528MHz. Slow relative13–21s phase25.358FPS/floor24: no fix. Exact CPU ondemand
policy and1008/1512MHz limits restored. GPU-only gain therefore is not reproduced
by simply holding CPU high. Original60Hz game-clock / wall ratio82–110s remains
0.999987 under automatic and0.999975 under GPU-only; no observed simulation
speedup from governor comparison. This clock result is narrower than complete
movement/animation/audio equivalence.

DMC-only intervention also recovers slow phase: all24 DMC samples786MHz within
existing528/786 bounds, GPU400MHz throughout, CPU automatic. Relative13–21s
29.412FPS/floor28, wider8–25s29.557/floor28, p99=52.329ms. Thus memory-frequency
sensitivity contributes alongside GPU frequency; GPU-only is not unique cure.
It has better sampled tails than DMC-only, while CPU-only does not recover this
phase. This does not establish DRAM saturation or separate GPU execution from
display waits. DMC dmc_ondemand/limits restored exactly, no errors. No persistent
firmware or default player setting changed. Warm first-use350.381ms remains.

Fresh default Noise Effect=On (loaded aligned high byte1 at70E66CC/72D274).
Installed player data.sys matches independently UI-created NoiseOff/MuchBlood
preset at `.port-cache/play-ready/options-v2/player-options/settings/data.sys`,
SHA256 `73b1fcbcf48b49002d8a2c179505c0d6f0d365b18d60cde69f82b01602bf8c18`.
Smoke fresh defaults therefore differ from real player settings. Matched options
contrast increases room-entry-relative13–21s from24.654 to26.309FPS (floor22→24);
renderer72D274=0 confirms loaded NoiseOff, Blood2 preserves MuchBlood. Loading
entry remains essentially matched73.474s. No logged ALSA recovery. Whole75–120s
still has two24FPS seconds plus19FPS first-use second117, so not acceptance pass.
Options change is supported preset contrast; no claim Noise is its only changed
preference. Existing historical supported UI maps disp1/1 to Low flare/
No shadow; NoiseOff and BloodLittle lowest mapping verified independently in
November15 research. User-selected MuchBlood profile kept explicit.

True640×480 minimum-preset park gameplay still misses target even at existing
GPU520MHz cap:24.402FPS/floor19. Loaded renderer640×480, BloodLittle0,
NoiseOff0, low flare/no shadow readbacks verified. Thus full-resolution gameplay
is distinct from cutscene issue; conditional320×240 internal fallback remains
necessary for this artifact. Output stays640×480. Final320 checks use automatic
user policies, with no governor changes.

Minimum320 park repeat under normal policies passes measured gameplay floor:
29.959FPS, minimum1s28, first attack/loadout50–75s29.739FPS/floor27. Actual
47 changing live positions/52 observations, health100, handgun6→5→2→1→0,
reload10 with reserve30→20, then9→6. No ALSA recovery. GPU400MHz all36samples,
CPU ondemand, DMC528MHz34/36; no tuning journal created. Max sampled SoC71.666°C,
RSS312616kB. Frontend restored active, no game PID/mount, source hashes and
firmware libraries preserved. Existing monitor `/proc/<pid>/io` is unavailable
while same native PID retains valid stat/status/thread data. Saved io-capability
probe also finds `/proc/self/io` absent for both ordinary user and root, with
kernel config unavailable. This is missing target accounting capability, not
evidence wrapper exited or permission-only failure. No I/O attribution inferred.

Current640/320 park render-work counters support rendering/presentation
backpressure rather than resolution masking reduced game CPU work: producer
CPU29.929/30.001ms, workerCPU12.212/11.708ms, draws371/366 per frame and
queued buffer bytes140087/140128 per frame. Swap wall28.006/15.975ms, nested
swap CPU.663/.547ms; producer Present wait10.557/.280ms. These scopes overlap
and are not added as frame costs. Above45ms completions813/2562 at640 versus
7/3145 at320.640 uses GPU520 while320 retains400, a policy mismatch explicitly
limits pure resolution-only attribution; faster GPU did not rescue640. No
claim distinguishes exact GPU execution from driver/display synchronization.
Guest nominal60Hz clock / wall during moving75–180s windows is1.000063 at640
and.999990 at320. Stored `render-work-comparisons.json` and per-run
`simulation-clock.json`; physical listening/animation equivalence remains separate.

Matched automatic-policy640 repeat removes governor mismatch:20.610FPS/floor16
versus32029.959/floor28. GPU400MHz throughout both runs; DMC predominantly528MHz.
ProducerCPU29.766ms, workerCPU12.001ms, draws367/frame and140079 uploadbytes/frame
remain similar to320; swap wall35.717ms/nestedCPU.591ms and producer Present
wait18.417ms rise.35 changing positions/36 live observations, no gameplay audio
recovery; one initialization recovery. Max sampled70°C, all statuses0, frontend
restored, source/firmware preserved, no leftover PID/mount. This supports retained
320 fallback for this rendering/presentation workload without reducing game CPU
or changing device settings; does not identify a unique GPU stage or cover every
camera. Full-resolution remains explicitly rejected for steady30 gameplay.

Fifteen-minute hospital automatic-policy run retains455 live observations,
344 positions, room160 and at least5 positions per30s window. Health199.4 belongs
to checkpoint, not a100-health normalization. FPS window passes, but eleven ALSA
recoveries include five during measured gameplay, following sparse observations
84.509/211.248/301.777/358.065/374.055s. No recovery afterward through990s.
CPU ondemand1512MHz31/190 samples, mostly1296/1248/1200; GPU400/DMC528 throughout.
Max sampled72.5°C, finalRSS308860KiB and minimumMemAvailable546488KiB. No clock
change, failure, source alteration or cleanup leak. This is separate audio
limitation; frame result alone cannot certify sound continuity.

Hospital first/middle/last sustained windows75–375/375–675/675–990s remain
29.8274/29.8267/29.8237FPS, each complete1s floor28; no observed late-session FPS
collapse. Guest heap reaches221MB and then remains there through end; this route
does not show unbounded growth. Audio events are not explained by a broad FPS
drop: adjacent2.2s completion maxima42.358/38.451/38.273/35.788/50.306ms, not a
loading-scale rendering pause. Event timestamps remain sparse brackets.

Mall room18 and church240 minimum-profile automatic-policy routes also pass
sampled FPS floor:43/45 changing positions from52 live observations each.
Mall fourteen total ALSA recoveries include one after122.736s; thirteen occur
before measured gameplay. Church has none. Neither route proves handgun shots
from scheduled keys; park ammunition changes remain actual combat evidence.
Both return frontend, leave no native PID/mount, preserve source/firmware and
retain minimum settings; max sampled71.666/70°C. FPS and audio verdicts remain
distinct. Per-run `gameplay-checks.json`, `audio-events.json`,
`performance-summary.json` and hospital `sustained-thirds.json` retain derivation.

Audio follow-up ranks measurement/scheduler pressure, mixer callback deadline or
mutex contention, and backend buffering; none yet established. Current native
`src/win32/dsound.c` requests1024 stereo float frames at44100Hz and mixes under
SDL mutex, with guest notification events. No blind affinity/priority/buffer or
clock patch. Matched profiler-free990s comparison tests observer contribution.
ALSA playback XRUN means stream starvation, not proof game simulation slowed.
SDL2.32.4 source uses requested period with at least two periods; actual obtained
hardware buffer must be measured before claiming its size. `SDL_AUDIO_SAMPLES`
only applies when application requests zero, so cannot override current1024.
Official PortMaster FNA guide, SDL first-hand issue539 and current Cuphead audio
patterns concern other runtime/backend paths; no fix transferred. New queries:
PortMaster SDL ALSA underrun, R36S underrun occurred, SDL2.32.4 ALSA buffer/period.
No exact independent same-firmware SH3 cause found.

Profiler-free hospital repeat `20261209T000254483687Z-1cb412` completes990s,
with75–990s coarse cadence29.86865FPS, slowest observed60-frame interval28.35539.
455 live observations/336 positions in room160; options/native/seed hashes match
profiled hospital. First/middle/final coarse windows29.87796/29.86720/29.87376FPS,
guest60Hz clock /wall1.000026/1.000028/1.000021. No late-session decline. No
per-frame tail or fixed1s floor claimed from this profiler-free run.

Two ALSA recoveries still occur, after sparse184.525/347.292s observations;
none later through990s. Profiling therefore is not sole cause; difference11→2
events from single runs does not establish quantitative profiling contribution.
No fix retained for sound continuity and no new listening pass claimed. Separate
AC11 audio follow-up remains open; this does not change measured AC07 FPS verdict.
CPU ondemand, GPU simple_ondemand400MHz and DMC dmc_ondemand528MHz throughout
190 policy samples; max sampled69.615°C. Final RSS309336KiB,
minimumMemAvailable546688KiB, SwapFree495548→495520KiB. All execution/collection
codes0, source preserved, frontend active, no game PID/mount or firmware changes.

Profiler-free park combat repeat `20261209T002046672119Z-8c3b1b` uses exact
O2/minimum seed and180s plan.75–180s coarse cadence29.98589FPS, slowest observed
60-frame interval29.39735FPS;52 live observations/48 positions, health100.
Handgun6→5→2→1→0, reload10 with reserve30→20, then9 establishes actual firing/
reload. Zero ALSA recoveries, max sampled70.833°C, no profiler-frame CSV, all
execution/collection codes0, source/firmware preserved, no game PID/mount and
frontend active. Corroborates retained gameplay cadence without per-frame profiler;
profiled matched run above supplies tails and complete1s floor.

- https://raw.githubusercontent.com/libsdl-org/SDL/release-2.32.4/src/audio/alsa/SDL_alsa_audio.c
- https://raw.githubusercontent.com/libsdl-org/SDL/release-2.32.4/src/audio/SDL_audio.c
- https://www.alsa-project.org/alsa-doc/alsa-lib/pcm.html
- https://github.com/libsdl-org/sdl2-compat/issues/539
- https://portmaster.games/contribute/porting/engines/fna/
- https://github.com/wild1walker/portmaster-cuphead/releases

## Candidate build

Saved `python3 scripts/host/build.py --optimization O3 --lto --release` completed0,
evidence `.port-cache/builds/20261208T224720057369Z/`. Reused ARM64 Debian12
image `sh3-r36s-build:e6a3402e8f1b23bd`, IDf4367c32…; explicit linux/arm64.
All native source hashes equal original O2 package. Only compiler profile changes;
Cortex-A35, wrap/alias and FP semantics retained; no fast-math. Compile commands
confirm O3 and bounded flto2 plus fwrapv/fno-strict-aliasing. Candidate native
`372f365f921036450ecac614c4c81af9b6e6b0832bf1907e43eed7e788716b69`.
Local generated ZIP7818bb5a… is candidate, not published. Physical contrast
does not improve cutscene: room-entry-relative13–21s25.075FPS/floor23, versus
O2 options control26.309/floor24. Producer27.971ms, worker18.965ms in candidate
window. Different dynamic CPU clocks require caution, but no demonstrated
optimization gain; reject O3/LTO as explanation/fix of observed dip. Seven actual
ARM64 runtime/guest-memory/thread/timer/scene/pacing checks pass in93.767s at
`.port-cache/performance-dips-20261209/candidate-native-regression/`. These are
correctness checks, not physical-performance acceptance. Original O2 package and
then-original release ZIP restored after comparison; final refreshed local player
ZIP described below supersedes that temporary restore. Rejected candidate remains
isolated under build ID.

## Retained local player package

Old saved public ZIPd62ef82e… retains earlier clock-tuning launcher; it cannot
represent current preserve-user-policy requirement. Refreshed local ZIP using
existing `scripts/host/build.py:package_release` allowlist inside reused Linux
ARM64 Docker image, explicit platform and network disabled; frozen O2 native
unchanged. No compilation or new native candidate. Only allowlisted source files
mounted read-only, output directory writable; no .env/game data mounted. Initial
Docker tag inspect fails despite image listing; inspect/run by recorded exact
image ID succeeds, no new image created. Saved reproducible orchestration
`.port-cache/performance-dips-20261209/package-current.py`; source hashes, image,
native/ZIP identities and15 members recorded under `player-package/`.

New local ZIP SHA256
`f7982aee59112775a326f5b68af31ea745b7db73546f4ab5207518f1397e99c4`.
Checks confirm native hashb4e7c722…, current player/governor helper bytes,
release/no private shader samples and no game executable/assets/saves/caches.
Original public ZIP and rejected O3 variant retained separately. No publication.
All32 retained preflight/release-install checks pass in2.223s
(`retained-package-regression.txt`). Physical installation/public entry verification
passes in `20261209T002450141088Z-3bde75`: exact ZIP/native hashes above,
physical profile (not VM), launcher/native exit0, frontend restored, no game
process or mount,59 firmware hashes unchanged. All89 recorded game-data/state
paths remain identical under installer preservation check; supplied EXE content
hash unchanged. Both owned diagnostic root menus archived in `previous-release/`
and retired; ordinary player entry remains. Fresh120s installed-entry smoke uses
isolated defaults/screenshots, not representative gameplay acceptance. One ALSA
recovery follows sparse38.567s startup observation. Execution and all collection
codes0. This verifies player deployment/entry/cleanup separately from fixture pass.
Release installer now archives/removes only project-owned diagnostic root menus
after preservation checks, retaining foreign entries and symlinks. Observable
RED catches stale owned menu; GREEN and refactor keep assets/saves/evidence intact.
Full140-case workflow regression passes38.183s, one expected root/sysfs skip.
Unprofiled sustained plan separately observed unknown-scene RED, GREEN and3-case
refactor pass1.350s; no native mixer/pacing or player default changed.

## Reusable diagnostic work and validation

New startup-profile-320 scene replays exact original120s keys and actual internal
size/option observations. New --scene-cache copies only two measured caches;
--scene-options copies only game-created data.sys. Both restricted to isolated
fresh scenes with immutable hashes and source-preservation checks. No checkpoint
or player state imported. Governor diagnostics now permit isolated fresh scenes
as well as seeded scenes. Saved scripts own deployment, execution and collection.

Observed ARM64 Docker RED→GREEN→refactor cycles for scene deployment, cache-only
host/service/launcher replay, options-only replay and fresh governor diagnostic.
Logs `.port-cache/performance-dips-20261209/*-{red,green,refactor}.txt` and named
regression logs. Initial runner missing git rev-parse caused unrelated fixture
setup failure; corrected external git fixture and reran observable deployment/
preservation checks. Full102/104-case suite each had one unrelated20s timeout:
play-inspection --hash-data read full multi-GB owner assets. Other tests passed,
one root/read-only-sysfs expected skip. Bounded external asset filesystem fixture
with real input EXE then passes all104 tests in34.451s, with same single expected
root/read-only-sysfs skip (`diagnostic-fixture-regression.txt`). Fixture assets
only exercise workflow behavior; no game compatibility claim.
Additional startup-clean scene RED→GREEN→refactor passes; full105-case regression
passes in34.233s with same expected skip. New minimum-options/live-player
observation test first fails missing Blood readback, then passes after adding
four option readbacks to three acceptance routes; all46 device CLI checks pass
in18.105s. Matched180s gameplay-clean route then fails unknown-scene RED, passes
GREEN and3-case refactor regression; explicit plan retains checkpoint/key/options
observations while disabling frame/CPU profiler and GPU queries. Final107-case
launcher/device workflow regression passes in36.987s, same expected skip
(`gameplay-final-regression.txt`). Shell syntax, Python AST, scene JSON, diff
whitespace and private-artifact ignore checks pass. Existing installed-launcher
seam retained. Documentation/data analysis
do not change executable behavior; no TDD for report.

Unprofiled GPU-only repeat `20261208T231807316221Z-928983` uses same O2, warm71
cache records, player options and keys. Complete60-frame observations82–110s
average29.677FPS, slowest interval28.791FPS. Coarse cadence only, no frame-tail
claim. Zero ALSA recovery; all execution/collection codes0, source preserved,
GPU governor/bounds restored, no remaining game PID/mount, frontend active and
firmware libraries unchanged. Performance gain survives profiler removal.

CCE exact-source expansion/reindex unavailable (Chunk not found /0 indexedfiles);
search dominated ignored dump copies. Used known current paths after failed
retrieval. Not treating stale copies as current code.

## Research

Current official PortMaster template and first-hand same-port R36S startup report
reviewed; no independent matching FPS-dip cause found. Searches include SH3/R36S
stutter/FPS, Mali simple_ondemand/400MHz/load0, dArkOS CPU/GPU policies. No source
found proving this firmware governor broken; controlled device contrast required.
No external script executed or reference clone created.

- https://portmaster.games/contribute/porting/script-templates/
- https://www.reddit.com/r/R36S/comments/1yfwmm2/silent_hill_3_for_the_r36s_30fps/
- https://github.com/cutarev/sh3-nx/tree/ff483a6f95b94a4f7924f6fbe4cb47169f2adb98 — upstream documents first-use shader caching; different Switch ABI/driver, not hardware acceptance.
- https://github.com/cutarev/sh2-nx — comparable source architecture; no borrowed runtime fix.
- https://gcc.gnu.org/onlinedocs/gcc-12.2.0/gcc/Optimize-Options.html — compiler profile/LTO semantics, measured locally before retaining.
- https://github.com/christianhaitian/dArkOS — current firmware source entry; no unsupported governor diagnosis inferred.

## Verdict and remaining limits

Retain O2 binary and320×240 internal /640×480 output /30FPS lowest profile with
normal user policies. Four profiled areas pass complete1s gameplay floor; matched
profiler-free combat and15min movement corroborate cadence without frame profiler.
640 fails sustained gameplay; existing520MHz GPU cap does not rescue it. Original
22.5 cutscene slowdown is graphics/memory-policy sensitive; CPU-only/O3 changes
do not fix it. Owner excludes cutscene-only dips, so no forced performance
governor retained. First-use shader/cache stalls explain separate loading pauses;
largest observed1.820582s completion gap fits owner2s allowance, without claiming
whole-campaign loading coverage. Keep normal persistent caches rather than
mistaking repeated isolated fresh smoke for warmed gameplay.

Bounded AC07 FPS assessment passes, with p95/p99/max and dip durations reported.
It does not pass AC11 sound continuity: two recoveries persist in profiler-free
hospital, cause not isolated beyond ruling out profiler as sole cause. Broader
campaign, FMV, physical listening/controller and paired visual/UI/effect checks
remain separate. No whole-issue13/14 or Full port completion claimed. Changes
remain local/uncommitted; task-owned diff and raw derivations under
`.port-cache/performance-dips-20261209/`, original evidence retained per run.
Final post-install inventory `20261209T002845583655Z-3c7ac1` execution/collection0:
all9 CPU/GPU/DMC governor/min/max attributes equal pre-test inventory, no native
PID/mount, firmware hashes unchanged. Dynamic current DMC frequency differs,
consistent with preserved automatic policy; it is not configured-limit change.
Post-smoke inventory SoC77.692°C is separate from69.615°C maximum in profiler-free
hospital; neither snapshot nor successful exit certifies every thermal condition.
Per-run `policy-preservation.json` and task `acceptance-evidence.json` record final
checks. Device left with ordinary player entry and original policies/progress.
