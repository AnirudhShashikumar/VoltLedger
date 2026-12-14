#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/final/fonts
export FONTCONFIG_FILE="$PWD/build/final/fonts.conf" XDG_CACHE_HOME="$PWD/build/final/cache"
echo "<fontconfig><dir>/System/Library/Fonts/Supplemental</dir><cachedir>$PWD/build/final/fonts</cachedir></fontconfig>" > "$FONTCONFIG_FILE"
export TMPDIR="$PWD/build/final"
py="${PYTHON:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}"
"$py" scripts/final/prep.py
"$py" scripts/final/art.py
"$py" scripts/final/report.py
soffice -env:UserInstallation="file://$PWD/build/final/office" --headless --convert-to 'pdf:writer_pdf_Export:{"UseLosslessCompression":{"type":"boolean","value":"true"},"ReduceImageResolution":{"type":"boolean","value":"false"}}' --outdir output output/VoltLedger_Final_DBMS_Mini_Project_Report.docx
"$py" scripts/final/check.py
"$py" scripts/final/audit.py
