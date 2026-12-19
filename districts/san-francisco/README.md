# San Francisco · earth/us/sf

Outdoor streets, not a legal access or routing service. Compiler adapted
from the MIT Ālaya street writer. Use explicit local inputs, Python 3.13,
pyosmium 4.3.1, Shapely 2.1.2, NumPy and Pillow with libtiff. Input checks
in [compile.py](compile.py) bind the moving URLs to the reviewed bytes.

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [BBBike San Francisco](https://download.bbbike.org/osm/bbbike/SanFrancisco/SanFrancisco.osm.pbf),
  2026-12-12T00:00:00Z. Roads, detail and context are derivative databases
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), not MIT.
  Offer all three with attribution. No tiles, imagery, personal or address tags.
- [USGS 3DEP](https://www.usgs.gov/3d-elevation-program),
  [1/3 arc-second N38W123](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n38w123/USGS_13_n38w123.tif),
  object dated 2025-08-27, US public domain. Separate relief grid;
  approximate ground metres (NAVD88), not bathymetry or surveyed road grades.

```sh
python districts/san-francisco/compile.py "$pbf" "$dem" exports/sf
```

## City selection

- [City](city.json): local grid, road and relief identities, map display
  order and original suspension tower and cable design parameters.
- [Layout](layout.json): the bridge deck, east walk and approaches,
  toll apron, terrain samples, skyline and frontage placements. Districts
  locate the pier and wharf signs, Dragon Gate, cable car and track,
  column, flags, planting clearings, café and overlook. Match approach
  rails to the selected sidewalk before changing either end. Grade rows
  are x, z (metres), elevation (decimetres) on the selected relief grid.
  `portalKerbs` are local node indices where the approach geometry already
  supplies the kerb. Way IDs and derived positions follow the ODbL notice above.
- [Places](places.json): city entrance via Ferry Building and 49 stops.
  Coordinates follow the street selection below. Preserve its ODbL terms.
  Framing, editorial labels and bridge styling are Ālaya interpretations,
  not survey data or a grant to publish new art.
- `alaya-world --workspace <us-root> city san-francisco` (local SDK dev.9)
  writes the reviewed shape to stdout. Keep generated snapshots out of Git here.

## Selection

- `sf-streets-v1`: WGS84 local east/south centimetres.
  x = (longitude + 122.44) × 88,100 m; z = (37.77 − latitude) × 111,000 m.
  Local approximation; never SVY21. The city's mainland and bay islands
  bounded by the local edges of relation 111968, an offshore crop and the
  north bridge landing. Excludes the Farallones and the wider Bay Area.
- SGR1: 79,808 linear sections, 260,902 shared nodes, 309,700 segments,
  2,639 nonempty names/refs. 5,086.69 km includes service, parallel roads,
  sidewalks, paths and steps; not driving mileage. Cut at missing or outside
  nodes. Exclude proposed, construction, area, indoor and platform features.
  Keep access/grade flags; no time-dependent or turn-restriction model.
- SGD1: lane markings, crossing tags and 1,141 numbered bus stops.
  SGC2: coastline and pier exteriors, 107 water and 4,283 green rings,
  161,253 building exteriors (140,600 positive mapped or level-derived
  heights), 61 upper volumes, 10,927 tree candidates. No interiors.
- SFE1: little-endian west/north int32, pitch/width/height uint32 then
  row-major signed decimetres. 891 × 741, 20 m pitch. Bilinear resampling,
  sea floor clamped at zero. Visual slopes and bridge profiles are estimates.
