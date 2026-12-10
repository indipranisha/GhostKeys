#!/usr/bin/env bash
set -euo pipefail
# Test the exact APKs produced by the build job, without rebuilding them on each emulator.
# Exercise a narrow 320dp phone so a wrapped or clipped connection toolbar fails CI.
adb shell wm size 320x640
adb shell wm density 160
apk_root=${GK_QA_APK_ROOT:-ci-build/app/build/outputs/apk}
adb install -r -t "$apk_root/debug/app-debug.apk"
adb install -r -t "$apk_root/androidTest/debug/app-debug-androidTest.apk"
adb shell run-as dev.ghostkeys.sender mkdir -p files
adb shell "run-as dev.ghostkeys.sender sh -c 'cat > files/ssh-fixture-key'" < "${GK_QA_SSH_DIR:-/tmp/gk-ssh}/client"
adb shell "run-as dev.ghostkeys.sender sh -c 'cat > files/previous-release.apk'" < "${GK_QA_PREVIOUS_APK:-ci-fixtures/GhostKeys-1.3.0-android.apk}"
adb shell appops set dev.ghostkeys.sender REQUEST_INSTALL_PACKAGES allow
mkdir -p app/build/outputs/device-tests app/build/outputs/screenshots
rm -f app/build/outputs/device-tests/results.xml
adb shell am instrument -w -r dev.ghostkeys.sender.test/androidx.test.runner.AndroidJUnitRunner | tee app/build/outputs/device-tests/instrumentation.txt
# Native window state helps distinguish app failures from emulator lifecycle problems.
adb shell dumpsys window > app/build/outputs/device-tests/window-state.txt || true
# Retain screenshots even when an assertion fails, before validating the test summary.
adb pull /sdcard/Android/data/dev.ghostkeys.sender/files/screenshots app/build/outputs/screenshots || true
# am instrument can exit zero on test failures: require explicit success for every expected test.
python3 - <<'PY'
from pathlib import Path
import re,xml.etree.ElementTree as ET
text=Path('app/build/outputs/device-tests/instrumentation.txt').read_text()
assert re.search(r'OK \(18 tests\)',text),text
assert 'FAILURES!!!' not in text and 'INSTRUMENTATION_FAILED' not in text,text
suite=ET.Element('testsuite',name='GhostKeys native device acceptance',tests='18',failures='0',errors='0',skipped='0')
for cls,name in [('CredentialSettingsTest','identicalReenteredPasswordCanBeSavedForHidButDoesNotFollowAnotherHost'),('DeviceTest','launchSettingsAboutAndKeystore'),('SshInteropTest','packagedSshCryptoProtocolAndTrust'),
    ('PreferenceTest','typingPreferencesDoNotPersistMemoryOnlySecrets'),('PreferenceTest','legacyRememberChoiceMigratesWithoutOptingIn'),
    ('PreferenceTest','unreadableCredentialsRetainOrdinaryConnectionSettings'),
    ('UpdateTest','discoversOnlyCompatibleStableApksWithoutGitHubAuth'),('UpdateTest','rejectsCorruptTruncatedWrongVersionPackageAndSigningIdentity'),
    ('UpdateTest','verifiedApkRequiresNativeInstallerConfirmation'),
    ('SenderUiTest','connectionOvalsFollowConfirmedStateAndInvokeHandlers'),
    ('SenderUiTest','narrowHeaderKeepsBrandReadableAndControlsAccessibleAtDoubleFontScale'),
    ('SenderUiTest','equalConnectionTargetsRemainUsableAtDoubleFontScale'),
    ('SenderUiTest','preferenceSegmentsExposeSelectionAndKeepConfiguredValues'),
    ('DeveloperProfileTest','opensOwnerSuppliedHttpsProfileAndHandlesMissingOrBlockedBrowser'),
    ('NetworkUiTest','connectsArmsPausesResumesAndReconnectsWithoutLosingTrust'),
    ('ProfileMetricsTest','encryptedProfileRoundTripAliasUpdateAndDelete'),
    ('ProfileMetricsTest','tamperedCiphertextFailsClosedWithoutPlaintextFallback'),
    ('ProfileMetricsTest','metricsDefaultOffOptOutErasesIdentityAndOptInRotatesIt')]:
    assert name in text,name
    ET.SubElement(suite,'testcase',classname='dev.ghostkeys.sender.'+cls,name=name)
ET.ElementTree(suite).write('app/build/outputs/device-tests/results.xml',encoding='utf-8',xml_declaration=True)
PY
