#!/bin/bash
# SH3 project game menu; native Linux ARM64, persistent player state.
export SH3_MODE=game
export SH3_DIAGNOSTICS=${SH3_DIAGNOSTICS:-1}
if [ "$SH3_DIAGNOSTICS" = 1 ]; then export SH3_STATS=${SH3_STATS:-1}; fi
export SH3_PORT_ROOT=${SH3_PORT_ROOT:-"$(cd "$(dirname "$0")" && pwd)/sh3"}
export SH3_RUN_ID=${SH3_RUN_ID:-"$(date -u +%Y%m%dT%H%M%SZ)-$$"}
case "$SH3_RUN_ID" in ''|*[!A-Za-z0-9_-]*) echo 'Invalid run ID' >&2; exit 3 ;; esac
if [ "$SH3_DIAGNOSTICS" = 0 ]; then
    export SH3_CONTROL_DIR
    SH3_CONTROL_DIR=$(mktemp -d "/tmp/sh3-r36s-$(id -u)-${SH3_RUN_ID}.XXXXXX") || exit 3
    SERVICE_DIR=$SH3_CONTROL_DIR
    exec >/dev/null 2>&1
    output=(--property=StandardOutput=null --property=StandardError=null)
else
    SERVICE_DIR="$SH3_PORT_ROOT/runs/${SH3_RUN_ID}-service"
    mkdir -p "$SH3_PORT_ROOT/runs" || exit 3
    mkdir "$SERVICE_DIR" || { echo 'Service run already exists; preserving evidence.' >&2; exit 3; }
    output=("--property=StandardOutput=append:$SERVICE_DIR/stdout.txt"
            "--property=StandardError=append:$SERVICE_DIR/stderr.txt")
fi
run_limits=()
if [ "${SH3_PHYSICAL_CONTROLS:-0}" = 1 ]; then
    export SH3_INPUT_LOG=1 SH3_GL_BACKEND=gles SH3_SHOW=1 SH3_QUIT_AFTER=900
    unset SH3_STATS SH3_KEYS SH3_PEEK SH3_SHOT SH3_SHOT_EVERY SH3_PRESENT_DUMP
    performance_sampler=1
    if [ "${SH3_PHYSICAL_PROFILE:-0}" != 1 ]; then
        unset SH3_MONITOR SH3_PROFILE SH3_GPU_PROFILE
        performance_sampler=0
    fi
    printf 'scripted_input=0\ninput_log=1\nframe_capture=0\nperformance_sampler=%s\nquit_after_seconds=900\n' "$performance_sampler" \
        > "$SERVICE_DIR/physical-controls.txt"
fi
# Bound explicit diagnostics, allowing startup before game timer and report flush.
if [[ ${SH3_QUIT_AFTER:-} =~ ^[1-9][0-9]*$ ]]; then
    run_limits=(--property=RuntimeMaxSec=$((SH3_QUIT_AFTER + 90)))
fi
# Knulli's emulator launcher waits for foreground ports and owns frontend return.
# R36S needs its detached service because stopping its frontend kills child ports.
if ! command -v systemd-run >/dev/null 2>&1; then
    finish_foreground() {
        local status=$?
        trap - EXIT
        if [ "$SH3_DIAGNOSTICS" = 0 ]; then
            rm -rf -- "$SH3_CONTROL_DIR"
        else
            printf '%s\n' "$status" > "$SERVICE_DIR/exit-status.txt"
        fi
        exit "$status"
    }
    trap finish_foreground EXIT
    /bin/bash "$SH3_PORT_ROOT/preflight/ports/Silent Hill 3.sh"
    exit $?
fi
privilege=()
if [ "$(id -u)" -ne 0 ]; then privilege=(sudo -n); fi
environment=()
for name in HOME USER LOGNAME SHELL PATH LANG TERM XDG_DATA_HOME XDG_RUNTIME_DIR \
    DISPLAY XAUTHORITY SDL_VIDEODRIVER SDL_AUDIODRIVER \
    DBUS_SESSION_BUS_ADDRESS SDL_GAMECONTROLLERCONFIG_FILE DEVICE param_device HOTKEY \
    ANALOGSTICKS SDL_KMSDRM_DEVICE_INDEX SDL_KMSDRM_ORIENTATION SDL_KMSDRM_ROTATION \
    SH3_PORT_ROOT SH3_RUN_ID SH3_MODE SH3_DATA_DIR SH3_PACKAGE_DIR SH3_PREFLIGHT_HEADLESS \
    SH3_DIAGNOSTICS SH3_CONTROL_DIR SH3_QUIET SH3_DIRECT_PLAY \
    SH3_KEYS SH3_STATS SH3_GL_BACKEND SH3_SHOW SH3_QUIT_AFTER SH3_PRESENT_DUMP \
    SH3_SEED_SESSION SH3_SCENE_CACHE SH3_SCENE_OPTIONS SH3_SESSION_ISOLATED SH3_IMPORT_SESSION SH3_INTERNAL_RESOLUTION SH3_PEEK SH3_INPUT_LOG \
    SH3_SHOT SH3_SHOT_EVERY SH3_MONITOR SH3_PROFILE SH3_GPU_PROFILE SH3_FPS_LIMIT \
    SH3_PERFORMANCE_GOVERNORS SH3_SYSFS_ROOT SH3_SWAP_INTERVAL SH3_GPU_COUNTER_PAYLOAD \
    SH3_GL_TRACE SH3_GL_DRAIN SH3_GL_TRACE_COARSE; do
    if [ "${!name+x}" ]; then environment+=("--setenv=$name=${!name}"); fi
done
wait_options=()
if [ "${SH3_SERVICE_WAIT:-0}" = 1 ]; then wait_options=(--wait); fi
# Separate service survives frontend's KillMode=control-group; fixed unit prevents doubles.
# Older systemd rejects + in transient ExecStopPost; retain root recovery via this property.
"${privilege[@]}" systemd-run --unit=sh3-r36s-game --collect --property=Type=exec \
    --uid="$(id -u)" --gid="$(id -g)" --property="SupplementaryGroups=$(id -Gn)" \
    --property=PermissionsStartOnly=yes --property=KillMode=control-group --property=TimeoutStopSec=40 \
    "${output[@]}" \
    --property="ExecStopPost=/bin/bash \"$SH3_PORT_ROOT/preflight/ports/restore-frontend.sh\" \"$SH3_PORT_ROOT\" \"$SH3_RUN_ID\"" \
    "${wait_options[@]}" "${run_limits[@]}" "${environment[@]}" \
    /bin/bash "$SH3_PORT_ROOT/preflight/ports/game-session.sh"
exit $?
