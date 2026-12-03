#!/usr/bin/env bash
# Installs screen-mode to ~/.local/bin and adds a launcher entry.
set -e
dir="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.local/bin ~/.local/share/applications
ln -sf "$dir/screen-mode" ~/.local/bin/screen-mode
cat > ~/.local/share/applications/screen-mode.desktop <<D
[Desktop Entry]
Type=Application
Name=Screen Mode
Comment=Switch display mode (like Win+P)
Exec=$HOME/.local/bin/screen-mode
Icon=video-display
Categories=Utility;Settings;
D
cat > ~/.local/share/applications/screen-orientation.desktop <<D
[Desktop Entry]
Type=Application
Name=Screen Orientation
Comment=Rotate a display
Exec=$HOME/.local/bin/screen-mode orient
Icon=object-rotate-right
Categories=Utility;Settings;
D
echo "Installed. Now bind shortcuts: COSMIC Settings > Keyboard > Keyboard Shortcuts > Custom > Add"
echo "  Name: Screen Mode   Command: $HOME/.local/bin/screen-mode   Shortcut: Super+P"
echo "  Name: Screen Orientation   Command: $HOME/.local/bin/screen-mode orient   Shortcut: Super+O"
echo "  Name: Steam Big Picture   Command: $HOME/.local/bin/screen-mode bigpicture   Shortcut: Super+G"
echo "  Name: Show Desktop   Command: $HOME/.local/bin/screen-mode showdesktop   Shortcut: Super+D"
echo "  Name: Task Manager   Command: /usr/bin/cosmic-monitor   Shortcut: Ctrl+Shift+Esc"
echo "  Name: Files   Command: /usr/bin/cosmic-files   Shortcut: Super+E"
echo "  Name: Screenshot   Command: /usr/bin/cosmic-screenshot   Shortcut: Super+Shift+S"
