#!/usr/bin/env bash
set -euo pipefail
if [ "$(uname -s)" != Linux ]; then echo 'This installer is for Linux receivers.' >&2; exit 1; fi
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sudo apt-get update
sudo apt-get install -y python3 python3-tk python3-venv python3-xlib xdotool openssh-server
app_dir="$HOME/.local/share/ssh-hid-keyboard-receiver"
bin_dir="$HOME/.local/bin"
mkdir -p "$app_dir" "$bin_dir"
for file in common.py receiver.py backend.py README.md VERSION; do cp "$source_dir/$file" "$app_dir/$file"; done
if [ ! -x "$app_dir/.venv/bin/python" ]; then python3 -m venv --system-site-packages "$app_dir/.venv"; fi
"$app_dir/.venv/bin/python" -c 'import tkinter, Xlib; import sys; assert sys.version_info >= (3,10)'
printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/receiver.py" "$@"\n' "$app_dir" "$app_dir" > "$bin_dir/ssh-hid-receiver"
chmod +x "$bin_dir/ssh-hid-receiver"
sudo systemctl enable --now ssh
printf 'Installed. Log in to an X11 desktop and run %s/ssh-hid-receiver\n' "$bin_dir"
