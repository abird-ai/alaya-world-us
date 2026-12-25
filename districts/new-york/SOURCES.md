# Manhattan · inputs and rights

## OpenStreetMap

**© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)**,
[Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [clipped database](streets/map.jsonl.gz), roads, context, detail,
map-derived positions, surveys and shoreline mask are **not MIT**. Keep visible
attribution and the licence link. Offer the derivative databases, including
modifications, in machine-readable form under the same terms. Retain the
separate USGS acknowledgement below. Check distribution notices and download
access before publishing; embedded headers alone are not sufficient.

- Downloaded 2026-12-25 from [BBBike NewYork](https://download.bbbike.org/osm/bbbike/NewYork/):
  [NewYork.osm.pbf](https://download.bbbike.org/osm/bbbike/NewYork/NewYork.osm.pbf),
  replication `2026-12-19T00:00:00Z`. Matched the published MD5. SHA-256
  `2d8dc18478c318922a77ad9185508117b2759dfb4a6989a406bfb7fd80adf16c`.
  Moving acquisition URL; no network at compile or assembly time.
- WGS84 `nyc-streets-v1`: east `x = (lon + 73.97) × 84400`, south
  `z = (40.79 − lat) × 111050` metres. Local approximation, stored as
  rounded centimetres, not survey precision. Gzipped JSON Lines: kind, source
  ID and kind-specific coordinates/tags. Negative area IDs are relations.
  No contributor, occupant, contact or address fields. See [extract.py](streets/extract.py).
- Select the main exterior of Manhattan Island relation **3954665** plus
  nearby mapped piers excluding explicit access restrictions. Select street
  runs and feature starts in a 35 m margin. End runs at the last included
  node. No road chords across omissions. Water exteriors clipped to land.
  The island perimeter defines the rivers; no neighbouring shoreline added.
- SGR1: **53,102** sections, **140,961** shared nodes, **1,010** distinct
  names/refs, **3,173.5 km** including paths and parallel carriageways. SGD1
  holds access exceptions, markings and lane hints, not a turn-restriction
  graph, conditional-access model or stop inventory. Speeds stored in km/h,
  displayed in mph. Excludes proposed/construction ways, indoor ways and
  highway areas. Some ways may not be open or connected in practice.
- SGC2: **45,198** exterior walls, 27 land, 142 water and 6,774 green rings.
  Deduplicate identical wall point sets. 43,512 numeric building heights,
  853 part-derived, 195 estimated at 3.1 m/level. Zero on 638 unmeasured
  walls leaves the shared display estimate. 101 upper volumes over broad
  mapped podiums. Associate contained parts with the smallest covering wall
  (15 cm tolerance). Not a full parts reconstruction; smaller roof details,
  holes, courtyards, private interiors and overhangs can be absent or closed.
- Within park way **427818536**, clipped line lengths total approximately
  **104.2 km** of footways, pedestrian streets, steps, paths, bridleways and
  cycleways including overlaps and restricted ways. 1,573 mapped tree nodes
  here get first priority. Deterministically subsample the remaining island:
  **11,904** mapped stems plus **96** designed elms (ID zero) along the Mall.
  Genus hints where present; seeded variety for unknown crowns and heights.
  Procedural park planting, clearings and street exclusion rules change the
  visible count. Not an inventory of actual planted species or sizes.
- The Lake (relation 7895705) and Pond (way 22726524) are split for Bow
  (306771373, bridge outline 580516390) and Gapstow (113049812, 546663191).
  Interpret those two as grade-zero pedestrian links, retaining access hints.
  Widths of these walks, Mall promenade, Bethesda approaches, Broadway plazas
  and reservoir track are local design choices. The basin obstacle follows water way 958635828. Other
  artwork anchors include Bethesda Terrace relation 3170084, Strawberry
  Fields roundel 958999496 and bandshell 265347581.

## Elevation

[US Geological Survey, 3D Elevation Program](https://www.usgs.gov/3d-elevation-program),
1/3 arc-second elevation, US public domain. Retrieved 2026-12-25:

- [N41W075](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n41w075/USGS_13_n41w075.tif),
  object date 2026-10-30, SHA-256 `063663abd5757830910483f23f7f88fa4dc36dc33f9f07dd43180c7c2952eeb6`.
- [N41W074](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n41w074/USGS_13_n41w074.tif),
  object date 2026-09-17, SHA-256 `76c761bf69ddea7e48805139cc6bc139df1e65e41aa66f4de19c7bb124fa2050`.

[Elevation input](streets/elevation.dm.gz): 531 × 1,056 little-endian signed
16-bit decimetres, west to east, north to south, starting at (−4900, −10400),
20 m pitch. Bilinear samples at pixel centres, seam at 74° W; negative samples
and ground outside the buffered OSM shore zeroed. Offer this masked grid as
part of the derivative database under ODbL; the original USGS tiles remain
public domain. SFE1 adds the grid header. The street layer grades the terrace
and two crossings separately. No bathymetry, flood or road elevation guarantee.

Optional re-extraction from those exact files with Python 3.13, pyosmium
4.3.1, Shapely 2.1.2, NumPy 2.4.4 and Pillow 12.1.0 with libtiff. From the US
source root, supply an unused output under ignored scratch:

```sh
python3 -I districts/new-york/streets/extract.py "$pbf" "$n41w075" "$n41w074" "$out"
```

Compare decompressed records. New inputs require review of tags, shore,
rights, contacts, trail node indices, art ties and pack identities. The
maintained clipped sources are sufficient for the [offline build](README.md).

## Visual study and interpretation

Original models, arrangements, prose and code © 2026 Ālaya contributors,
[MIT](../../LICENSE), excluding the geographic data above. The encoder adapts
Ālaya's MIT Chennai writer and San Francisco elevation approach. The following
public photographs were viewed on 2026-12-25 **for reference only**. No photos,
tiles, texture samples, third-party models, ads or article text included.
Rights to reference pages and photos remain with their respective owners.

- [Bethesda Terrace, fountain and Angel, 2025 photographs](https://en.wikipedia.org/w/index.php?oldid=1368538715):
  radial brick and light bands, stone coping, bronze bowls, raised wings.
  [Central Park Conservancy](https://www.centralparknyc.org/locations/bethesda-terrace):
  triple arcade, Bow Bridge summer view, Belvedere from Turtle Pond and
  field / skyline photographs. The rail pattern and sculpture are stylized;
  no reconstruction of the arcade interior or carved reliefs.
- [Central Park](https://en.wikipedia.org/w/index.php?oldid=1390786922):
  February 2026 Lake and Strawberry Fields photos, aerial overview, Gapstow,
  Belvedere and Sheep Meadow. Original petal compass at the roundel, not
  a reproduction of the mosaic. [The Mall](https://en.wikipedia.org/w/index.php?oldid=1345319832):
  flanking elm canopy, dark benches and the arched bandshell.
- [San Remo](https://en.wikipedia.org/w/index.php?oldid=1390327462): paired
  shafts and lanterns. [Plaza](https://en.wikipedia.org/w/index.php?oldid=1392918721),
  including the April 2024 Fifth Avenue view: corner turrets, triangular
  gables and mansard. [Billionaires’ Row](https://en.wikipedia.org/w/index.php?oldid=1386893324):
  contrasting crowns, setbacks and facade bands of 220 Central Park South,
  Central Park Tower, 111 West 57th Street and 432 Park Avenue.
- [Empire State aerial](https://en.wikipedia.org/w/index.php?oldid=1391548040),
  [Chrysler spire](https://en.wikipedia.org/w/index.php?oldid=1391548024),
  [One WTC](https://en.wikipedia.org/w/index.php?oldid=1391126823): setbacks,
  stepped steel crown and square-to-diamond glazing. [Times Square](https://en.wikipedia.org/w/index.php?oldid=1391860009),
  including December 2026, and [New York](https://en.wikipedia.org/w/index.php?oldid=1393192686),
  including September 2025 signs and October 2023 Lower Manhattan skyline:
  proportions and colour contrasts only. Original luminous vector panels,
  abstract stars, lettering and colour fields, not actual advertisements.
  One Times Square (266170825), east Broadway (163629929) and the Paramount
  Building (266149373) use interpreted podiums, setbacks, clocks and rooflines.
  Reference parts include 109285744, 109285746, 266774911, 260183841,
  288298857 and 288298861. The east site includes a 125.6 m visual upper
  section above the 25 m mapped exterior; sign dimensions are illustrative.

Other building forms use the OSM footprints, heights and selected part extents
with interpreted architectural features. Identities such as Chrysler (42500770),
Woolworth (75363809) and 111 West 57th (261504064) inferred from location and
massing. Treat all authored tiers, spires, colours, window counts, vegetation,
paving and furnishings as approximations, not independent measurements or a
claim that every building reflects its current state. The 500 m Structure limit
splits One WTC's mast: a separate display adds the tip within 2.5 km only.
