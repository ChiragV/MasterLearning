# GPS_and_Maps — light by design

**Plain words:** a GPS track is a timed list of (latitude, longitude) points.
Distance between points is a formula, maps are pictures of tiles under those points.

**Behind the scenes:** a fix also carries time and accuracy; points jump because of
noise. Web maps fetch image tiles by zoom/z-x-y and draw your polyline over them.
`gps_tracks.py` prints distances before/after one glitch point — the whole lesson in one number.

**Explicit non-goals:** projections, routing engines, GIS layers, spatial databases.

## Files

| File | What |
|---|---|
| `gps_tracks.py` | Haversine by hand, synthetic seeded track (labelled), speed, outlier filter, GPX write/read round-trip |
| `01_gps.ipynb` | Notebook: plot the track (matplotlib scatter), distances, glitch before/after |

Run: `.venv/bin/python GPS_and_Maps/gps_tracks.py`
