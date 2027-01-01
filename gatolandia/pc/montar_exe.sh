#!/bin/bash
# Monta o Gatolândia para Windows (.exe) com o Electron. Uso: bash montar_exe.sh (precisa de Node.js e internet)
set -e
D=$(cd "$(dirname "$0")" && pwd); R="$D/.."; B="$D/build"
rm -rf "$B" && mkdir -p "$B/app"
cp "$D/main.js" "$D/package.json" "$B/app/"
cp -r "$R/mongh" "$R/vale_mongh" "$R/lib" "$R/backrooms" "$R/supabase.js" "$B/app/"; rm -rf "$B/app/backrooms/fonte"
cp "$R/../orbita/three.min.js" "$B/app/"
for m in musica.mp3 rave.mp3; do [ -f "$R/$m" ] && cp "$R/$m" "$B/app/" || echo "aviso: sem $m (o jogo fica sem essa música)"; done
sed 's#https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js#three.min.js#' "$R/index.html" > "$B/app/index.html"
cd "$B" && npx --yes @electron/packager@18 ./app "Gatolandia" --platform=win32 --arch=x64 --out=out --overwrite --asar --icon="$D/icone.ico" --win32metadata.ProductName="Gatolândia"
echo "Pronto: $B/out/Gatolandia-win32-x64/Gatolandia.exe"
