#!/usr/bin/env bash
set -euo pipefail
role=receiver-linux
repo=https://github.com/indipranisha/GhostKeys.git
source_dir="$HOME/.local/share/ghostkeys-sources/$role"
command -v git >/dev/null || { echo 'Install Git using your system package manager, then retry.' >&2; exit 1; }
if [ -e "$source_dir" ]; then
  [ -d "$source_dir/.git" ] || { echo 'Setup folder is not a Git checkout. Nothing changed.' >&2; exit 1; }
  [ "$(git -C "$source_dir" remote get-url origin)" = "$repo" ] || { echo 'Unexpected update source. Nothing changed.' >&2; exit 1; }
  [ "$(git -C "$source_dir" branch --show-current)" = "$role" ] || { echo 'Unexpected source branch. Nothing changed.' >&2; exit 1; }
  [ -z "$(git -C "$source_dir" status --porcelain)" ] || { echo 'Setup source has local changes. Nothing changed.' >&2; exit 1; }
  git -C "$source_dir" pull --ff-only
else
  mkdir -p "$(dirname "$source_dir")"
  git clone --depth 1 --branch "$role" "$repo" "$source_dir"
fi
bash "$source_dir/install.sh"
echo 'Installation completed. Launch GhostKeys from your applications menu.'
