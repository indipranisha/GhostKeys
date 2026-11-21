#!/usr/bin/env bash
set -euo pipefail
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
app_dir="$HOME/.local/share/lan-keyboard"
bin_dir="$HOME/.local/bin"
python_bin="${LAN_KEYBOARD_PYTHON:-python3}"
platform="$(uname -s)"
case "$platform" in
  Linux)
    if command -v apt-get >/dev/null 2>&1; then
      if [ "$(id -u)" -eq 0 ]; then
        apt-get update
        apt-get install -y python3 python3-tk python3-venv openssh-client
      else
        sudo apt-get update
        sudo apt-get install -y python3 python3-tk python3-venv openssh-client
      fi
    fi
    entry=linux_sender.py
    ;;
  Darwin)
    if ! "$python_bin" -c 'import tkinter; import sys; assert sys.version_info >= (3,10)' >/dev/null 2>&1; then
      if ! command -v brew >/dev/null 2>&1; then
        echo 'Install Homebrew, or Python 3.10+ with Tk from python.org, then rerun.' >&2
        exit 1
      fi
      brew install python@3.13 python-tk@3.13
      python_bin="$(brew --prefix python@3.13)/bin/python3.13"
    fi
    entry=mac_receiver.py
    ;;
  *) echo 'Only Linux and macOS are supported.' >&2; exit 1 ;;
esac
"$python_bin" -c 'import tkinter, venv; import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"' || {
  echo 'Install Python 3.10+, Tk and venv using your system package manager, then rerun.' >&2
  exit 1
}
mkdir -p "$app_dir" "$bin_dir"
# Keep a stable Python path for macOS Accessibility approval between launches.
if [ ! -x "$app_dir/.venv/bin/python" ]; then
  "$python_bin" -m venv "$app_dir/.venv"
fi
for file in common.py linux_sender.py mac_receiver.py requirements-mac.txt README.md; do
  if [ "$source_dir" != "$app_dir" ]; then cp "$source_dir/$file" "$app_dir/$file"; fi
done
if [ "$platform" = Darwin ]; then
  "$app_dir/.venv/bin/python" -m pip install -r "$app_dir/requirements-mac.txt"
fi
"$app_dir/.venv/bin/python" - "$bin_dir/lan-keyboard" "$app_dir" "$entry" <<'PY'
import pathlib, shlex, sys
launcher, app, entry = sys.argv[1:]
path = pathlib.Path(launcher)
path.write_text('#!/bin/sh\nexec ' + shlex.quote(app + '/.venv/bin/python') + ' ' + shlex.quote(app + '/' + entry) + ' "$@"\n')
path.chmod(0o755)
PY
printf '\nInstalled. Launch with:\n  %s/lan-keyboard\n' "$bin_dir"
if [ "$platform" = Darwin ]; then
  printf '\nEnable Accessibility for the receiver and Remote Login manually; see README.md.\n'
fi
