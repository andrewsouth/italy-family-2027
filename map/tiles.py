"""Download the Esri basemap tiles for every map in maps.py into tiles/<map>/ (git-ignored).

Run from this folder:  python3 tiles.py
Only missing tiles are downloaded. python3 here has no HTTPS certificates, so this uses curl.
"""
import math
import os
import subprocess

from maps import BASES, MAPS


def tx(lon, z): return (lon + 180) / 360 * 2 ** z
def ty(lat, z):
    r = math.radians(lat)
    return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z


for name, m in MAPS.items():
    W, E, S, N = m["bbox"]; Z = m["zoom"]
    x0, x1, y0, y1 = int(tx(W, Z)), int(tx(E, Z)), int(ty(N, Z)), int(ty(S, Z))
    folder = f"tiles/{name}"
    os.makedirs(folder, exist_ok=True)
    n = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            f = f"{folder}/{Z}_{x}_{y}.jpg"
            if not os.path.exists(f):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/{BASES[m['base']]}/MapServer/tile/{Z}/{y}/{x}"
                subprocess.run(["curl", "-s", "-f", "-A", "trip-map-builder/1.0", "-o", f, url], check=True)
                n += 1
    print(name, f"{(x1 - x0 + 1) * (y1 - y0 + 1)} tiles, downloaded {n}")
