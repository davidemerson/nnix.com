"""Render every sheet into static/images/sculpture-mold/.
Run from anywhere: python3 scripts/drawings/sculpture-mold/build.py"""
import runpy, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
for f in sorted(here.glob("sheet*.py")):
    runpy.run_path(str(f), run_name="__main__")
    print("rendered", f.name)
