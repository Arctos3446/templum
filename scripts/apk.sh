#!/usr/bin/env bash
# Arma el .apk de Templum (app de Android) y lo deja en apk/Templum.apk.
# La app carga la versión publicada en GitHub Pages, así que solo hay que rearmarla
# si cambia algo de Android (ícono, permisos, android/ o capacitor.config.ts).
set -euo pipefail
cd "$(dirname "$0")/.."
export ANDROID_HOME="$HOME/Android/Sdk"
JAVA_HOME="$(echo "$HOME"/Android/jdk/jdk-21*)"
export JAVA_HOME
unset TEMPLUM_URL
npx cap sync android
(cd android && ./gradlew -q -Dorg.gradle.java.installations.paths="$JAVA_HOME" assembleRelease)
mkdir -p apk
cp android/app/build/outputs/apk/release/app-release.apk apk/Templum.apk
echo "Listo: apk/Templum.apk"
