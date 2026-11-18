#!/bin/sh
set -eu
SOURCE_DIR=${HERDR_BACKGROUND_DIR:-"$HOME/Pictures/backgrounds"}
DEST_DIR=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}/backgrounds
DEST="$DEST_DIR/nocturne-current.jpg"
mkdir -p "$DEST_DIR"
SOURCE_DIR="$SOURCE_DIR" DEST="$DEST" python3 - <<'PY'
import os, random, subprocess
from pathlib import Path
source = Path(os.environ["SOURCE_DIR"]).expanduser()
dest = Path(os.environ["DEST"])
extensions = {".jpg", ".jpeg", ".png", ".webp"}
files = [p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in extensions]
if not files:
    raise SystemExit(f"No images found in {source}")
chosen = random.choice(files)
if subprocess.run(["which", "sips"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
    subprocess.run(["sips", "-s", "format", "jpeg", str(chosen), "--out", str(dest)], check=True, stdout=subprocess.DEVNULL)
else:
    dest.write_bytes(chosen.read_bytes())
print(f"background: {chosen}")
PY
