"""Repo-root paths. Import from any file under src/."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
SRC = ROOT / 'src'
BASE = SRC / 'base' / 'Daddy Panth Lab.html'
OUT = ROOT / 'releases' / 'daddy-panth-lab.html'
BOOKS = SRC / 'books'
