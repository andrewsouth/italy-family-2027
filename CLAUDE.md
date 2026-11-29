# italy-family-2027

Public GitHub Pages site for the South family's Italy trip in 2027 (Naples, Rome, Tuscany, Venice, Dolomites; 16 nights). Live at https://andrewsouth.github.io/italy-family-2027/ (repo `andrewsouth/italy-family-2027`, public; Pages serves `main`, repo root; published Nov 28, 2026).

- Same format as `thailand-moto-loop` (Ride Northern Thailand), but bigger: a tour page, five region pages, a plan page, and a links page.
- **The trip data is `data/trip.json`** (places with lat/lon, days, routes, bookings, layer colors). It came from the paused travel-atlas project (`~/Downloads/travel-atlas.zip`, `src/data/trips/italy-2027.json`), with the flight number removed. Edit days, notes, and bookings there, not in the built pages.
- Sources are `src/*.html` plus `region.css` (shared by the five region pages). `python3 build.py` writes the eight pages to the root. Always rebuild and commit the built pages with the sources.
- Placeholders (full list at the top of `build.py`): `{{nav}}`, `{{photo:name}}`, `{{map:name}}`, `{{itinerary}}`, `{{days:region}}`, `{{stops:region}}`, `{{bookings:region}}`, `{{costs}}`, `{{daylinks}}`, `{{bookinglinks}}`, `{{sources}}`, `{{credits}}`. The build fails if one is left unfilled.
- **Costs only on the plan page** (Andrew's rule). `build.py` fails if `€` or `$` followed by a number appears on any other page. Place notes that carry a price get public wording in `PUBLIC_NOTE` in `build.py`.
- Maps: run the scripts in `map/` from inside that folder: `tiles.py` (Esri tiles into the git-ignored `map/tiles/`), `route.py` (van routes from OSRM into `route.json`), `build_map.py` (one SVG and basemap per map, plus `numbers.json`, the stop numbers the region pages share). Map extents and zooms are in `map/maps.py`; label positions are `LABEL` in `build_map.py`. Trains are drawn as dotted straight lines, not routed.
- Photos: `python3 tools/photos.py` downloads them from Wikimedia Commons and writes `images/credits.json`. To swap one, change its file title, move the old JPEG to the Trash, and rerun.
- Brochure and map image: after `build.py`, run `python3 tools/render.py pdf index.html italy-2027-brochure.pdf` (3 letter pages, from the tour page's print CSS) and `python3 tools/render.py map overview route-map.jpg`. Both use headless Chrome.
- python3 on Andrew's Macs has no HTTPS certificates set up; the scripts fetch through curl.
- **This repo is public.** Exception to Andrew's usual rule: he decided (Nov 2026) that the family's first names (Andrew, Courtenay, Claire, Kate, Rachel, Lily) are fine on this site. Still keep out: passports, flight numbers, booking confirmations, phone numbers, and exact lodging addresses (apartments are shown by neighborhood only; the farm's map position is a placeholder).
- Style: AJS (Georgia headings, Arial body, navy #002E5D). Region colors come from the trip data: Naples #c8102e, Rome #d98c00, Tuscany #2e7d4f, Venice #0f7c8a, Dolomites #5b3fa8.
- Trip decisions and open questions: `docs/claude-notes/trip-notes.md`.
- `trip.json` is this trip's card for the `travel` directory (andrewsouth.github.io/travel). After changing it, run `./travel add ../italy-family-2027` from the `travel` repo (that also publishes the directory).
