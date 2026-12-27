# New London, Connecticut · local Solo study

- [88 starts](study/places.json), [Riverfront Walk](study/layout.json),
  [resident groups](study/gatherings.json) and [surface choices](study/grounds.json).
  Local metres east/south from 41.35° N, 72.1° W; positions are approximate.
  The walk includes part of Waterford. Not a map of current public access.
- [Geofabrik Connecticut](study/extract.py), 2026-12-25:
  © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  Keep credit and derivative database downloads with the work, including
  [parking, woodland edges and clearings](study/cover.json) in centimetres.
- Smoothed USGS SRTM via [Mapzen Skadi](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N41/N41W073.hgt.gz).
  [Preparation](study/prepare.py) checks the tile and levels the terrain.
  People, heights and finishes are interpretations. The [railway](study/railway.json)
  owns track and bridge surveys, grades, crossings, platforms and fencing.
  Train: [visibility X, Z, nose station, married pairs]; `null` leaves the
  siding empty. [Street life](study/street-life.json) sets vehicle mix,
  ordinary walkers and camera links. The [depot](study/depot.json)
  owns the surveyed station and plaza. Keep the curved platform on
  the railway grade. Other landmarks still need client support.

Run in an isolated, unprivileged environment from this regional root.
Use a read-only copy of [World](https://github.com/abird-ai/alaya-world)
dev.119 (`WORLD`), Python 3.13, pyosmium 4.3.1, Shapely 2.1.2 and Bun
1.4.5. Use verified local inputs and a fresh `work` directory. No
application source or other region required. Also install NumPy in the preparation environment.

```sh
d=districts/new-london/study
export PYTHONPATH="$WORLD/tools"
python3 -B "$d/extract.py" "$pbf" "$work/map.jsonl.gz" --surfaces "$work/cover.json"
cmp "$work/cover.json" "$d/cover.json"
cp "$skadi" "$work/N41W073.hgt.gz"
python3 -B "$d/prepare.py" . "$work" "$work/edition"
mkdir -p "$work/world/assets"
bun --no-env-file --no-install "$WORLD/src/cli.ts" --workspace "$work/edition/source" \
  assemble new-london "$work/edition/inputs" "$work/world/assets/new-london" > "$work/row.json"
jq -s '{schema:1,cities:.}' "$work/row.json" > "$work/world/selection.json"
```

For guide or group edits use `prepare.py --reuse . PREVIOUS_EDITION NEW_EDITION`.
An empty `groups` array removes these gatherings, not ordinary walkers.
