"""Shared settings for the maps: one entry per map (the overview plus one per region).

bbox is (west, east, south, north) in degrees. zoom is the tile zoom level. base is the Esri tile service:
  relief  = World_Shaded_Relief (mountains, coast, blue sea; no streets)
  gray    = Canvas/World_Light_Gray_Base (streets, for the two city maps)
"""
BASES = {
    "relief": "World_Shaded_Relief",
    "gray": "Canvas/World_Light_Gray_Base",
}

MAPS = {
    "overview": {"bbox": (10.4, 14.95, 40.4, 46.95), "zoom": 8, "base": "relief", "width": 1100},
    "naples": {"bbox": (14.17, 14.56, 40.70, 40.92), "zoom": 12, "base": "relief", "width": 1400},
    "rome": {"bbox": (12.443, 12.515, 41.880, 41.921), "zoom": 15, "base": "gray", "width": 1400},
    "tuscany": {"bbox": (10.88, 11.92, 43.0, 43.86), "zoom": 11, "base": "relief", "width": 1200},
    "venice": {"bbox": (12.306, 12.354, 45.424, 45.450), "zoom": 15, "base": "gray", "width": 1400},
    "dolomites": {"bbox": (11.30, 12.36, 46.46, 46.75), "zoom": 11, "base": "relief", "width": 1400},
}
