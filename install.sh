#!/usr/bin/env bash
set -euo pipefail
if [ "$(uname -s)" != Linux ]; then echo 'This installer is for Linux receivers.' >&2; exit 1; fi
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sudo apt-get update
sudo apt-get install -y python3 python3-tk python3-venv python3-xlib xdotool openssh-server gir1.2-ayatanaappindicator3-0.1 python3-gi
app_dir="$HOME/.local/share/ssh-hid-keyboard-receiver"
bin_dir="$HOME/.local/bin"
mkdir -p "$app_dir" "$bin_dir"
for file in common.py receiver.py receiver_settings.py backend.py tray.py desktop.py ui.py launch.py update_check.py native_tooltip.py brand.py app_instance.py ghostkeys-logo.png ghostkeys-logo.svg network.py updater.py button_icons.py app-icon.png THIRD_PARTY_NOTICES.md ICON_SOURCES.json requirements-app.txt README.md INSTALLATION.md TEST_REPORT.md CHANGELOG.md VERSION; do cp "$source_dir/$file" "$app_dir/$file"; done
if [ ! -x "$app_dir/.venv/bin/python" ]; then python3 -m venv --system-site-packages "$app_dir/.venv"; fi
"$app_dir/.venv/bin/python" -c 'import tkinter, Xlib; import sys; assert sys.version_info >= (3,10)'
printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/receiver.py" "$@"\n' "$app_dir" "$app_dir" > "$bin_dir/ssh-hid-receiver"
chmod +x "$bin_dir/ssh-hid-receiver"
sudo systemctl enable --now ssh
printf 'Installed. Log in to an X11 desktop and run %s/ssh-hid-receiver\n' "$bin_dir"

"$app_dir/.venv/bin/python" -m pip install -r "$app_dir/requirements-app.txt"
"$app_dir/.venv/bin/python" "$app_dir/desktop.py" "$app_dir" receiver.py receiver

"$app_dir/.venv/bin/python" "$app_dir/updater.py" --register "$source_dir"
