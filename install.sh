#!/usr/bin/env bash
set -euo pipefail
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
app_dir="$HOME/.local/share/ssh-hid-keyboard"
bin_dir="$HOME/.local/bin"
python_bin="${SSH_HID_KEYBOARD_PYTHON:-${LAN_KEYBOARD_PYTHON:-python3}}"
if [ "$(uname -s)" != Linux ]; then echo 'This installer is for Linux senders.' >&2; exit 1; fi
"$source_dir/setup.sh" --install
# Secret Service provides protected password/token storage.
sudo apt-get install -y gnome-keyring dbus-user-session
entry=linux_sender.py
"$python_bin" -c 'import tkinter, venv; import sys; assert sys.version_info >= (3,11), "Python 3.11+ required"' || {
  echo 'Install Python 3.11+, Tk and venv using your system package manager, then rerun.' >&2
  exit 1
}
mkdir -p "$app_dir" "$bin_dir"
if [ -x "$app_dir/.venv/bin/python" ] && ! "$app_dir/.venv/bin/python" -c 'import sys; assert sys.version_info >= (3,11)' >/dev/null 2>&1; then
  echo 'The existing app virtual environment needs Python 3.11+. Quit GhostKeys, back up and rename only its .venv directory, then rerun this installer. Keep app settings and credential storage.' >&2
  exit 1
fi
# Keep a stable Python path for macOS Accessibility approval between launches.
if [ ! -x "$app_dir/.venv/bin/python" ]; then
  "$python_bin" -m venv "$app_dir/.venv"
fi
for file in usage_metrics.py app_support.py common.py analytics-stream.json CONTROLS_AND_PROFILES.md ERROR_CODES.md SHORTCUTS.md googleanaytics.md CROSS_PLATFORM_VALIDATION.md linux_sender.py batch_sender.py tray.py connection.py desktop.py ui.py launch.py update_check.py native_tooltip.py brand.py app_instance.py ghostkeys-logo.png ghostkeys-logo.svg network.py updater.py button_icons.py lucide_icons.py app-icon.png LICENSE NOTICE THIRD_PARTY_NOTICES.md ICON_SOURCES.json requirements-app.txt requirements-constraints.txt requirements-linux.txt README.md RELEASE_2.4.0.md RELEASE_2.3.1.md RELEASE_2.3.0.md BATCH_PROTOCOL.md BATCH_BUILD_REPORT.md IOS_HARDWARE_TESTING.md INSTALLATION.md HUMANISED_BATCH.md TEST_REPORT.md CHANGELOG.md VERSION setup.sh; do
  if [ "$source_dir" != "$app_dir" ]; then cp "$source_dir/$file" "$app_dir/$file"; fi
done
"$app_dir/.venv/bin/python" - "$bin_dir/ssh-hid-keyboard" "$app_dir" "$entry" <<'PY'
import pathlib, shlex, sys
launcher, app, entry = sys.argv[1:]
path = pathlib.Path(launcher)
path.write_text('#!/bin/sh\nexec ' + shlex.quote(app + '/.venv/bin/python') + ' ' + shlex.quote(app + '/' + entry) + ' "$@"\n')
path.chmod(0o755)
PY
printf '\nInstalled. Launch with:\n  %s/ssh-hid-keyboard\n' "$bin_dir"

"$app_dir/.venv/bin/python" -m pip install --upgrade --upgrade-strategy eager -r "$app_dir/requirements-app.txt"
"$app_dir/.venv/bin/python" "$app_dir/desktop.py" "$app_dir" linux_sender.py sender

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
