"""Install and shuffle Nocturne backgrounds using only Python's standard library."""
import argparse
import json
import os
from pathlib import Path
import random
import shutil
import tempfile
import uuid

EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}


def initialize(app, home):
    config = app / 'nocturne-background.json'
    if config.exists():
        return
    directory = home / 'Pictures/backgrounds'
    directory.mkdir(parents=True, exist_ok=True)
    if not any(p.is_file() and p.suffix.lower() in EXTENSIONS for p in directory.rglob('*')):
        for image in (Path(__file__).parent / 'images').glob('*.jpg'):
            try:
                with (directory / image.name).open('xb') as target, image.open('rb') as source:
                    shutil.copyfileobj(source, target)
            except FileExistsError:
                pass
    app.mkdir(parents=True, exist_ok=True)
    try:
        with config.open('x', encoding='utf-8') as target:
            json.dump({'directory': str(directory)}, target, indent=2)
            target.write('\n')
    except FileExistsError:
        pass


def shuffle(app, home, fixed=False):
    config_path = app / 'nocturne-background.json'
    config = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    directory = (os.environ.get('HERDR_BACKGROUND_DIR') if fixed else None) or config.get('directory', str(home / 'Pictures/backgrounds'))
    if not isinstance(directory, str) or not directory:
        raise ValueError('Set directory to an image-folder path in nocturne-background.json.')
    source = Path(directory).expanduser().resolve()
    if not source.is_dir():
        raise ValueError(f'Image directory does not exist: {source}')
    files = [p for p in source.rglob('*') if p.is_file() and p.suffix.lower() in EXTENSIONS]
    if not files:
        raise ValueError(f'No supported images found in {source}. Add JPG, PNG, or WebP images.')
    chosen = random.choice(files)
    with chosen.open('rb') as image:
        header = image.read(12)
    valid = (chosen.suffix.lower() in {'.jpg', '.jpeg'} and header.startswith(b'\xff\xd8\xff') or
             chosen.suffix.lower() == '.png' and header.startswith(b'\x89PNG\r\n\x1a\n') or
             chosen.suffix.lower() == '.webp' and header.startswith(b'RIFF') and header[8:12] == b'WEBP')
    if not valid:
        raise ValueError(f'Unsupported or damaged image: {chosen}')
    name = 'nocturne-current' if fixed else f'nocturne-{uuid.uuid4().hex}'
    relative = f'backgrounds/{name}{chosen.suffix.lower()}'
    dest = app / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as staging:
        copied = Path(staging) / 'image'
        shutil.copyfile(chosen, copied)
        copied.replace(dest)
        if fixed:
            config['directory'] = str(source)
            saved = Path(staging) / 'config.json'
            saved.write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
            saved.replace(config_path)
    return relative


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', nargs='?', default=os.environ.get('HERDR_APP_HOME', str(Path.home() / '.config/herdr-app')))
    parser.add_argument('home', nargs='?', default=str(Path.home()))
    parser.add_argument('--shuffle', action='store_true')
    parser.add_argument('--fixed', action='store_true')
    args = parser.parse_args()
    try:
        app, home = Path(args.app), Path(args.home)
        if args.shuffle or args.fixed:
            print(json.dumps({'image': shuffle(app, home, fixed=args.fixed)}))
        else:
            initialize(app, home)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f'Nocturne backgrounds: {error}\n')


if __name__ == '__main__':
    main()
