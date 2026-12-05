#!/bin/zsh
set -eu
cd "${0:A:h}"
xcrun simctl bootstatus booted -b || { print "Start an iPhone in Xcode Simulator, then run this installer again."; exit 1; }
xcrun simctl terminate booted dev.ghostkeys.sender.ios >/dev/null 2>&1 || true
xcrun simctl install booted "GhostKeys Sender.app"
xcrun simctl launch booted dev.ghostkeys.sender.ios
open -a Simulator
