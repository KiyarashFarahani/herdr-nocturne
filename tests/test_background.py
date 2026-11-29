"""Run with python3 tests/test_background.py (macOS; uses real sips)."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    images = base / "chosen images"
    images.mkdir()
    subprocess.run(["sips", "-Z", "8", str(ROOT / "preview.png"), "--out",
                    str(images / "small image.png")], check=True, capture_output=True)
    app = base / "app"
    env = {**os.environ, "HERDR_APP_HOME": str(app), "HERDR_BACKGROUND_DIR": str(images)}
    script = str(ROOT / "scripts/rotate-background.sh")
    subprocess.run([script], env=env, check=True, capture_output=True)
    config = app / "nocturne-background.json"
    assert json.loads(config.read_text())["directory"] == str(images.resolve())
    assert (app / "backgrounds/nocturne-current.jpg").read_bytes().startswith(b"\xff\xd8")
    del env["HERDR_BACKGROUND_DIR"]
    subprocess.run([script], env=env, check=True, capture_output=True)
    before = config.read_bytes()
    original = (app / "backgrounds/nocturne-current.jpg").read_bytes()
    for directory in [base / "missing", base / "empty", base / "corrupt"]:
        if directory.name != "missing":
            directory.mkdir()
        if directory.name == "corrupt":
            (directory / "broken.png").write_text("not an image")
        result = subprocess.run([script], env={**env, "HERDR_BACKGROUND_DIR": str(directory)}, capture_output=True)
        assert result.returncode != 0
        assert config.read_bytes() == before
        assert (app / "backgrounds/nocturne-current.jpg").read_bytes() == original
print("PASS: real conversion, saved folder reuse, missing/empty/corrupt image preservation")

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    initializer = str(ROOT / 'mods/modern-background/initialize.py')
    def initialize(name):
        app, home = base / name / 'app', base / name / 'home'
        subprocess.run(['python3', initializer, str(app), str(home)], check=True)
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
