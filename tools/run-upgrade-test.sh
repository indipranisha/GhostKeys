#!/usr/bin/env bash
set -euo pipefail
mkdir -p upgrade-results
trap 'adb logcat -d -s AndroidRuntime:E > upgrade-results/android-runtime.txt 2>/dev/null || true' EXIT
version=$(python3 -c 'import json;print(json.load(open("upgrade-request.json"))["version"])')
new_code=$(python3 -c 'import json;a,b,c=map(int,json.load(open("upgrade-request.json"))["version"].split("."));print(a*1000000+b*1000+c)')
previous_version=$(python3 -c 'import json;print(json.load(open("upgrade-request.json"))["previous_version"])')
old_code=$(python3 -c 'import json;a,b,c=map(int,json.load(open("upgrade-request.json"))["previous_version"].split("."));print(a*1000000+b*1000+c)')
adb install -r "ci-upgrade/GhostKeys-$previous_version-android.apk"
adb push "ci-upgrade/GhostKeys-$version-android.apk" /data/local/tmp/ghostkeys-candidate.apk
harness=$(find upgrade-check/build/outputs/apk/debug -name '*.apk' -print -quit)
tests=$(find upgrade-check/build/outputs/apk/androidTest/debug -name '*.apk' -print -quit)
adb install -r -t "$harness"
adb install -r -t "$tests"
fingerprint=$(ssh-keygen -lf /tmp/gk-ssh/host.pub -E sha256 | awk '{print $2}')
mkdir -p upgrade-results
adb shell am instrument -w -r -e oldCode "$old_code" -e newCode "$new_code" -e version "$version" -e fingerprint "$fingerprint" dev.ghostkeys.upgradecheck.test/androidx.test.runner.AndroidJUnitRunner | tee upgrade-results/instrumentation.txt
adb pull /sdcard/Android/data/dev.ghostkeys.upgradecheck/files/screenshots upgrade-results/screenshots || true
python3 - <<'PY'
from pathlib import Path
import re
text=Path('upgrade-results/instrumentation.txt').read_text()
assert re.search(r'OK \(1 test\)',text),text
assert 'retainsEncryptedProfileAndTrustedHostAcrossSignedUpgrade' in text
assert 'FAILURES!!!' not in text and 'INSTRUMENTATION_FAILED' not in text
events=Path('/tmp/ghostkeys-keys.jsonl')
assert not events.exists() or not events.read_text().strip(),'Upgrade test must not type into the receiver'
print('Signed previous-production upgrade, encrypted profile migration, trusted-host retention and SSH reconnect passed.')
PY
