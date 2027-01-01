#!/bin/bash
# Monta o Lethal Monke para Windows (.exe) usando o Electron.
# Uso: bash montar_exe.sh   (precisa de Node.js e internet)
set -e
D=$(cd "$(dirname "$0")" && pwd); R="$D/.."; B="$D/build"
rm -rf "$B" && mkdir -p "$B/app/gilla" "$B/app/mongh" "$B/app/vale_mongh" "$B/app/monstros"
cp "$D/main.js" "$D/package.json" "$B/app/"
cp "$R/gilla/GLTFLoader.js" "$B/app/gilla/"; cp "$R/mongh/mongh.js" "$B/app/mongh/"; cp "$R/vale_mongh/mapa.js" "$B/app/vale_mongh/"; cp "$R/monstros/sombra.js" "$B/app/monstros/"
cp "$R/../../orbita/three.min.js" "$B/app/"
sed 's#https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js#three.min.js#' "$R/index.html" > "$B/app/index.html"
cd "$B" && npx --yes @electron/packager@18 ./app "Lethal Monke" --platform=win32 --arch=x64 --out=out --overwrite --asar --icon="$D/icone.ico" --win32metadata.ProductName="Lethal Monke"
echo "Pronto: $B/out/Lethal Monke-win32-x64/Lethal Monke.exe"
