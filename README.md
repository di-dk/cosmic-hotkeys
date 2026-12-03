# cosmic-hotkeys

![cosmic-hotkeys banner](assets/banner.png)

Windows-style hotkeys for **Linux**: a Win+P display mode switcher, orientation and workspace switching, Steam Big Picture (Win+G) and show desktop (Win+D). Built for the COSMIC desktop (Pop!_OS) on Wayland, using `cosmic-randr`.

- **Win+P** opens one window with screen modes (Only <primary monitor>, Duplicate, Extend, Only <other monitors>), per-monitor orientation buttons, and per-monitor workspace buttons.
- **Win+O** opens the same window starting on orientations.
- **Win+G** toggles Steam Big Picture (starts Steam in Big Picture mode, press again to leave it). Also available as a button in the window.
- **Win+D** minimizes every window; press again to restore the ones it minimized (like Windows' Show desktop).
- **Ctrl+Shift+Esc** opens COSMIC Monitor (task manager), like Windows. Set in the COSMIC shortcut config, not by this tool.
- **Win+E** opens COSMIC Files and **Win+Shift+S** opens COSMIC Screenshot. Set in the COSMIC shortcut config, not by this tool.
- **Win+I** opens COSMIC Settings (set in the COSMIC shortcut config, not by this tool).
- Pressing either shortcut again while it is open cycles inside the window; only one window ever exists.

The command is still called `screen-mode`.

## Install

    ./install.sh

Then bind the shortcuts in COSMIC Settings > Keyboard > Shortcuts > Custom:

- Super+P -> `~/.local/bin/screen-mode`
- Super+O -> `~/.local/bin/screen-mode orient`
- Super+G -> `~/.local/bin/screen-mode bigpicture`
- Super+D -> `~/.local/bin/screen-mode showdesktop`
- Ctrl+Shift+Esc -> `/usr/bin/cosmic-monitor`
- Super+E -> `/usr/bin/cosmic-files`
- Super+Shift+S -> `/usr/bin/cosmic-screenshot`

## CLI

    screen-mode pc|duplicate|extend|second
    screen-mode rotate OUTPUT normal|rotate90|rotate180|rotate270
    screen-mode bigpicture
    screen-mode showdesktop
    screen-mode status
    screen-mode --dry-run <command>

Workspaces are read and switched through the ext-workspace-v1 Wayland protocol (`wl_workspaces.py`, no extra dependencies).

Linux only (tested on Pop!_OS with COSMIC). Requires Python 3, GTK 4 with PyGObject and `cosmic-randr` (ships with COSMIC). On Pop!_OS / Ubuntu:

    sudo apt install python3-gi gir1.2-gtk-4.0

Note: Super+O, Super+I and Super+G are COSMIC window shortcuts by default; a custom binding replaces them. The "PC screen" display is set in `~/.config/screen-mode/config.json` (`{"primary": "DP-3"}`).

## License

MIT, see `LICENSE`.
