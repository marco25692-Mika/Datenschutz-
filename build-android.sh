#!/bin/bash
# Ja-Wort Android-App (App-Bundle .aab) in der Google Cloud Shell bauen
# Nutzt den vorhandenen Upload-Schlüssel aus ~/jawort-android/
set -e
VNAME="${1:-1.2.0}"
VCODE=$(TZ=Europe/Berlin date +%y%m%d%H)
PKG=de.marcohaas.hochzeitsplaner
SDK=~/android-sdk
PROJ=~/jwa-build
SIGN=~/jawort-android
echo ">> 1/7 Android SDK"
if [ ! -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ]; then
  mkdir -p $SDK/cmdline-tools && cd /tmp
  curl -sSLo clt.zip https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
  rm -rf cmdline-tools && unzip -q clt.zip && rm -rf $SDK/cmdline-tools/latest && mv cmdline-tools $SDK/cmdline-tools/latest
fi
export ANDROID_HOME=$SDK ANDROID_SDK_ROOT=$SDK
yes | $SDK/cmdline-tools/latest/bin/sdkmanager --licenses >/dev/null 2>&1 || true
$SDK/cmdline-tools/latest/bin/sdkmanager "platform-tools" >/dev/null
echo ">> 2/7 Projekt"
mkdir -p $PROJ && cd $PROJ
cat > package.json <<J
{ "name": "ja-wort-android", "version": "$VNAME", "private": true,
  "dependencies": { "@capacitor/android": "latest", "@capacitor/core": "latest" },
  "devDependencies": { "@capacitor/cli": "latest" } }
J
cat > capacitor.config.json <<J
{ "appId": "$PKG", "appName": "Ja-Wort", "webDir": "www", "android": { "backgroundColor": "#6b1f3f" } }
J
rm -rf assets www && mkdir assets && cd assets && unzip -q ~/jw/android-assets.zip && cd .. && cp -r assets/www www
echo ">> 3/7 npm install"
npm install --no-audit --no-fund --silent
echo ">> 4/7 Capacitor"
[ -d android ] || npx cap add android >/dev/null
npx cap sync android >/dev/null
RES=android/app/src/main/res
cp -r assets/res/* $RES/
mkdir -p $RES/values
printf '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#7A2448</color>\n</resources>\n' > $RES/values/ic_launcher_background.xml
find $RES -name splash.png | while read f; do case "$f" in *land*) cp assets/splash/splash-land.png "$f";; *) cp assets/splash/splash-port.png "$f";; esac; done
echo ">> 5/7 Version $VNAME ($VCODE)"
G=android/app/build.gradle
sed -i -E "s/applicationId \"[^\"]*\"/applicationId \"$PKG\"/; s/versionCode [0-9]+/versionCode $VCODE/; s/versionName \"[^\"]*\"/versionName \"$VNAME\"/" $G
if ! grep -q JAWORT_SIGNING $G; then cat >> $G <<'GR'

// JAWORT_SIGNING
def jwKeystoreFile = file(System.getProperty("user.home") + "/jawort-android/keystore.properties")
if (jwKeystoreFile.exists()) {
    def jwProps = new Properties()
    jwProps.load(new FileInputStream(jwKeystoreFile))
    android {
        signingConfigs { jwRelease {
            storeFile file(jwProps['storeFile']); storePassword jwProps['storePassword']
            keyAlias jwProps['keyAlias']; keyPassword jwProps['keyPassword'] } }
        buildTypes { release { signingConfig signingConfigs.jwRelease } }
    }
}
GR
fi
echo "sdk.dir=$SDK" > android/local.properties
echo ">> 6/7 Schlüssel"
T=$SIGN/signing-key-info.txt
SP=$(grep -i 'Key store password:' $T | sed 's/.*: *//' | tr -d '\r')
KA=$(grep -i 'Key alias:' $T | sed 's/.*: *//' | tr -d '\r')
KP=$(grep -i 'Key password:' $T | sed 's/.*: *//' | tr -d '\r')
printf "storeFile=$SIGN/signing.keystore\nstorePassword=%s\nkeyAlias=%s\nkeyPassword=%s\n" "$SP" "$KA" "$KP" > $SIGN/keystore.properties
chmod 600 $SIGN/keystore.properties
echo ">> 7/7 App-Bundle bauen"
cd android && ./gradlew -q bundleRelease
mkdir -p ~/aab && cp app/build/outputs/bundle/release/app-release.aab ~/aab/JaWort-Android-$VNAME.aab
ls -la ~/aab/JaWort-Android-$VNAME.aab
echo FERTIG_AAB
