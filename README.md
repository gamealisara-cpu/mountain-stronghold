# Mountain Stronghold — دژ کوهستان (Android wrapper)

The game itself (Vanilla JS + Canvas 2D, Persian RTL) is built and published from the Freebuff Code
project `mountain-stronghold`. This repository only packages the published build as an Android APK.

## How the APK is built

`.github/workflows/android.yml` runs on every push to `main` and on manual dispatch:

1. `scripts/build-www.py` downloads the newest published game build into `www/`
   (57 files, about 2.5 MB; 27 WebP sprite sheets and the 2 original GIFs).
2. `npx cap add android` generates the Android project from the Capacitor template, and the
   manifest is locked to `sensorLandscape`.
3. `./gradlew assembleDebug` builds the debug APK, signed with the standard Android debug key.

The APK lands in the workflow artifacts and on the `apk-latest` release.

## Install on the phone

Open the `apk-latest` release, download `mountain-stronghold-debug.apk`, then allow
"install unknown apps" for Chrome when Android asks.

## Notes

- The app needs no network: every asset is bundled, and no external request is made.
- `www/` and `android/` are generated, so they are not committed.
- Debug builds are fine for testing. A release build needs its own keystore.
