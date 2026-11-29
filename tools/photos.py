"""Download the site photos from Wikimedia Commons and write images/credits.json.

Run from the repo root:  python3 tools/photos.py
Only missing photos are downloaded. To swap one, change its file title below, delete the old JPEG, and rerun.
Wikimedia rate-limits odd thumbnail widths, so this asks for 1280 px (1920 for wide banners).
python3 on Andrew's Macs has no HTTPS certificates set up, so everything goes through curl.
"""
import html
import json
import pathlib
import re
import subprocess
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "images"
UA = "trip-site-builder/1.0 (personal family trip page)"

# name -> (Commons file title, width)
PHOTOS = {
    "cover": ("Odle, Puez, Sella and Langkofel groups from Seceda, South Tyrol.jpg", 1920),
    "closing": ("Panorama of Canal Grande and Ponte di Rialto, Venice - September 2017.jpg", 1920),
    # Naples
    "naples": ("Naples from the Castello Sant Elmo with Abbazia San Martino the port and the Vesuv.jpg", 1920),
    "casteldellovo": ("Castel dell'Ovo (Naples) 02.jpg", 1280),
    "pompeii": ("Forum (Pompeii) and the Vesuvio.jpg", 1280),
    "vesuvius": ("Crater rim volcano Vesuvius - Campania - Italy - July 9th 2013 - 01.jpg", 1280),
    "spaccanapoli": ("Naples spaccanapoli.JPG", 1280),
    # Rome
    "rome": ("Colosseum of Rome and Roman forum.jpg", 1920),
    "colosseum": ("Colosseum in Rome, Italy - April 2007.jpg", 1280),
    "stpeters": ("Basilica Sancti Petri blue hour.jpg", 1280),
    "pantheon": ("Pantheon (Rome), Dome interior.jpg", 1280),
    "trevi": ("Fontaine Trevi - Rome.jpg", 1280),
    "trastevere": ("Ponte Sisto at Night.jpg", 1280),
    "borghese": ("Galleria borghese facade.jpg", 1280),
    # Tuscany
    "florence": ("Florence Cathedral seen from Piazzale Michelangelo night dllu.jpg", 1280),
    "pontevecchio": ("Ponte Vecchio at sunset from Piazzale Michelangelo Florence 2023 dllu.jpg", 1280),
    "siena": ("Piazza del Campo 2014 01.jpg", 1280),
    "sangimignano": ("The Towers of San Gimignano at Sunset from the Rocca of Montestaffoli.jpg", 1280),
    "monteriggioni": ("Foto aerea del castello di Monteriggioni.jpg", 1280),
    # Venice
    "venice": ("Canal Grande Chiesa della Salute e Dogana dal ponte dell Accademia.jpg", 1920),
    "rialto": ("Ponte di Rialto Venice 1.jpg", 1280),
    "sanmarco": ("Piazza San Marco from Giudecca Canal.jpg", 1280),
    "cannaregio": ("Ponte Storto Cannaregio Venezia.jpg", 1280),
    # Dolomites
    "dolomites": ("Grödner Joch in July 02.jpg", 1920),
    "ortisei": ("Urtijëi dal pas de Pinëi.JPG", 1280),
    "siusi": ("Seiser Alm 04.jpg", 1280),
    "seceda": ("Ëur de Bredles Secëda Odles y Sas Rigais da Resciesa.jpg", 1280),
    "trecime": ("Panorama Rifugio Locatelli.jpg", 1280),
    "misurina": ("Lago di Misurina Tre Cime di Lavaredo 1.jpg", 1280),
    "braies": ("Lago di Braies South Tyrol 3.jpg", 1280),
}


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    for _ in range(5):
        out = subprocess.run(["curl", "-s", "-A", UA, url], capture_output=True, text=True).stdout
        try:
            return json.loads(out)
        except ValueError:
            time.sleep(8)
    raise SystemExit(f"Commons API did not answer: {params}")


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


credits_path = IMG / "credits.json"
old = {c["name"]: c for c in json.loads(credits_path.read_text())} if credits_path.exists() else {}
credits = []
for name, (title, width) in PHOTOS.items():
    out = IMG / f"{name}.jpg"
    if out.exists() and old.get(name, {}).get("title") == "File:" + title:
        credits.append(old[name])
        continue
    d = api({"action": "query", "format": "json", "titles": "File:" + title, "prop": "imageinfo",
             "iiprop": "url|extmetadata", "iiurlwidth": width,
             "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl"})
    page = next(iter(d["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    m = ii["extmetadata"]
    subprocess.run(["curl", "-s", "-f", "-A", UA, "-o", str(out), ii["thumburl"]], check=True)
    credits.append({"name": name, "title": page["title"], "artist": plain(m.get("Artist", {}).get("value")),
                    "license": plain(m.get("LicenseShortName", {}).get("value")),
                    "page": ii["descriptionurl"]})
    print(name, "<-", title, credits[-1]["license"])
    time.sleep(2)
credits_path.write_text(json.dumps(credits, indent=1, ensure_ascii=False) + "\n")
print(len(credits), "photos")
