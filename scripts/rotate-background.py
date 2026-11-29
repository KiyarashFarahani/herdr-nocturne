"""Portable background picker: python3 scripts/rotate-background.py (Windows: py -3)."""
from pathlib import Path
import runpy
import sys

sys.argv = [sys.argv[0], '--fixed', *sys.argv[1:]]
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'mods/modern-background/initialize.py'), run_name='__main__')
