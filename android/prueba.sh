mkdir -p capturas
adb install android/app/build/outputs/apk/debug/app-debug.apk
adb shell "echo '_ --disable-fre --no-default-browser-check --no-first-run --disable-digital-asset-link-verification-for-url=\"https://mimatucv.vercel.app\"' > /data/local/tmp/chrome-command-line"
adb shell am set-debug-app --persistent com.android.chrome
adb shell dumpsys package com.android.chrome | grep versionName > capturas/chrome.txt
A=app.vercel.mimatucv/com.google.androidbrowserhelper.trusted.LauncherActivity
adb shell am start -n $A -a android.intent.action.MAIN -c android.intent.category.LAUNCHER
sleep 3; adb exec-out screencap -p > capturas/0.png
sleep 25; adb exec-out screencap -p > capturas/1.png
adb shell "am start -n $A -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Mira https://empresa.mx/v/1'"
sleep 15; adb exec-out screencap -p > capturas/2.png
adb shell input swipe 500 1800 500 700; sleep 3; adb exec-out screencap -p > capturas/3.png
adb shell am start -n $A -a android.intent.action.VIEW -d https://mimatucv.vercel.app/crear-cv
sleep 12; adb exec-out screencap -p > capturas/4.png
adb logcat -d | grep -E "FATAL|AndroidRuntime|mimatucv" | tail -60 > capturas/log.txt
