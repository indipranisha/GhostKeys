#!/usr/bin/env bash
set -euo pipefail
role=receiver-linux
repo=https://github.com/indipranisha/GhostKeys.git
cache_root="${GHOSTKEYS_SOURCE_CACHE:-$HOME/.local/share/ghostkeys-sources}"
command -v git >/dev/null || { echo 'Install Git using your system package manager, then retry.' >&2; exit 1; }
mkdir -p "$cache_root"
# Preserve previous checkouts, including all local edits and commits.
source_dir="$(mktemp -d "$cache_root/${role}-XXXXXX")"
git -c credential.helper= -c http.https://github.com/.extraHeader= clone --depth 1 --branch "$role" "$repo" "$source_dir"
bash "$source_dir/install.sh"
echo 'Installation completed. Launch GhostKeys from your applications menu.'
