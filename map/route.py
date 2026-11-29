"""Fetch the road routes (the van days) from the public OSRM router into route.json.

Run from this folder:  python3 route.py
Trains are not routed: build_map.py draws them as dashed lines between stations.
Points are (lat, lon).
"""
import json
import subprocess
import time

P = {
    "flr": (43.810, 11.203), "farm": (43.220, 11.400), "costanza": (43.755, 11.190),
    "siena": (43.318, 11.330), "sangim": (43.468, 11.043), "pienza": (43.077, 11.679), "montep": (43.093, 11.781),
    "vce": (45.505, 12.351), "verona": (45.44, 10.99), "trento": (46.07, 11.12), "bolzano": (46.50, 11.35),
    "chiusa": (46.64, 11.57), "ortisei": (46.575, 11.672), "gardena": (46.550, 11.810), "cortina": (46.540, 12.140),
    "misurina": (46.580, 12.250), "auronzo": (46.612, 12.296), "braies": (46.690, 12.080), "dobbiaco": (46.733, 12.220),
    "belluno": (46.140, 12.220), "mestre": (45.490, 12.243),
}
# key: (stops in order, label)
SEG = {
    "farm_in": (["flr", "farm"], "Van from Florence airport to the farm"),
    "florence_day": (["farm", "costanza"], "Florence day: park at Villa Costanza"),
    "siena_day": (["farm", "siena", "sangim", "farm"], "Siena and San Gimignano"),
    "orcia_day": (["farm", "pienza", "montep", "farm"], "Or: Pienza and Montepulciano"),
    "farm_out": (["farm", "flr"], "Van back to Florence airport"),
    "dolo_in": (["vce", "verona", "trento", "bolzano", "chiusa", "ortisei"], "Venice airport to Ortisei by the A4 and A22"),
    "trecime_day": (["ortisei", "gardena", "cortina", "misurina", "auronzo", "misurina", "cortina", "gardena", "ortisei"], "Tre Cime day"),
    "dolo_out": (["ortisei", "gardena", "dobbiaco", "braies", "dobbiaco", "cortina", "belluno", "mestre"], "Out by Braies, Cortina and Belluno"),
}
out = {}
for k, (seq, label) in SEG.items():
    co = ";".join(f"{P[s][1]},{P[s][0]}" for s in seq)
    url = f"https://router.project-osrm.org/route/v1/driving/{co}?overview=full&geometries=geojson"
    d = json.loads(subprocess.run(["curl", "-s", "-A", "trip-map-builder/1.0", url], capture_output=True, text=True, timeout=90).stdout)
    r = d["routes"][0]
    out[k] = {"label": label, "coords": [[round(x, 5), round(y, 5)] for x, y in r["geometry"]["coordinates"]],
              "km": round(r["distance"] / 1000), "hours": round(r["duration"] / 3600, 1),
              "legs": [round(l["distance"] / 1000) for l in r["legs"]]}
    print(k, out[k]["km"], "km", out[k]["hours"], "h", out[k]["legs"])
    time.sleep(1.2)
json.dump({"points": P, "routes": out}, open("route.json", "w"))
