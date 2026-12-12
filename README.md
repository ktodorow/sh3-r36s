# Silent Hill 3 — R36S port

Native port of the PC version of **Silent Hill 3** for R36S, with Knulli launch support.

> **No game files are included. You need your own copy of the PC game;** add your `sh3.exe` and complete `data/` folder after installing the port.
>
> **Unofficial fan project.** I am not employed by or connected in any way to Konami.

## Install and run

Requires a **full [PortMaster](https://portmaster.games/installation/installing-portmaster/) installation**.

1. Download `sh3-r36s-30fps.zip` from [Releases](https://github.com/ktodorow/sh3-r36s/releases) and extract into your **Ports folder**, placing `Silent Hill 3.sh` and `sh3/` directly there.
2. Copy your PC `sh3.exe` and complete `data/` folder into **`sh3/gamedata/`**.
3. Refresh the game list and launch **Ports → Silent Hill 3**.

Ports folder: **`/roms2/ports/`** or **`/roms/ports/`** on ArkOS/dArkOS; **`/userdata/roms/ports/`** on Knulli (`roms/ports/` on its network share).

Keep `sh3/gamedata/` and `sh3/state/` when updating. Exit with **Select+Start** before powering off.

Preview: original FMVs are skipped; campaign testing continues.

## Controls

Physical R36S labels: A right, B below, X above, Y left.

| R36S control | Action |
| --- | --- |
| A | Action / confirm; attack while holding R2 |
| B | Flashlight / cancel |
| X | Dash |
| Y | Map |
| L1 / R1 | Strafe left / right |
| L2 | Search view |
| R2 | Ready weapon |
| Start | Inventory |
| Select | Pause / skip where supported |
| Select + Start | Exit game and return to frontend |
| Left stick / d-pad | Move / navigate menus |
| Right stick | Camera |
| L3 / R3 | Supplies / zoom |

Remap in **Options → Button Config**.

## Development and branches

Build your own port using your own supported PC `sh3.exe`: [Docker build guide](https://github.com/ktodorow/sh3-r36s/blob/dev/DEVELOPING.md).

- **[dev](https://github.com/ktodorow/sh3-r36s/tree/dev):** build and runtime files.
- **[research](https://github.com/ktodorow/sh3-r36s/tree/research):** reports, research, tests and device tools.

## Credits

Thanks to **[cutarev](https://github.com/cutarev/sh3-nx)** for the original port, recompiler, runtime and renderer foundations.

Shout-out to **[PortMaster](https://portmaster.games/)**!

See [CREDITS.md](CREDITS.md) for code attribution and license notices.
