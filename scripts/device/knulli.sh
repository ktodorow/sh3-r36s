#!/bin/bash
# Saved VM-only deployment, launch and evidence collection; no clock changes.
set -u
action=$1
run=$2
case "$run" in /userdata/roms/ports/sh3/runs/*) ;; *) exit 3 ;; esac
mkdir "$run/evidence" || exit 3
evidence="$run/evidence"
finish() {
    local code=$?
    printf '%s\n' "$code" > "$evidence/exit-status.txt"
    tar -czf "$run.evidence.tar.gz" -C "$evidence" .
    exit "$code"
}
trap finish EXIT
exec > "$evidence/stdout.txt" 2> "$evidence/stderr.txt"
copy_game_evidence() {
    local path=$1
    [ -d "$path" ] || return 0
    # Scarab normally runs as root; leave source saves and modes untouched.
    sudo -n cp -R "$path" "$evidence/" || return 3
    sudo -n chown -R "$(id -u):$(id -g)" "$evidence/$(basename "$path")" || return 3
}
case "$action" in
scarab)
    scarab-run /bin/sh -c '
        printf "== Original Scarab userland ==\n"
        cat /etc/os-release
        for tool in systemd-run systemctl sudo python3 bash; do command -v "$tool" || true; done
        ls -l /sbin/init /etc/init.d/S31emulationstation /dev/mali* /dev/dri/* 2>&1
        printf "== Graphics libraries ==\n"
        find /usr/lib /lib -maxdepth 2 \( -name "*SDL2*" -o -name "*EGL*" -o -name "*GLES*" -o -name "*GLX*" -o -name "*swrast*" \) -print
        printf "== ALSA provider ==\n"
        ls -l /usr/lib/alsa-lib /etc/asound.conf /proc/asound/cards /dev/snd/* 2>&1
        cat /etc/asound.conf /proc/asound/cards 2>/dev/null
        printf "== Frontend command ==\n"
        for path in /usr/share/emulationstation/es_systems.cfg /etc/emulationstation/es_systems.cfg; do
            if [ -f "$path" ]; then sed -n "/<name>ports<\/name>/,+12p" "$path"; fi
        done
    ' > "$evidence/scarab-capabilities.txt" 2>&1
    # Bounded capability probes, never a deadline on a player session.
    for mode in runtime-diagnostics gles-diagnostics; do
        scarab-run /usr/bin/env DISPLAY=:0 SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=alsa \
            XDG_DATA_HOME=/userdata/system/.local/share SH3_PORT_ROOT=/userdata/roms/ports/sh3 \
            "SH3_MODE=$mode" "SH3_RUN_ID=$(basename "$run")-$mode" \
            /bin/bash '/userdata/roms/ports/sh3/preflight/ports/Silent Hill 3.sh' \
            > "$evidence/scarab-$mode.txt" 2>&1
        printf 'probe_exit=%s\n' "$?" >> "$evidence/scarab-$mode.txt"
    done
    ;;
input)
    export DISPLAY=:0
    key=${3:-}
    case "$key" in Return|Escape|Down|Up|Left|Right|w|s|a|d) ;; *) exit 3 ;; esac
    case "${4:-250}" in
        250) hold=0.25 ;; 1000) hold=1 ;; 2000) hold=2 ;; *) exit 3 ;;
    esac
    xdotool keydown "$key" || exit 3
    sleep "$hold"
    xdotool keyup "$key" || exit 3
    sleep 2
    import -window root "$evidence/display.png"
    ;;
stop)
    sudo -n systemctl stop sh3-r36s-game.service
    sudo -n systemctl stop sh3-knulli-scarab.service
    systemctl is-active emulationstation.service
    ;;
observe)
    export DISPLAY=:0
    game=$(cat /userdata/roms/ports/sh3/.knulli-test-launch)
    case "$game" in ''|*[!A-Za-z0-9_-]*) exit 3 ;; esac
    for path in "/userdata/roms/ports/sh3/runs/$game" "/userdata/roms/ports/sh3/runs/$game-service"; do
        copy_game_evidence "$path" || exit 3
    done
    { systemctl show sh3-r36s-game.service -p ActiveState -p Result -p ExecMainStatus;
      systemctl is-active emulationstation.service; pgrep -ax sh3;
      xdotool search --name '.*' getwindowname; wc -c /tmp/gamecontrollerdb.txt;
      find /tmp -maxdepth 1 -type d -name 'sh3-r36s-*' -print;
      for pid in $(pgrep -x sh3); do
          sudo -n cat "/proc/$pid/maps" > "$evidence/native-maps.txt"
          sudo -n cat "/proc/$pid/root/etc/os-release" > "$evidence/native-os.txt"
          sudo -n sha256sum "/proc/$pid/exe" > "$evidence/native-sha256.txt"
          sudo -n cat "/proc/$pid/environ" | tr '\0' '\n' | grep -E '^(DISPLAY|SDL_VIDEODRIVER|SDL_AUDIODRIVER|LIBGL_ALWAYS_SOFTWARE|LP_NUM_THREADS|SDL_GAMECONTROLLERCONFIG_FILE|LD_LIBRARY_PATH|SH3_PROFILE)=';
      done; } > "$evidence/session.txt" 2>&1
    if [ -f /userdata/roms/ports/sh3/.knulli-scarab-harness ]; then
        harness=$(cat /userdata/roms/ports/sh3/.knulli-scarab-harness)
        case "$harness" in /userdata/roms/ports/sh3/runs/*)
            for name in scarab-session.log scarab-exit-status.txt; do
                [ ! -f "$harness/$name" ] || cp "$harness/$name" "$evidence/"
            done ;;
        esac
        systemctl show sh3-knulli-scarab.service -p ActiveState -p Result -p ExecMainStatus \
            > "$evidence/scarab-service.txt"
    fi
    { cat /proc/asound/card0/pcm0p/sub0/status;
      cat /proc/asound/card0/pcm0p/sub0/hw_params; } > "$evidence/alsa-playback.txt" 2>&1
    import -window root "$evidence/display.png"
    ;;
launch)
    sha256sum -c "$run/review.sha256" || exit 3
    export DISPLAY=:0 SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=alsa LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2
    export HOME=/userdata/system XDG_DATA_HOME=/userdata/system/.local/share
    export SH3_DIAGNOSTICS=1 SH3_SESSION_ISOLATED=1 SH3_PREFLIGHT_HEADLESS=1
    export SH3_RUN_ID="$(basename "$run")-game"
    unset SH3_QUIT_AFTER
    printf '%s\n' "$SH3_RUN_ID" > /userdata/roms/ports/sh3/.knulli-test-launch
    if [ "${3:-}" = scarab ]; then
        mkdir "$run/vm-graphics" || exit 3
        tar -xzf "$run/vm-graphics.tar.gz" -C "$run/vm-graphics" || exit 3
        cp "$run/vm-graphics/manifest.json" "$evidence/vm-graphics-manifest.json"
        printf '%s\n' "$run" > /userdata/roms/ports/sh3/.knulli-scarab-harness
        sudo -n systemd-run --unit=sh3-knulli-scarab --collect --property=Type=exec \
            --property=KillMode=control-group \
            --property="StandardOutput=append:$run/scarab-session.log" \
            --property="StandardError=append:$run/scarab-session.log" \
            --property='ExecStopPost=/bin/systemctl start emulationstation.service' \
            /bin/bash "$run/knulli-scarab-session.sh" "$run" "$SH3_RUN_ID"
    else
        bash '/userdata/roms/ports/Silent Hill 3.sh'
    fi
    printf 'menu_exit=%s\n' "$?"
    sleep 4
    for path in "/userdata/roms/ports/sh3/runs/$SH3_RUN_ID" "/userdata/roms/ports/sh3/runs/$SH3_RUN_ID-service"; do
        copy_game_evidence "$path" || exit 3
    done
    { systemctl show sh3-r36s-game.service -p ActiveState -p Result -p ExecMainStatus;
      systemctl is-active emulationstation.service; pgrep -ax sh3;
      journalctl -u sh3-r36s-game.service --no-pager -n 40; } > "$evidence/session.txt" 2>&1
    import -window root "$evidence/display.png"
    ;;
install)
    sha256sum -c "$run/review.sha256" || exit 3
    python3 - "$run" <<'PY'
from pathlib import Path
import runpy, shutil, sys
run = Path(sys.argv[1])
root = run.parent.parent
module = runpy.run_path(str(run / 'release.py'))
module['install'](root, run.name, run / 'release.zip')
for path in run.glob('release-*.json'):
    shutil.copyfile(path, run / 'evidence' / path.name)
if (run / 'sh3.exe').is_file():
    target = root / 'gamedata'
    if target.exists() and any(target.iterdir()):
        raise ValueError('Existing game data preserved; omit upload on updates')
    target.mkdir(exist_ok=True)
    for name in ('sh3.exe', 'data'):
        shutil.move(str(run / name), target / name)
PY
    result=$?
    [ "$result" = 0 ] || exit "$result"
    ldd /userdata/roms/ports/sh3/runtime/sh3 > "$evidence/debian-dependencies.txt" 2>&1
    scarab-run /lib/ld-linux-aarch64.so.1 --list /userdata/roms/ports/sh3/runtime/sh3 \
        > "$evidence/scarab-dependencies.txt" 2>&1
    printf 'scarab_loader_exit=%s\n' "$?"
    scarab-run /bin/cat /etc/os-release > "$evidence/scarab-os.txt"
    ;;
inventory)
    bash "$run/inventory.sh" /userdata/roms/ports/sh3 "$evidence"
    mkdir -p "$evidence/knulli-helpers"
    for path in /usr/local/bin/scarab-run /usr/bin/scarab-run \
        /etc/init.d/S31emulationstation /etc/systemd/system/emulationstation.service \
        /usr/local/bin/knulli-port-launch /usr/local/bin/knulli-ports-launch \
        /usr/local/bin/portmaster-launch; do
        if [ -f "$path" ]; then
            cp "$path" "$evidence/knulli-helpers/$(basename "$path")"
            sha256sum "$path" >> "$evidence/knulli-helpers.sha256"
        fi
    done
    { command -v scarab-run; command -v xdotool; command -v import; command -v glxinfo;
      ps -eo pid,user,args | awk '/[e]mulationstation|[X]org/';
      systemctl cat emulationstation.service;
      ls -la /userdata/roms/ports;
      df -h /userdata; ls -l /tmp/.X11-unix;
      DISPLAY=:0 glxinfo -B; } > "$evidence/knulli.txt" 2>&1
    ;;
*) echo 'Unsupported Knulli probe' >&2; exit 3 ;;
esac
