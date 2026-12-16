"""Render every sheet for this project into static/images/cello-stand/.
Run from anywhere: python3 scripts/drawings/cello-stand/build.py"""
import runpy
from pathlib import Path
here = Path(__file__).resolve().parent
for f in sorted(here.glob("sheet*.py")):
    runpy.run_path(str(f), run_name="__main__")
    print("rendered", f.name)
