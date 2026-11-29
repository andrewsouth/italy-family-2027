"""Stitch the tiles into <map>-basemap.jpg and write <map>.svg for every map in maps.py.

Run from this folder after tiles.py and route.py:  python3 build_map.py
Places come from ../data/trip.json. Each region map numbers its sights in the order the days visit them;
the numbers are saved to numbers.json so the region pages use the same ones.
Label positions: LABEL below, as place id -> (dx, dy, anchor). Anything not listed goes to the right.
"""
import glob
import json
import math

from PIL import Image, ImageEnhance

from maps import MAPS

trip = json.load(open("../data/trip.json"))
R = json.load(open("route.json"))
PLACES = {p["id"]: p for p in trip["places"]}
LAYERS = trip["layers"]
SMN = (43.776, 11.248)  # Firenze Santa Maria Novella (train only; not a place in the data)

# Short map labels (the full names are on the pages)
SHORT = {
    "nap-airport": "Naples airport", "nap-apartment": "Apartment", "nap-lungomare": "Lungomare", "nap-mann": "MANN museum",
    "nap-centrale": "Napoli Centrale", "ercolano": "Ercolano Scavi", "vesuvius": "Vesuvius", "pompeii": "Pompeii",
    "rome-apartment": "Apartment", "colosseum": "Colosseum", "vatican": "Vatican", "pantheon": "Pantheon",
    "trastevere": "Trastevere", "borghese": "Borghese", "termini": "Termini", "capitoline": "Capitoline",
    "flr-airport": "Florence airport", "villa-costanza": "Villa Costanza", "florence": "Florence", "agriturismo": "Farm (placeholder)",
    "siena": "Siena", "san-gimignano": "San Gimignano", "pienza": "Pienza", "montepulciano": "Montepulciano", "monteriggioni": "Monteriggioni",
    "venezia-sl": "Santa Lucia station", "cannaregio": "Apartment", "rialto": "Rialto", "san-marco": "San Marco", "zattere": "Zattere",
    "vce-airport": "Marco Polo airport", "mestre": "Last night (Mestre)",
    "ortisei": "Ortisei", "alpe-di-siusi": "Alpe di Siusi", "seceda": "Seceda", "col-raiser": "Col Raiser", "passo-gardena": "Passo Gardena",
    "tre-cime": "Tre Cime", "misurina": "Misurina", "cortina": "Cortina", "braies": "Lago di Braies", "bolzano": "Bolzano", "chiusa": "Chiusa",
}
LABEL = {
    # Naples
    "nap-apartment": (-14, 6, "end"), "nap-lungomare": (-14, 14, "end"), "nap-mann": (0, -22, "middle"),
    "nap-centrale": (14, -10, "start"), "nap-airport": (14, -6, "start"), "ercolano": (-14, 22, "end"),
    "pompeii": (16, 8, "start"), "vesuvius": (16, 8, "start"),
    # Rome
    "rome-apartment": (-16, 22, "end"), "pantheon": (0, -26, "middle"), "trastevere": (-16, 8, "end"),
    "capitoline": (16, 26, "start"), "colosseum": (18, 8, "start"), "vatican": (0, -26, "middle"),
    "borghese": (18, 8, "start"), "termini": (18, 8, "start"),
    # Tuscany
    "florence": (18, -4, "start"), "flr-airport": (-16, -10, "end"), "villa-costanza": (-16, 16, "end"),
    "siena": (18, 8, "start"), "monteriggioni": (-16, 6, "end"), "san-gimignano": (18, 8, "start"),
    "agriturismo": (-16, 8, "end"), "pienza": (-16, 8, "end"), "montepulciano": (0, -26, "middle"),
    # Venice
    "venezia-sl": (-16, 24, "end"), "cannaregio": (0, -24, "middle"), "rialto": (16, -6, "start"),
    "san-marco": (16, 22, "start"), "zattere": (-16, 22, "end"), "vce-airport": (16, 8, "start"), "mestre": (-16, -12, "end"),
    # Dolomites
    "ortisei": (-14, 30, "middle"), "alpe-di-siusi": (-16, 8, "end"), "seceda": (0, -22, "middle"),
    "col-raiser": (16, 20, "start"), "passo-gardena": (16, 22, "start"), "tre-cime": (0, -22, "middle"),
    "misurina": (16, 18, "start"), "cortina": (16, 8, "start"), "braies": (16, 8, "start"),
    "bolzano": (16, 8, "start"), "chiusa": (-16, 8, "end"),
}
ROUTES = {  # region -> road routes from route.json to draw (solid = transfer, dashed = day trip)
    "tuscany": [("florence_day", 1), ("siena_day", 1), ("orcia_day", 1), ("farm_in", 0)],
    "dolomites": [("dolo_in", 0), ("trecime_day", 1), ("dolo_out", 0)],
    "overview": [("farm_in", 0), ("dolo_in", 0), ("dolo_out", 0)],
}
TRAINS = {  # region -> list of station chains (lat, lon)
    "naples": [[PLACES["nap-centrale"], (40.83, 14.30), PLACES["ercolano"], (40.77, 14.43), PLACES["pompeii"]]],
    "overview": [[PLACES["nap-centrale"], PLACES["termini"], SMN, PLACES["venezia-sl"]]],
    "tuscany": [[SMN, PLACES["flr-airport"]]],
}


def ll(p):
    return (p["lat"], p["lon"]) if isinstance(p, dict) else p


def numbering(region):
    """Sights in this region, numbered in the order the days first visit them."""
    order = []
    for d in trip["days"]:
        for pid in d["places"]:
            p = PLACES[pid]
            if p["layer"] == region and p["kind"] in ("sight", "trailhead", "food") and pid not in order:
                order.append(pid)
    return {pid: i + 1 for i, pid in enumerate(order)}


def rdp(pts, eps):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); (x1, y1), (x2, y2) = pts[a], pts[b]; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        best, bi = 0, -1
        for i in range(a + 1, b):
            d = abs(dy * (pts[i][0] - x1) - dx * (pts[i][1] - y1)) / L if L > 1e-6 else math.hypot(pts[i][0] - x1, pts[i][1] - y1)
            if d > best: best, bi = d, i
        if best > eps: keep[bi] = True; stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


HALO = 'paint-order="stroke" stroke="#f7f6f2" stroke-width="7" stroke-linejoin="round"'
numbers = {}

for name, m in MAPS.items():
    W, E, S, N = m["bbox"]; Z = m["zoom"]; OUT_W = m["width"]

    def tx(lon): return (lon + 180) / 360 * 2 ** Z * 256
    def ty(lat):
        r = math.radians(lat)
        return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** Z * 256

    X0, Y0 = tx(W), ty(N); CW, CH = tx(E) - X0, ty(S) - Y0
    K = OUT_W / CW; OUT_H = round(CH * K)

    def P(lat, lon): return ((tx(lon) - X0) * K, (ty(lat) - Y0) * K)

    def path(coords_lonlat, eps=0.8):
        pts = rdp([P(lat, lon) for lon, lat in coords_lonlat], eps)
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    # basemap
    tiles = glob.glob(f"tiles/{name}/{Z}_*.jpg")
    key = lambda t: tuple(int(v) for v in t.split("/")[-1][:-4].split("_")[1:])
    xs = sorted({key(t)[0] for t in tiles}); ys = sorted({key(t)[1] for t in tiles})
    big = Image.new("RGB", ((xs[-1] - xs[0] + 1) * 256, (ys[-1] - ys[0] + 1) * 256))
    for t in tiles:
        x, y = key(t)
        big.paste(Image.open(t).convert("RGB"), ((x - xs[0]) * 256, (y - ys[0]) * 256))
    ox, oy = X0 - xs[0] * 256, Y0 - ys[0] * 256
    im = big.crop((round(ox), round(oy), round(ox + CW), round(oy + CH))).resize((OUT_W, OUT_H), Image.LANCZOS)
    if m["base"] == "relief":
        im = ImageEnhance.Color(im).enhance(0.6); im = ImageEnhance.Brightness(im).enhance(1.04)
    im.save(f"{name}-basemap.jpg", quality=72, optimize=True, progressive=True)

    s = OUT_W / 1400  # scale marks for narrower maps
    o = [f'<svg viewBox="0 0 {OUT_W} {OUT_H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial,Helvetica,sans-serif">',
         f'<image href="{{{{basemap:{name}}}}}" x="0" y="0" width="{OUT_W}" height="{OUT_H}"/>']

    # roads (van days)
    for k, dashed in ROUTES.get(name, []):
        d = path(R["routes"][k]["coords"])
        o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{8 * s:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/>')
        dash = f' stroke-dasharray="{8 * s:.0f} {6 * s:.0f}"' if dashed else ""
        color = "#a5803c" if dashed else "#9b3b2e"
        o.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{(3.4 if dashed else 4.6) * s:.1f}"{dash} stroke-linecap="round" stroke-linejoin="round"/>')
    # trains
    for chain in TRAINS.get(name, []):
        d = "M" + " L".join("{:.1f},{:.1f}".format(*P(*ll(p))) for p in chain)
        o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{8 * s:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>')
        o.append(f'<path d="{d}" fill="none" stroke="#18263a" stroke-width="{3.6 * s:.1f}" stroke-dasharray="{2 * s:.0f} {9 * s:.0f}" stroke-linecap="round" stroke-linejoin="round"/>')

    if name == "overview":
        # one marker per region, colored by layer, plus the two airports used
        hubs = [("naples", "nap-apartment", "Naples", "Aug 4–5 · 2 nights", -20, -34, "end"),
                ("rome", "rome-apartment", "Rome", "Aug 6–8 · 3 nights", 18, 8, "start"),
                ("tuscany", "agriturismo", "Tuscany", "Aug 9–12 · 4 nights", 18, 8, "start"),
                ("venice", "cannaregio", "Venice", "Aug 13 · 1 night", 20, 34, "start"),
                ("dolomites", "ortisei", "Dolomites", "Aug 14–18 · 5 nights", 18, 8, "start")]
        for x, y, label in [(*P(*ll(PLACES["florence"])), "Florence")]:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#18263a" stroke="#fff" stroke-width="2"/>'
                     f'<text x="{x - 12:.1f}" y="{y + 5:.1f}" text-anchor="end" font-size="20" fill="#2b2f35" {HALO}>{label}</text>')
        for region, pid, label, sub, dx, dy, anc in hubs:
            x, y = P(*ll(PLACES[pid])); c = LAYERS[region]["color"]
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{c}" stroke="#fff" stroke-width="3.5"/>')
            o.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anc}" font-family="Georgia,serif" font-size="32" fill="#18263a" {HALO}>{label}</text>')
            o.append(f'<text x="{x + dx:.1f}" y="{y + dy + 26:.1f}" text-anchor="{anc}" font-family="Georgia,serif" font-style="italic" font-size="21" fill="#8a6a2e" {HALO}>{sub}</text>')
        for pid, lab, dx, dy, anc in [("nap-airport", "Fly in: Naples", 14, -10, "start"), ("vce-airport", "Fly home: Venice", 16, -6, "start")]:
            x, y = P(*ll(PLACES[pid]))
            o.append(f'<rect x="{x - 7:.1f}" y="{y - 7:.1f}" width="14" height="14" fill="#3b4452" stroke="#fff" stroke-width="2.5" transform="rotate(45 {x:.1f} {y:.1f})"/>')
            o.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anc}" font-size="19" fill="#3b4452" {HALO}>{lab}</text>')
        for lat, lon, lab in [(42.6, 10.75, "Tyrrhenian Sea"), (43.6, 13.9, "Adriatic Sea")]:
            x, y = P(lat, lon)
            o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="22" font-style="italic" letter-spacing="3" fill="#4d6a86" opacity=".85">{lab}</text>')
    else:
        nums = numbering(name); numbers[name] = nums
        inside = [p for p in trip["places"] if W <= p["lon"] <= E and S <= p["lat"] <= N]
        badges, labels = [], []
        for p in inside:
            x, y = P(p["lat"], p["lon"]); pid = p["id"]
            dx, dy, anc = LABEL.get(pid, (16, 8, "start"))
            if pid in nums:
                r = 17
                badges.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#18263a" stroke="#fff" stroke-width="3"/>'
                              f'<text x="{x:.1f}" y="{y + 7:.1f}" text-anchor="middle" font-family="Georgia,serif" font-size="20" fill="#fff">{nums[pid]}</text>')
                size, font, fill = 26, "Georgia,serif", "#18263a"
                dx += 6 if dx > 0 else (-6 if dx < 0 else 0)
            elif p["kind"] == "lodging":
                badges.append(f'<path d="M{x - 11:.1f},{y + 9:.1f} V{y - 2:.1f} L{x:.1f},{y - 12:.1f} L{x + 11:.1f},{y - 2:.1f} V{y + 9:.1f} Z" fill="{LAYERS[name]["color"]}" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>')
                size, font, fill = 21, "Arial,Helvetica,sans-serif", "#2b2f35"
            else:
                badges.append(f'<rect x="{x - 7:.1f}" y="{y - 7:.1f}" width="14" height="14" fill="#3b4452" stroke="#fff" stroke-width="2.5" transform="rotate(45 {x:.1f} {y:.1f})"/>')
                size, font, fill = 19, "Arial,Helvetica,sans-serif", "#3b4452"
            labels.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anc}" font-family="{font}" font-size="{size}" fill="{fill}" {HALO}>{SHORT.get(pid, p["name"])}</text>')
        o += labels + badges

    # north arrow, scale bar, credit
    km = {"overview": 100, "naples": 5, "rome": 0.5, "tuscany": 10, "venice": 0.5, "dolomites": 10}[name]
    lat0 = (S + N) / 2
    bar = abs(P(lat0, W)[0] - P(lat0, W + km / (111.32 * math.cos(math.radians(lat0))))[0])
    sx, sy = OUT_W - 50 - bar, OUT_H - 50
    unit = f"{int(km * 1000)} m" if km < 1 else f"{km:g} km"
    o.append(f'<g transform="translate({OUT_W - 56} 70)" fill="#18263a"><path d="M0,-28 L11,10 L0,3 L-11,10 Z"/><text y="36" text-anchor="middle" font-size="20" font-family="Georgia,serif">N</text></g>')
    o.append(f'<g font-size="17" fill="#2b2f35"><rect x="{sx - 14:.0f}" y="{sy - 34}" width="{bar + 28:.0f}" height="50" rx="5" fill="#f7f6f2" fill-opacity=".85"/>'
             f'<line x1="{sx:.1f}" y1="{sy}" x2="{sx + bar:.1f}" y2="{sy}" stroke="#2b2f35" stroke-width="3"/>'
             f'<line x1="{sx:.1f}" y1="{sy - 7}" x2="{sx:.1f}" y2="{sy + 7}" stroke="#2b2f35" stroke-width="3"/>'
             f'<line x1="{sx + bar:.1f}" y1="{sy - 7}" x2="{sx + bar:.1f}" y2="{sy + 7}" stroke="#2b2f35" stroke-width="3"/>'
             f'<text x="{sx:.1f}" y="{sy - 12}">0</text><text x="{sx + bar:.1f}" y="{sy - 12}" text-anchor="end">{unit}</text></g>')
    credit = "Esri, HERE, Garmin · © OpenStreetMap contributors" if m["base"] == "gray" else "Relief: Esri, USGS · Roads: © OpenStreetMap contributors"
    o.append(f'<text x="12" y="{OUT_H - 12}" font-size="14" fill="#4a4f57" {HALO}>{credit}</text>')
    o.append("</svg>")
    open(f"{name}.svg", "w").write("\n".join(o))
    print(name, OUT_W, "x", OUT_H, f"{len(chr(10).join(o)) // 1024} KB")

json.dump(numbers, open("numbers.json", "w"), indent=1)
