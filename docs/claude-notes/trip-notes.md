# Italy 2027 trip notes

The site was built on Nov 28, 2026 from the travel-atlas trip file (`italy-2027.json`), now `data/trip.json` here. The travel-atlas project (a private Astro site) is on hold; this repo replaces it for this trip.

## Decided
- Public site on GitHub Pages, in the Ride Northern Thailand format, bigger: tour, five region pages, plan, links.
- Travelers: Andrew, Courtenay, Claire, Kate, Rachel, and Lily. First names are OK on this public site (Andrew's decision, Nov 2026).
- Route south to north: fly into Naples, trains to Rome and Florence, a farm in Tuscany with a 9-seat van, train to Venice for one night, van to Ortisei for five nights, last night near Venice airport, fly home from Venice.
- Costs appear only on the plan page.

## Open questions
1. **June 12 to 26 or August 4 to 20?** June is better for the Dolomites (huts open, wildflowers, no Braies restriction, fewer people, lower prices, longer days) but is 14 nights, not 16. If June wins: which two nights come out, the girls' school calendar, and whether the Vatican Friday nights, the Seceda lift, and the Tre Cime toll road are running by mid-June. Then shift `start`, `end`, and every day's `date` in `data/trip.json`, update the layer labels, and fix the date text in `src/` (search for "Aug").
2. **Agriturismo Saturday-to-Saturday rule.** The Tuscany stay is Mon Aug 9 to Fri Aug 13. Ask farms if they take a 4-night midweek stay, or reorder Rome and Tuscany.
3. **Which farm?** Its map position is a placeholder (south of Siena). Once chosen: update its lat/lon in `data/trip.json` and `map/route.py`, rerun `route.py` and `build_map.py`, and pick the Day 8 hill town (San Gimignano to the west, or Pienza and Montepulciano to the southeast).
4. **Venice to Val Gardena drive time.** The data says 2.5 to 3 hours; OSRM routing via Verona and Bolzano says about 4.3 hours without traffic (338 km), and Aug 14 is the Saturday before Ferragosto. Check a real route, and consider an earlier van pickup.
5. **Sunday Aug 8 in Rome.** The Vatican Museums are closed on Sundays; Day 5 only needs St Peter's, but check Sunday Mass hours for the dome climb.
6. **Girls' ages at the trip.** They set the Vatican (ages 6 to 18) and Duomo (ages 7 to 14) kid prices, the Seceda kid fare (unknown), and whether everyone does the via ferrata (guides have minimum ages).
7. **Budget calculator defaults are guesses:** lodging per night, van rental (two rentals, about 10 days), fuel and tolls, food, transfers, the Alpe di Siusi gondola, the pasta class, and the Rome to Florence fare. Replace with real quotes in `src/plan.html`.
8. **Lodging not booked:** Naples (Chiaia or Centro Storico), Rome (Monti, Campo de' Fiori, or Navona; confirm air conditioning), the farm, Cannaregio, Ortisei, and the airport hotel (two family rooms). Keep addresses off the site.
9. **Flights:** not booked. Fare estimates from the Nov 28, 2026 Kayak and Delta searches are on the plan page (#flights) and in the budget calculator (default: August, Delta via Paris, about $816 a seat; bags $500 rough guess). Rerun the search once the dates and the girls' ages are set. Keep flight numbers off the site.
10. **ETIAS:** check whether the EU's travel authorization is required for US visitors by summer 2027; check every passport's expiry.
11. ~~Publishing~~ Done Nov 28, 2026: public repo `andrewsouth/italy-family-2027`, Pages from `main` (root).
12. ~~Travel directory card~~ Done Nov 28, 2026 (`trip.json`, published to andrewsouth.github.io/travel). If the dates change, update it and rerun `./travel add ../italy-family-2027`.

## Files
See `README.md` and `CLAUDE.md`. Photo sources and licenses are in `images/credits.json`. Map routes (OSRM): Florence airport to the farm about 95 km; Venice airport to Ortisei about 338 km; the way out by Braies, Cortina, and Belluno about 320 km; the Tre Cime day about 175 km round trip. All depend on the placeholder farm position for Tuscany.
