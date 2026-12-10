#!/usr/bin/env bash
set -euo pipefail
if [ "$(uname -s)" != Linux ]; then echo 'This installer is for Linux receivers.' >&2; exit 1; fi
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python_bin="${SSH_HID_KEYBOARD_PYTHON:-${LAN_KEYBOARD_PYTHON:-python3}}"
sudo apt-get update
sudo apt-get install -y gnome-keyring dbus-user-session python3 python3-tk python3-venv python3-xlib xdotool openssh-server gir1.2-ayatanaappindicator3-0.1 python3-gi
app_dir="$HOME/.local/share/ssh-hid-keyboard-receiver"
bin_dir="$HOME/.local/bin"
"$python_bin" -c 'import sys, tkinter, venv; assert sys.version_info >= (3,11), "Python 3.11+ with Tk required"'
mkdir -p "$app_dir" "$bin_dir"
if [ -x "$app_dir/.venv/bin/python" ] && ! "$app_dir/.venv/bin/python" -c 'import sys; assert sys.version_info >= (3,11)' >/dev/null 2>&1; then
  echo 'The existing app virtual environment needs Python 3.11+. Quit GhostKeys, back up and rename only its .venv directory, then rerun this installer. Keep app settings and credential storage.' >&2
  exit 1
fi

for file in usage_metrics.py app_support.py common.py analytics-stream.json CONTROLS_AND_PROFILES.md ERROR_CODES.md SHORTCUTS.md googleanaytics.md CROSS_PLATFORM_VALIDATION.md receiver.py batch_playback.py receiver_settings.py backend.py tray.py desktop.py ui.py launch.py update_check.py native_tooltip.py brand.py app_instance.py ghostkeys-logo.png ghostkeys-logo.svg network.py updater.py button_icons.py lucide_icons.py app-icon.png LICENSE NOTICE THIRD_PARTY_NOTICES.md ICON_SOURCES.json requirements-app.txt requirements-constraints.txt README.md RELEASE_2.4.0.md RELEASE_2.3.1.md RELEASE_2.3.0.md BATCH_PROTOCOL.md BATCH_BUILD_REPORT.md IOS_HARDWARE_TESTING.md INSTALLATION.md HUMANISED_BATCH.md TEST_REPORT.md CHANGELOG.md VERSION; do cp "$source_dir/$file" "$app_dir/$file"; done
if [ ! -x "$app_dir/.venv/bin/python" ]; then "$python_bin" -m venv --system-site-packages "$app_dir/.venv"; fi
"$app_dir/.venv/bin/python" -c 'import tkinter, Xlib; import sys; assert sys.version_info >= (3,11)'
printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/receiver.py" "$@"\n' "$app_dir" "$app_dir" > "$bin_dir/ssh-hid-receiver"
chmod +x "$bin_dir/ssh-hid-receiver"
sudo systemctl enable --now ssh
printf 'Installed. Log in to an X11 desktop and run %s/ssh-hid-receiver\n' "$bin_dir"

"$app_dir/.venv/bin/python" -m pip install --upgrade --upgrade-strategy eager -r "$app_dir/requirements-app.txt"
"$app_dir/.venv/bin/python" "$app_dir/desktop.py" "$app_dir" receiver.py receiver

"$app_dir/.venv/bin/python" "$app_dir/updater.py" --register "$source_dir"

# Keep the installed documentation index complete alongside its README.
if [ "$source_dir" != "$app_dir" ]; then
  for guide in "$source_dir"/*.md; do [ ! -f "$guide" ] || cp "$guide" "$app_dir/"; done
fi

# Keep searchable offline guides alongside the installed README.
if [ "$source_dir" != "$app_dir" ] && [ -d "$source_dir/docs/knowledgebase" ]; then
  mkdir -p "$app_dir/docs"
  cp -R "$source_dir/docs/knowledgebase" "$app_dir/docs/"
fi
