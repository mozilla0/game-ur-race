#!/bin/sh
# Baut die Android-App aus den Spieldateien, ohne Android Studio.
# Braucht (Ubuntu/Debian): sudo apt install openjdk-21-jdk-headless aapt android-framework-res apksigner zipalign dalvik-exchange zip curl
# Der Schlüssel zum Unterschreiben gehört nicht ins Repo. Updates lassen sich nur mit dem gleichen Schlüssel installieren.
# Aufruf: SCHLUESSEL=/pfad/kehrenkoenig.jks PASSWORT=… android/bauen.sh ziel.apk
set -eu
: "${SCHLUESSEL:?Pfad zum Schlüssel fehlt}" "${PASSWORT:?Passwort fehlt}" "${1:?Name der APK-Datei fehlt}"
export PASSWORT
hier=$(cd "$(dirname "$0")" && pwd)
spiel=$(dirname "$hier")
lager=${XDG_CACHE_HOME:-$HOME/.cache}/kehrenkoenig
bau=$(mktemp -d)
trap 'rm -rf "${bau:?}"' EXIT
mkdir -p "$lager" "$bau/klassen" "$bau/assets"

# Android 15 (API 35) aus Maven Central, nur zum Übersetzen
fassung=15-robolectric-12650502
android=$lager/android-all-$fassung.jar
if [ ! -f "$android" ]; then
  curl -fL --retry 3 -o "$android.teil" "https://repo1.maven.org/maven2/org/robolectric/android-all/$fassung/android-all-$fassung.jar"
  mv "$android.teil" "$android"
fi

for d in index.html sprache.js sprachen bibliothek sounds start texturen musik radio welt; do cp -R "$spiel/$d" "$bau/assets/"; done

javac -nowarn -Xlint:-options -encoding UTF-8 --release 8 -classpath "$android" \
  -d "$bau/klassen" $(find "$hier/java" -name '*.java')
dalvik-exchange --dex --min-sdk-version=26 --output="$bau/classes.dex" "$bau/klassen"

aapt2 compile --dir "$hier/res" -o "$bau/res.zip"
aapt2 link -I /usr/share/android-framework-res/framework-res.apk --manifest "$hier/AndroidManifest.xml" \
  -A "$bau/assets" -0 mp3 -0 webp -0 woff2 -o "$bau/roh.apk" "$bau/res.zip"
(cd "$bau" && zip -q roh.apk classes.dex)
zipalign -f -p 4 "$bau/roh.apk" "$bau/gerade.apk"
apksigner sign --ks "$SCHLUESSEL" --ks-pass env:PASSWORT --out "$1" "$bau/gerade.apk"
apksigner verify "$1"
echo "Fertig: $1"
