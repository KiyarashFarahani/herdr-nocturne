#!/bin/sh
set -eu
APP_DIR=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}
DEST_DIR="$APP_DIR/backgrounds"
DEST="$DEST_DIR/nocturne-current.jpg"
mkdir -p "$DEST_DIR"
APP_DIR="$APP_DIR" DEST="$DEST" python3 - <<'PY'
import json, os, random, subprocess, tempfile
from pathlib import Path
config_path = Path(os.environ["APP_DIR"]) / "nocturne-background.json"
config = json.loads(config_path.read_text()) if config_path.exists() else {}
directory = os.environ.get("HERDR_BACKGROUND_DIR") or config.get("directory", str(Path.home() / "Pictures/backgrounds"))
if not isinstance(directory, str) or not directory:
    raise SystemExit("Set directory to an image-folder path in nocturne-background.json.")
source = Path(directory).expanduser().resolve()
if not source.is_dir():
    raise SystemExit(f"Image directory does not exist: {source}")
dest = Path(os.environ["DEST"])
extensions = {".jpg", ".jpeg", ".png", ".webp"}
files = [p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in extensions]
if not files:
    raise SystemExit(f"No images found in {source}")
chosen = random.choice(files)
with tempfile.TemporaryDirectory(dir=dest.parent) as staging:
    converted = Path(staging) / "background.jpg"
    subprocess.run(["sips", "-s", "format", "jpeg", str(chosen), "--out", str(converted)], check=True, stdout=subprocess.DEVNULL)
    converted.replace(dest)
    # Replace whole files so the app never reads a partly written image or config.
    config["directory"] = str(source)
    saved = Path(staging) / "config.json"
    saved.write_text(json.dumps(config, indent=2) + "\n")
    saved.replace(config_path)
print(f"background: {chosen}")
PY
