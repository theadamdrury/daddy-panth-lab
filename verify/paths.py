"""Repo paths and pwsh discovery for the verify suites."""
import os, shutil
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
DATA = REPO / 'data'
SRC = REPO / 'src'
BOOKS = SRC / 'books'
LAB = REPO / 'releases' / 'daddy-panth-lab.html'
LINK = REPO / 'link' / 'DaddyPanthLink.ps1'
VERIFY = REPO / 'verify'
V3 = VERIFY / 'v3'

def pwsh():
    for c in (os.environ.get('PWSH'), shutil.which('pwsh'), '/workspace/tools-pwsh/pwsh/pwsh'):
        if c and os.path.isfile(c):
            return c
    raise SystemExit('pwsh not found. Install PowerShell 7+ and put it on PATH, or set PWSH.')
