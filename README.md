# Italy 2027

The South family's trip to Italy, south to north: Naples, Rome, Tuscany, Venice, and the Dolomites in sixteen nights.

**Site:** https://andrewsouth.github.io/italy-family-2027/ (once published)

| Page | What |
|---|---|
| `index.html` | The tour: photos, the route map, the 17-day itinerary, and the five regions |
| `naples.html`, `rome.html`, `tuscany.html`, `venice.html`, `dolomites.html` | Each region: its own map, day-by-day plans, numbered stops, where we sleep, and what to book |
| `plan.html` | June or August, calendar checks, the booking calendar, every price, and a budget calculator |
| `links.html` | Each day in Google Maps, booking sites, transport, and paperwork |
| `italy-2027-brochure.pdf` | Three-page printable brochure |
| `route-map.jpg` | The overview map as an image |

## Editing

The trip lives in `data/trip.json`; the page layouts are in `src/`. After any edit, run `python3 build.py` and commit. GitHub Pages publishes from `main` within a minute or two.

- **Change a day, a note, or a booking:** edit `data/trip.json`, then rebuild.
- **Add a link:** copy an `<li>` line in `src/links.html`.
- **Swap a photo:** change its Commons file title in `tools/photos.py`, delete the old JPEG, and run `python3 tools/photos.py`.
- **Change a map:** see `map/` (`maps.py` for extents, `route.py` for roads, `build_map.py` for labels), then rebuild.
- **Refresh the brochure and map image:** `python3 tools/render.py pdf index.html italy-2027-brochure.pdf` and `python3 tools/render.py map overview route-map.jpg`.

Photos are from Wikimedia Commons under CC BY, CC BY-SA, and CC0 (credited on each page). Map relief by Esri and USGS; city streets by Esri, HERE, and Garmin; roads © OpenStreetMap contributors.
