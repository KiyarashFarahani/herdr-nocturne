"""Install starter images once; preserve existing folders and saved preferences."""
import json
import os
from pathlib import Path
import shutil
import sys

app = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ.get('HERDR_APP_HOME', str(Path.home() / '.config/herdr-app')))
home = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home()
config = app / 'nocturne-background.json'
if config.exists():
    sys.exit(0)
directory = home / 'Pictures/backgrounds'
directory.mkdir(parents=True, exist_ok=True)
extensions = {'.jpg', '.jpeg', '.png', '.webp'}
if not any(p.is_file() and p.suffix.lower() in extensions for p in directory.rglob('*')):
    for image in (Path(__file__).parent / 'images').glob('*.jpg'):
        try:
            with (directory / image.name).open('xb') as target, image.open('rb') as source:
                shutil.copyfileobj(source, target)
        except FileExistsError:
            pass
app.mkdir(parents=True, exist_ok=True)
try:
    with config.open('x') as target:
        json.dump({'directory': str(directory)}, target, indent=2)
        target.write('\n')
except FileExistsError:
    pass
