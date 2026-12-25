# Chicago · sources and rights

## Map and derivative databases

**© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)**,
[Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Applies to [the clipped input](streets/map.jsonl.gz), the four geography
packs and map-derived coordinates, traces, alignments, grade mask and guide.
These are **not MIT**. Retain visible attribution, link the licence and
provide the derivative databases in machine-readable form under the same
terms when distributing. Keep map credit and downloads with the selection;
pack headers alone are not public notices.

- [Geofabrik Illinois](https://download.geofabrik.de/north-america/us/illinois.html),
  [illinois-261224.osm.pbf](https://download.geofabrik.de/north-america/us/illinois/illinois-261224.osm.pbf),
  retrieved 2026-12-25. Replication timestamp `2026-12-24T21:21:14Z`.
  Matched published MD5 `c8db5eb056043c2f43ef1c5996f0f51b`; SHA-256
  `237f11a3d8c26e4cfffaf3cff3ce11465e0c2f8f8c5f0f6065a1c3ca8c5b4d51`.
  No network or external geography dependencies for normal builds.
- Optional refresh from that exact local PBF, from the US root with Python
  3.13, osmium 4.3.1, Shapely 2.1.2 and NumPy 2.3.5. Set `pbf` to the
  local source path, `work` to an empty ignored directory:

  ```sh
  python3 -I districts/chicago/streets/extract.py "$pbf" "$work/illinois.jsonl"
  python3 -I districts/chicago/streets/clip.py "$work/illinois.jsonl" "$work/map.jsonl.gz"
  ```

  The first pass also keeps railways, names and points of interest for
  inspection. Do not publish its scratch output. Compare decompressed rows
  before replacing the maintained clip. Re-clipping locally reproduced the
  gzip bytes; two offline compiles produced identical packs. Changed input
  requires fresh review of attribution, placement, contact and entry views.
- [Extract](streets/extract.py): WGS84 local tangent `chicago-streets-v1`;
  x = (lon + 87.63) × 83,000 and z = (41.88 − lat) × 111,080 metres.
  JSON Lines, gzip, integer east/south centimetres (not survey accuracy).
  Area IDs use positive ways and negative relations. [Clip](streets/clip.py)
  keeps street runs between in-bounds nodes and building/park exteriors
  by first point, with a wider margin for water. No address, tenant or
  contributor inventory. Tree selection prioritizes the center then samples
  by stable node ID. OSM gaps, cut routes and overlapping rings remain.
- [SGR1 and SGD1](streets/compile.py): 101,364 street/path sections,
  270,045 distinct nodes and 1,251 nonempty labels. 7,570.6 km including
  sidewalks, parallel lanes and service paths. Keeps direction, grade,
  access, lane and surface hints, crossing and turning marks. Numeric mph
  converted to km/h for storage. No buses, routable transit, conditional
  access evaluation, turn restrictions or current closures asserted.
- SGC2: 157,943 building exteriors (78,959 with positive parsed height
  or level-derived estimate at 3.2 m per level), 105 additional tower
  parts, 9,026 green and 440 inland water rings, 14 land rings and 11,900
  mapped tree candidates. Zero height means unknown. Closed building
  footprints, not interiors. Most building parts, holes and roof detail
  are omitted. Large parts over 45 m in the center can join a containing
  building unless superseded by a landmark. Selected facades, roof lines
  and camera envelopes are approximate, not measurements.
- Lake Michigan relation 1205149 defines the eastern edge of the mainland,
  Navy Pier and offshore structures. Chicago River polygons include
  relations 13730103, 13462125, 3485552 and 17398850. Split water rings
  around islands. Shore paint approximates mapped beaches including
  23803745 (Oak), 211039469 (Ohio) and relation 12788474 (North Avenue).
  SFE1 is an authored 20 m grid rising slightly inland from the lake, not
  a DEM, bathymetric model or flood simulation. River water follows local
  grade. Coarse distant tiles can miss narrow channels and harbor fingers.
- For the street scene, flatten selected movable crossings to the street
  plane and cut 15 dry deck corridors into the inland water. The four
  Michigan Avenue carriageway traces become the upper pair (748858713/4),
  not separately usable lower and upper decks. Preserve an approximately
  3.9 m strip along mapped surface Chicago Riverwalk footways. This is a
  play-space approximation, not an assertion of navigability. Other raised
  ways, the L and Lower Wacker are not a connected multi-level simulation.

## Original drawing and visual references

Original code, authored designs and writing by Ālaya contributors, 2026,
[MIT](../../LICENSE), including the encoder and extractor adapted from the
[Chennai street writer](https://github.com/abird-ai/alaya-world-in/tree/main/districts/chennai/streets).
No third-party photographs, textures, logos, models, recordings, map tiles
or article text included. The links below identify public photographs
**viewed as references** on 2026-12-25, not assets or redistribution grants.
Dates in links are file or publication dates unless specifically identified.

- [Chicago skyline, April 2024](https://commons.wikimedia.org/wiki/File:Chicago_Skyline_in_April_2024_b.jpg)
  and [Chicago River ferry](https://commons.wikimedia.org/wiki/File:Chicago_River_ferry_b.jpg):
  skyline spacing at the lake, relative tones of limestone and curtain walls,
  low white passenger boats. [Choose Chicago Riverwalk](https://www.choosechicago.com/articles/parks-outdoors/chicago-riverwalk/)
  ([upriver photo](https://cdn.choosechicago.com/uploads/2020/06/RP_RIVERWALK184-5-600x400.jpg))
  and [river steps](https://commons.wikimedia.org/wiki/File:The_Chicago_Riverwalk.jpg):
  timber tiers, trees, waterside tables and red bridge steel. The boats,
  seats, globe lights, umbrellas and specific arrangements are invented.
- [Chicago YIMBY · 310 West Huron](https://chicagoyimby.com/2026/10/310-west-reaches-its-ultimate-height-in-river-north.html)
  and [227 West Chicago](https://chicagoyimby.com/2026/10/construction-update-227-west-chicago-avenue-in-river-north.html):
  [October 2026 street view](https://chicagoyimby.com/wp-content/uploads/2026/10/310-West-Huron-October-2026-10.jpg)
  and [rail view](https://chicagoyimby.com/wp-content/uploads/2026/10/227-West-Chicago-October-2026-03.jpg),
  for brick and metal contrast, street widths and elevated steel. Not a
  reconstruction of those construction projects. [State & Lake train](https://commons.wikimedia.org/wiki/File:Pink_Line_at_State_%26_Lake.jpg)
  informed silver car shells. Static spans approximate the OSM Loop tracks
  including ways 860243565, 860243569, 860243583 and 59399745. No service,
  boarding or overhead collision. [DuSable](https://en.wikipedia.org/w/index.php?oldid=1385858450)
  for the bridgehouse caps on 751165455–457 and 509026425.
- [Willis](https://en.wikipedia.org/w/index.php?oldid=1389406686) (380868216;
  tubes from parts 137162289/290/293/295–299) and [Hancock](https://en.wikipedia.org/w/index.php?oldid=1393101172)
  (31064573): setbacks, taper, broad X bays and twin aerials. Willis whips
  stop at the 500 m Structure limit. [St. Regis](https://en.wikipedia.org/w/index.php?oldid=1377380638)
  (464802811/465242989–992), [river hotel](https://en.wikipedia.org/w/index.php?oldid=1392058179)
  (64594680) and [Marina City](https://en.wikipedia.org/w/index.php?oldid=1385104386)
  (1177923716/284822929): opposing frustums, swept setbacks, parking drums
  and lobed balconies. Aqua's slab edges vary artistically over relation
  15937049. Not a floor-by-floor reconstruction.
- [Wrigley](https://en.wikipedia.org/w/index.php?oldid=1361118736) (relation
  17460539), [Tribune](https://en.wikipedia.org/w/index.php?oldid=1391684856)
  (150407241), [Water Tower](https://en.wikipedia.org/w/index.php?oldid=1391589759)
  (130147025), [Board of Trade](https://en.wikipedia.org/w/index.php?oldid=1391629264)
  (28951633) and [Chicago Theatre](https://en.wikipedia.org/w/index.php?oldid=1391599606)
  (124873919): clock tower, buttresses, limestone shaft, stepped crown and
  hand-drawn red light blade. Wrigley Field's bowl and diamond are inferred
  within unnamed historic relation 17238872 by the mapped marquee and
  scoreboard, not a walkthrough of the park.
- [Millennium Park aerial](https://commons.wikimedia.org/wiki/File:Millennium_Park_Oct_2022.jpg)
  and Choose Chicago [day](https://www.choosechicago.com/articles/parks-outdoors/millennium-park/)
  and [night](https://cdn.choosechicago.com/uploads/2026/10/bean-night-900x455.webp)
  views: pavilion roof folds (126978545), crossed trellis, pale plaza and
  steel arch on 137060274. Paired curved shoulders support a freestanding
  vault. Facets suggest sky, masonry, trees and pavement; no mirror shader.
  Crown Fountain has no portrait media. [Buckingham](https://en.wikipedia.org/w/index.php?oldid=1391585781)
  (561821879): pink tiers and static jets. [Navy Pier](https://en.wikipedia.org/w/index.php?oldid=1391483275)
  and [pier from the water](https://commons.wikimedia.org/wiki/File:Navy_Pier_NW.jpg):
  686996484 wheel and 151989533 ballroom dome. [Chinatown gate](https://en.wikipedia.org/w/index.php?oldid=1392426929)
  (867019724), [May 2025 galleries](https://commons.wikimedia.org/wiki/File:Shops_at_Chinatown_Square_on_May_24,_2025_1.jpg)
  and [square](https://commons.wikimedia.org/wiki/File:Chinatown_Square_on_May_24,_2025_2.jpg):
  vermilion columns and dark eaves; no reproduction of lettering or tenants.

Other heights, stepped masses, facade finishes, exterior details, signs and
planting are artistic choices over the geographic input. Before publication
review local fit, artwork and name rights, attribution and database offers
separately. A passing assembly grants no publication or real-world access.
