"""Portable checks: python tests/test_background.py."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    images = base / "chosen images 雪"
    images.mkdir()
    fixture = next((ROOT / 'mods/modern-background/images').glob('*.jpg'))
    shutil.copyfile(fixture, images / "painting's name.jpg")
    app = base / 'app'
    env = {**os.environ, 'HERDR_APP_HOME': str(app), 'HERDR_BACKGROUND_DIR': str(images)}
    command = [sys.executable, str(ROOT / 'scripts/rotate-background.py')]
    result = subprocess.run(command, env=env, check=True, capture_output=True, text=True)
    output = app / json.loads(result.stdout)['image']
    assert output.read_bytes() == fixture.read_bytes()
    config = app / 'nocturne-background.json'
    assert json.loads(config.read_text(encoding='utf-8'))['directory'] == str(images.resolve())
    del env['HERDR_BACKGROUND_DIR']
    subprocess.run(command, env=env, check=True, capture_output=True)
    before = config.read_bytes()
    for name in ['missing', 'empty', 'corrupt']:
        directory = base / name
        if name != 'missing': directory.mkdir()
        if name == 'corrupt': (directory / 'broken.png').write_text('not an image')
        result = subprocess.run(command, env={**env, 'HERDR_BACKGROUND_DIR': str(directory)}, capture_output=True)
        assert result.returncode != 0
        assert config.read_bytes() == before
        assert output.read_bytes() == fixture.read_bytes()
    for extension, content in [('png', b'\x89PNG\r\n\x1a\n' + b'header'), ('webp', b'RIFF0000WEBP')]:
        directory = base / extension
        directory.mkdir()
        (directory / ('image.' + extension)).write_bytes(content)
        result = subprocess.run(command, env={**env, 'HERDR_BACKGROUND_DIR': str(directory)}, check=True, capture_output=True, text=True)
        path = json.loads(result.stdout)['image']
        assert path.endswith('.' + extension)
        assert (app / path).read_bytes() == content
print('PASS: portable shuffle, Unicode paths, saved folder, preserved formats and failure handling')

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    initializer = str(ROOT / 'mods/modern-background/initialize.py')
    def initialize(name):
        app, home = base / name / 'app', base / name / 'home'
        subprocess.run([sys.executable, initializer, str(app), str(home)], check=True)
        return app, home / 'Pictures/backgrounds'
    app, images = initialize('fresh')
    assert len(list(images.glob('*.jpg'))) == 8
    for image in images.glob('*.jpg'):
        image.unlink()
    initialize('fresh')
    assert not list(images.glob('*.jpg')), 'Deleted starter images must stay deleted'
    existing = base / 'existing/home/Pictures/backgrounds'
    existing.mkdir(parents=True)
    (existing / 'mine.jpg').write_bytes(b'personal image')
    initialize('existing')
    assert [p.name for p in existing.iterdir()] == ['mine.jpg']
    saved = base / 'configured/app/nocturne-background.json'
    saved.parent.mkdir(parents=True)
    saved.write_text('{"directory":"/chosen/by/user"}')
    initialize('configured')
    assert saved.read_text() == '{"directory":"/chosen/by/user"}'
    assert not (base / 'configured/home/Pictures/backgrounds').exists()
print('PASS: eight starter images, user images/preferences preserved, deletions persist')
