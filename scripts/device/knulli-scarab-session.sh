#!/bin/bash
# VM harness outside chroot; product launcher inside Scarab needs no systemd.
set -u
run=$1
game=$2
case "$run" in /userdata/roms/ports/sh3/runs/*) ;; *) exit 3 ;; esac
case "$game" in ''|*[!A-Za-z0-9_-]*) exit 3 ;; esac
finish() {
    local status=$?
    trap - EXIT
    printf '%s\n' "$status" > "$run/scarab-exit-status.txt"
    systemctl start emulationstation.service
    exit "$status"
}
trap finish EXIT
systemctl stop emulationstation.service || exit 3
cat > "$run/alsa-vm.conf" <<'ALSA'
pcm.!default {
    type plug
    slave.pcm {
        type hw
        card 0
        device 0
    }
}
ctl.!default {
    type hw
    card 0
}
ALSA
scarab-run /usr/bin/env DISPLAY=:0 SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=alsa \
    "ALSA_CONFIG_PATH=$run/alsa-vm.conf" ALSA_PLUGIN_DIR=/usr/lib/alsa-lib \
    XDG_DATA_HOME=/userdata/system/.local/share \
    "LD_LIBRARY_PATH=$run/vm-graphics" "LIBGL_DRIVERS_PATH=$run/vm-graphics" \
    "__EGL_VENDOR_LIBRARY_DIRS=$run/vm-graphics" \
    LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 \
    SH3_DIAGNOSTICS=1 SH3_SESSION_ISOLATED=1 SH3_PREFLIGHT_HEADLESS=1 \
    "SH3_RUN_ID=$game" "SH3_PROFILE=/userdata/roms/ports/sh3/runs/$game/frame-times.csv" \
    /bin/bash '/userdata/roms/ports/Silent Hill 3.sh'
exit $?
