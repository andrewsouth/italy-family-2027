"""Render a map to a JPEG, or a page to the brochure PDF, with headless Chrome.

Run from the repo root:
  python3 tools/render.py map overview route-map.jpg      # map/overview.svg -> route-map.jpg
  python3 tools/render.py pdf index.html italy-2027.pdf   # print the built page to PDF

For the PDF, serve nothing: Chrome opens the built page straight from disk (images use relative paths).
"""
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FLAGS = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
         "--virtual-time-budget=8000"]

kind, name, out = sys.argv[1], sys.argv[2], ROOT / sys.argv[3]
if kind == "map":
    svg = (ROOT / "map" / f"{name}.svg").read_text().replace("{{basemap:" + name + "}}", f"{name}-basemap.jpg")
    w, h = [int(float(v)) for v in svg.split('viewBox="0 0 ')[1].split('"')[0].split()]
    page = ROOT / "map" / f"_render_{name}.html"
    page.write_text(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0}}svg{{display:block;width:{w}px;height:{h}px}}</style>{svg}')
    png = pathlib.Path(tempfile.mkdtemp()) / "shot.png"
    try:
        subprocess.run([CHROME, *FLAGS, "--force-device-scale-factor=2", f"--window-size={w},{h}", f"--screenshot={png}", page.as_uri()], check=True, capture_output=True)
    finally:
        page.unlink()
    Image.open(png).convert("RGB").save(out, quality=86, optimize=True, progressive=True)
elif kind == "pdf":
    subprocess.run([CHROME, *FLAGS, f"--print-to-pdf={out}", (ROOT / name).as_uri()], check=True, capture_output=True)
print("wrote", out.relative_to(ROOT) if out.is_relative_to(ROOT) else out)
