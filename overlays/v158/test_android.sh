#!/usr/bin/env bash
set -euo pipefail
mkdir -p android-test-diagnostics
trap 'adb logcat -d -v threadtime > android-test-diagnostics/logcat.txt || true' EXIT
run_suite() {
  local name="$1"
  shift
  adb logcat -c || true
  if (cd KeyQuest-v2.0 && gradle :app:connectedDebugAndroidTest "$@" --stacktrace --console=plain) 2>&1 | tee "android-test-diagnostics/$name.log"; then
    cp -r KeyQuest-v2.0/app/build/outputs/androidTest-results/connected "android-test-diagnostics/$name-results"
  else
    cp -r KeyQuest-v2.0/app/build/outputs/androidTest-results/connected "android-test-diagnostics/$name-results" || true
    adb logcat -d -v threadtime > "android-test-diagnostics/$name-logcat.txt" || true
    return 1
  fi
}
run_suite historical-and-general -Pandroid.testInstrumentationRunnerArguments.notClass=ru.keyquest.app.Method001PreviewTest
run_suite first-lesson -Pandroid.testInstrumentationRunnerArguments.class=ru.keyquest.app.Method001PreviewTest
python3 overlays/v158/retire_legacy.py
(cd KeyQuest-v2.0 && gradle :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest --stacktrace --console=plain)
run_suite pruned-course -Pandroid.testInstrumentationRunnerArguments.class=ru.keyquest.app.MethodPrimaryCourseTest,ru.keyquest.app.MethodCourseAssetsTest,ru.keyquest.app.Method001PreviewTest -Pandroid.testInstrumentationRunnerArguments.keyquestPruned=true
