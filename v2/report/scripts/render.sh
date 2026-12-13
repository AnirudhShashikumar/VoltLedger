#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/fonts
export FONTCONFIG_FILE="$PWD/build/fonts.conf" XDG_CACHE_HOME="$PWD/build/cache"
echo "<fontconfig><dir>/System/Library/Fonts/Supplemental</dir><cachedir>$PWD/build/fonts</cachedir></fontconfig>" > "$FONTCONFIG_FILE"
export TMPDIR="$PWD/build"
py="${PYTHON:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}"
"$py" scripts/art.py
"$py" scripts/report.py
soffice -env:UserInstallation="file://$PWD/build/office" --headless --convert-to 'pdf:writer_pdf_Export:{"UseLosslessCompression":{"type":"boolean","value":"true"},"ReduceImageResolution":{"type":"boolean","value":"false"}}' --outdir output output/*Correction_Draft.docx
"$py" scripts/check.py
"$py" scripts/verify.py
