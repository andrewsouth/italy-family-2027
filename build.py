"""Build the website: src/*.html -> the eight pages in the repo root.

GitHub Pages serves the repo root, so the built pages sit next to images/ and map/.
Run from this folder after any edit to src/ or data/trip.json:   python3 build.py
(If places, routes, or map labels change, first run:  cd map && python3 build_map.py)

The trip itself (places, days, bookings) lives in data/trip.json. The pages pull it in with placeholders:
  {{nav}}               the shared top bar
  {{photo:name}}        images/name.jpg
  {{map:name}}          map/name.svg with its basemap (overview, naples, rome, tuscany, venice, dolomites)
  {{itinerary}}         the 17-day table (tour page)
  {{days:region}}       day cards for one region
  {{stops:region}}      numbered stop cards for one region (numbers match the map)
  {{bookings:region}}   what to book ahead for one region (no prices)
  {{costs}}             every booking with its price (plan page only)
  {{daylinks}}          each day in Google Maps (links page)
  {{bookinglinks}}      the official booking sites (links page)
  {{sources}}           research sources (links page)
  {{credits}}           photo and map credits for the photos used on that page
The build fails if a placeholder is left unfilled, or if a price (€ or $) shows up anywhere but the plan page.
"""
import datetime
import html
import json
import pathlib
import re
import urllib.parse

here = pathlib.Path(__file__).parent
SITE = "https://andrewsouth.github.io/italy-family-2027/"
DESC = "The South family's Italy trip, 2027: Naples, Rome, Tuscany, Venice, and the Dolomites in sixteen nights."
BRAND = "Italy 2027"
PDF = "italy-2027-brochure.pdf"

# Pages in nav order: (source file, nav label). Add a page here to put it in the top bar.
PAGES = [("index.html", "Tour"), ("naples.html", "Naples"), ("rome.html", "Rome"), ("tuscany.html", "Tuscany"),
         ("venice.html", "Venice"), ("dolomites.html", "Dolomites"), ("plan.html", "Plan and costs"), ("links.html", "Links")]
PRICED = {"plan.html"}  # the only page allowed to show costs (Andrew's rule)

trip = json.loads((here / "data" / "trip.json").read_text())
PLACES = {p["id"]: p for p in trip["places"]}
LAYERS = trip["layers"]
NUMBERS = json.loads((here / "map" / "numbers.json").read_text())
credits = {c["name"]: c for c in json.loads((here / "images" / "credits.json").read_text())}

# Which region page each day belongs on (by its overnight base)
BASE_REGION = {"Naples": "naples", "Rome": "rome", "Tuscany": "tuscany", "Venice": "venice",
               "Val Gardena": "dolomites", "Venice airport": "dolomites", None: "venice"}
REGION_NAME = {"naples": "Naples", "rome": "Rome", "tuscany": "Tuscany", "venice": "Venice", "dolomites": "Dolomites"}
# Photo for each numbered stop (None = text-only card)
STOP_PHOTO = {"nap-lungomare": "casteldellovo", "pompeii": "pompeii", "vesuvius": "vesuvius", "nap-mann": "spaccanapoli",
              "pantheon": "pantheon", "vatican": "stpeters", "colosseum": "colosseum", "capitoline": "rome",
              "trastevere": "trastevere", "borghese": "borghese",
              "florence": "florence", "siena": "siena", "san-gimignano": "sangimignano", "pienza": None,
              "montepulciano": None, "monteriggioni": "monteriggioni",
              "rialto": "rialto", "zattere": "venice", "san-marco": "sanmarco",
              "alpe-di-siusi": "siusi", "seceda": "seceda", "tre-cime": "trecime", "misurina": "misurina",
              "cortina": None, "passo-gardena": "dolomites", "braies": "braies"}
# Public wording where the data's note carries a price or needs a gentler line
PUBLIC_NOTE = {
    "pantheon": "The wander loop: Pantheon, Piazza Navona, and the Trevi Fountain. The Pantheon now needs a ticket; book online.",
    "villa-costanza": "Park-and-ride right off the A1, with the T2 tram into the centre in 20 minutes.",
    "misurina": "A mountain lake with the Tre Cime behind it, on the way back from the loop: a good place for a break.",
    "rialto": "The oldest bridge over the Grand Canal, with the Rialto market beside it (busiest in the morning).",
    "zattere": "The long, sunny waterfront of Dorsoduro, facing the Giudecca canal: the place for an evening walk and a gelato.",
    "nap-mann": "Where Pompeii's mosaics and frescoes actually are, on the edge of old Naples (Spaccanapoli, pictured). Closed Tuesdays.",
}
LABEL = {"cover": "Seceda (cover)", "closing": "Grand Canal and Rialto", "naples": "Naples and Vesuvius",
         "casteldellovo": "Castel dell'Ovo", "pompeii": "Pompeii forum", "vesuvius": "Vesuvius crater", "spaccanapoli": "Spaccanapoli",
         "rome": "Colosseum and forum", "colosseum": "Colosseum", "stpeters": "St Peter's", "pantheon": "Pantheon",
         "trevi": "Trevi Fountain", "trastevere": "Ponte Sisto", "borghese": "Borghese Gallery", "florence": "Florence",
         "pontevecchio": "Ponte Vecchio", "siena": "Piazza del Campo", "sangimignano": "San Gimignano",
         "monteriggioni": "Monteriggioni", "venice": "Grand Canal", "rialto": "Rialto", "sanmarco": "San Marco",
         "cannaregio": "Cannaregio", "dolomites": "Passo Gardena", "ortisei": "Ortisei", "siusi": "Alpe di Siusi",
         "seceda": "Seceda", "trecime": "Tre Cime loop", "misurina": "Lago di Misurina", "braies": "Lago di Braies"}

NAV_CSS = """
.sitenav{background:#18263a;color:#f2f1ec;font-family:Arial,Helvetica,sans-serif;font-size:.86rem;position:sticky;top:0;z-index:10}
.sitenav .in{max-width:960px;margin:0 auto;display:flex;align-items:center;gap:4px 16px;flex-wrap:wrap;padding:9px max(16px,env(safe-area-inset-right,0px)) 9px max(16px,env(safe-area-inset-left,0px))}
.sitenav .brand{font-family:Georgia,"Times New Roman",serif;font-size:1rem;color:#f2f1ec;text-decoration:none;margin-right:auto}
.sitenav a.pg{color:#b9c0c8;text-decoration:none;padding:3px 0;border-bottom:2px solid transparent;white-space:nowrap}
.sitenav a.pg:hover{color:#f2f1ec}
.sitenav a.pg[aria-current]{color:#f2f1ec;border-bottom-color:#d6b06a}
@media (max-width:640px){.sitenav .in{gap:2px 12px}.sitenav .brand{flex-basis:100%}}
body{margin:0}
@media print{.sitenav{display:none}}
"""


def esc(s): return html.escape(s or "", quote=False)


def md(s):
    """The data uses **bold**; turn it into <b>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%a')} {d.strftime('%b')} {d.day}"


def badge(pid):
    for region, nums in NUMBERS.items():
        if pid in nums:
            return f'<span class="n" style="background:{LAYERS[region]["color"]}">{nums[pid]}</span>'
    return ""


def region_of_day(day): return BASE_REGION[day["base"]]


def nav(current):
    links = "".join(f'<a class="pg" href="{f}"{" aria-current=page" if f == current else ""}>{label}</a>' for f, label in PAGES)
    links += f'<a class="pg" href="{PDF}" target="_blank" rel="noopener">Brochure (PDF)</a>'
    return f'<nav class="sitenav" aria-label="Site"><div class="in"><a class="brand" href="index.html">{BRAND}</a>{links}</div></nav>'


def map_svg(name):
    svg = (here / "map" / f"{name}.svg").read_text()
    return svg.replace("{{basemap:" + name + "}}", f"map/{name}-basemap.jpg")


def itinerary():
    rows = ['<div class="r hd"><span>Day</span><span>Plan and overnight</span><span>Highlights</span></div>']
    for d in trip["days"]:
        reg = region_of_day(d)
        stops = " ".join(f'{badge(p)}{esc(PLACES[p]["name"].split(" — ")[0])}' for p in d["places"] if badge(p))
        base = f'Overnight · {esc(d["base"])}' if d["base"] else "Fly home"
        rows.append(f'<div class="r"><span class="d" style="color:{LAYERS[reg]["color"]}">{d["n"]}</span>'
                    f'<div><h3>{esc(d["title"])}</h3><span class="ov">{nice_date(d["date"])} · {base}</span></div>'
                    f'<p>{stops or esc(d["body"].split(".")[0]) + "."}</p></div>')
    return "\n".join(rows)


def days(region):
    out = ['<ol class="days">']
    for d in trip["days"]:
        if region_of_day(d) != region:
            continue
        stops = "".join(f'<li>{badge(p)}{esc(PLACES[p]["name"])}</li>' for p in d["places"])
        base = f'Overnight · {esc(d["base"])}' if d["base"] else "Fly home"
        out.append(f'<li class="day"><div class="dhead"><span class="dn">Day {d["n"]}</span><h3>{esc(d["title"])}</h3>'
                   f'<span class="when">{nice_date(d["date"])}</span></div><p>{md(d["body"])}</p>'
                   f'<ul class="where">{stops}</ul><p class="base">{base}</p></li>')
    out.append("</ol>")
    return "\n".join(out)


def stops(region):
    nums = NUMBERS[region]
    cards = []
    for pid, n in sorted(nums.items(), key=lambda kv: kv[1]):
        p = PLACES[pid]
        photo = STOP_PHOTO.get(pid)
        fig = (f'<figure><img src="{{{{photo:{photo}}}}}" alt="{esc(LABEL.get(photo, p["name"]))}" loading="lazy">'
               f'<span class="num">{n}</span></figure>') if photo else f'<div class="nophoto"><span class="num">{n}</span></div>'
        dayn = [str(d["n"]) for d in trip["days"] if pid in d["places"]]
        when = ("Day " if len(dayn) == 1 else "Days ") + " and ".join(dayn)
        note = PUBLIC_NOTE.get(pid, p.get("note", ""))
        book = ' <span class="book">Book ahead</span>' if p.get("booking", {}).get("required") else ""
        cards.append(f'<article class="stop{"" if photo else " plain"}">{fig}<div class="tx"><span class="where">{when}</span>'
                     f'<h3>{esc(p["name"])}{book}</h3><p>{md(note)}</p></div></article>')
    return '<div class="stops">' + "\n".join(cards) + "</div>"


def bookings(region):
    rows = []
    for p in trip["places"]:
        b = p.get("booking")
        if p["layer"] != region or not b:
            continue
        link = f' <a href="{esc(b["url"])}">Official site</a>' if b.get("url") else ""
        need = "Required" if b.get("required") else "Optional"
        rows.append(f'<li><b>{esc(p["name"])}</b> <span class="tag">{need}</span><small>Opens: {esc(b.get("opens", "check"))}. '
                    f'{esc(b.get("note", ""))}{link}</small></li>')
    if not rows:
        return '<p class="note">Nothing here needs booking ahead beyond the lodging.</p>'
    return '<ul class="book-list">' + "\n".join(rows) + "</ul>"


def costs():
    rows = ['<tr><th>What</th><th>Region</th><th>Price</th><th>Booking opens</th></tr>']
    for p in trip["places"]:
        b = p.get("booking")
        if not b:
            continue
        name = f'<a href="{esc(b["url"])}">{esc(p["name"])}</a>' if b.get("url") else esc(p["name"])
        rows.append(f'<tr><td>{name}</td><td>{REGION_NAME.get(p["layer"], "")}</td><td>{esc(b.get("price", ""))}</td>'
                    f'<td>{esc(b.get("opens", ""))}</td></tr>')
    for r in trip["routes"]:
        if r["mode"] == "train":
            note = r.get("note", "")
            rows.append(f'<tr><td>Train: {esc(PLACES[r["from"]]["name"])} to {esc(PLACES[r["to"]]["name"])} ({esc(r["duration"])})</td>'
                        f'<td>Transport</td><td>{esc(note) if "€" in note else "see the fare estimate below"}</td><td>Fares open about 4 months ahead</td></tr>')
    return '<div class="tbl"><table>' + "\n".join(rows) + "</table></div>"


def gmaps(names, mode):
    names = [n for n in names if n]
    q = {"api": "1", "origin": names[0], "destination": names[-1], "travelmode": mode}
    if len(names) > 2:
        q["waypoints"] = "|".join(names[1:-1])
    return "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(q)


SEARCH = {  # what to type into Google Maps for each place (apartments are areas only, never addresses)
    "nap-airport": "Naples International Airport", "nap-apartment": "Chiaia, Naples", "nap-lungomare": "Castel dell'Ovo, Naples",
    "nap-mann": "Museo Archeologico Nazionale di Napoli", "nap-centrale": "Napoli Centrale", "ercolano": "Ercolano Scavi station",
    "vesuvius": "Mount Vesuvius crater", "pompeii": "Pompeii Archaeological Park", "rome-apartment": "Campo de' Fiori, Rome",
    "colosseum": "Colosseum, Rome", "vatican": "Vatican Museums", "pantheon": "Pantheon, Rome", "trastevere": "Trastevere, Rome",
    "borghese": "Galleria Borghese", "termini": "Roma Termini", "capitoline": "Terrazza del Tabularium, Rome",
    "flr-airport": "Florence Airport Peretola", "villa-costanza": "Villa Costanza parking, Scandicci", "florence": "Florence Cathedral",
    "agriturismo": "Siena, Italy", "siena": "Piazza del Campo, Siena", "san-gimignano": "San Gimignano", "pienza": "Pienza",
    "montepulciano": "Montepulciano", "monteriggioni": "Monteriggioni", "venezia-sl": "Venezia Santa Lucia",
    "cannaregio": "Cannaregio, Venice", "rialto": "Rialto Bridge", "san-marco": "Piazza San Marco", "zattere": "Zattere, Venice",
    "vce-airport": "Venice Marco Polo Airport", "mestre": "Tessera, Venice", "ortisei": "Ortisei", "alpe-di-siusi": "Compatsch, Alpe di Siusi",
    "seceda": "Seceda cable car Ortisei", "col-raiser": "Col Raiser cable car", "passo-gardena": "Passo Gardena",
    "tre-cime": "Rifugio Auronzo", "misurina": "Lago di Misurina", "cortina": "Cortina d'Ampezzo", "braies": "Lago di Braies",
    "bolzano": "Bolzano", "chiusa": "Chiusa, South Tyrol",
}


def daylinks():
    out = ['<ul class="links">']
    for d in trip["days"]:
        ids = list(dict.fromkeys(d["places"]))
        if len(ids) < 2:
            continue
        drive = any(PLACES[i]["layer"] in ("tuscany", "dolomites") for i in ids) and d["n"] not in (7, 10)
        mode = "driving" if drive else ("walking" if region_of_day(d) in ("rome", "venice") else "transit")
        url = gmaps([SEARCH[i] for i in ids], mode)
        names = " → ".join(esc(PLACES[i]["name"]) for i in ids)
        out.append(f'<li><a href="{esc(url)}">Day {d["n"]}: {esc(d["title"])}</a><small>{names} · {mode}</small></li>')
    out.append("</ul>")
    return "\n".join(out)


def bookinglinks():
    out = ['<ul class="links cols">']
    for p in trip["places"]:
        b = p.get("booking") or {}
        if b.get("url"):
            out.append(f'<li><a href="{esc(b["url"])}">{esc(p["name"])}</a><small>Opens: {esc(b.get("opens", ""))}</small></li>')
    out.append("</ul>")
    return "\n".join(out)


def sources():
    return '<ul class="links">' + "".join(f'<li><a href="{esc(s["url"])}">{esc(s["title"])}</a></li>' for s in trip["sources"]) + "</ul>"


for name, _ in PAGES:
    src = (here / "src" / name).read_text()
    # data-driven blocks first (they can contain photo placeholders)
    src = src.replace("{{itinerary}}", itinerary()).replace("{{costs}}", costs()).replace("{{daylinks}}", daylinks())
    src = src.replace("{{bookinglinks}}", bookinglinks()).replace("{{sources}}", sources())
    src = re.sub(r"\{\{days:(\w+)\}\}", lambda m: days(m.group(1)), src)
    src = re.sub(r"\{\{stops:(\w+)\}\}", lambda m: stops(m.group(1)), src)
    src = re.sub(r"\{\{bookings:(\w+)\}\}", lambda m: bookings(m.group(1)), src)
    used, maps_used = [], []

    def photo(m):
        used.append(m.group(1))
        assert (here / "images" / f"{m.group(1)}.jpg").exists(), m.group(1)
        return f"images/{m.group(1)}.jpg"

    def mapfill(m):
        maps_used.append(m.group(1))
        return map_svg(m.group(1))

    src = re.sub(r"\{\{photo:(\w+)\}\}", photo, src)
    src = re.sub(r"\{\{map:(\w+)\}\}", mapfill, src)
    src = src.replace("{{nav}}", nav(name))
    if "{{credits}}" in src:
        parts = [f'{LABEL.get(n, n)}: <a href="{html.escape(credits[n]["page"])}">{html.escape(credits[n]["artist"])}</a>, '
                 f'{html.escape(credits[n]["license"])}' for n in dict.fromkeys(used)]
        mapc = ""
        if maps_used:
            gray = any(m in ("rome", "venice") for m in maps_used)
            mapc = (" Maps: relief by Esri and USGS" + ("; city streets by Esri, HERE, and Garmin" if gray else "") +
                    "; roads © OpenStreetMap contributors.")
        src = src.replace("{{credits}}", ("Photos from Wikimedia Commons. " + "; ".join(parts) + "." if parts else "") + mapc)
    left = re.findall(r"\{\{[^}]*\}\}", src)
    assert not left, f"{name}: unfilled {left}"
    if name not in PRICED:
        text = re.sub(r"<style>.*?</style>|<svg.*?</svg>", "", src, flags=re.S)
        money = re.findall(r".{0,40}[€$]\s?\d.{0,20}", text)
        assert not money, f"{name}: prices belong on the plan page only: {money}"

    # split the source into head (charset, title, style) and body, then wrap as a full page
    cut = src.index("</style>") + len("</style>")
    head, body = src[:cut], src[cut:]
    head = head.replace('<meta charset="utf-8">', "").replace("</style>", NAV_CSS + "</style>")
    title = re.search(r"<title>(.*?)</title>", head).group(1)
    url = SITE + ("" if name == "index.html" else name)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{DESC}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{DESC}">
<meta property="og:image" content="{SITE}images/cover.jpg">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
{head.strip()}
</head>
<body>
{body.strip()}
</body>
</html>
"""
    (here / name).write_text(page)
    print(f"{name}: {len(page) // 1024} KB, photos: {len(set(used))}, maps: {maps_used}")
