# screen-mode

A Win+P style display switcher for COSMIC (Wayland), built on `cosmic-randr`.

- **Win+P** opens a window with screen modes (PC screen only, Duplicate, Extend, Second screen only) and per-monitor orientation buttons.
- **Win+O** opens the same window starting on orientations.
- Pressing either shortcut again while it is open cycles inside the window; only one window ever exists.

## Install

    ./install.sh

Then bind the shortcuts in COSMIC Settings > Keyboard > Shortcuts > Custom:

- Super+P -> `~/.local/bin/screen-mode`
- Super+O -> `~/.local/bin/screen-mode orient`

## CLI

    screen-mode pc|duplicate|extend|second
    screen-mode rotate OUTPUT normal|rotate90|rotate180|rotate270
    screen-mode status
    screen-mode --dry-run <command>

Requires Python 3, GTK 4 (PyGObject) and `cosmic-randr`. The "PC screen" display is set in `~/.config/screen-mode/config.json` (`{"primary": "DP-3"}`).
