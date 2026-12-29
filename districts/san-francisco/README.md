# San Francisco · earth/us/sf

Start at [city.json](city.json) and [layout.json](layout.json).
Component references start here. Shared drawings use [library/](../../library/painted-row/README.md) from the region root.
[Peninsula](peninsula/) pairs the crossing with the wall and way survey.
[Art](art/) contains the models and drawing profiles. Neither folder
defines a delivery boundary.

[Area 1](city.json): `areas` assigns whole groups to stable
`<city-key>/<lowercase-hyphenated-place>` names. Keep the shared root
and each area within 512 KiB of compact UTF-8 including metadata. Split
by neighborhood, never by array index. Review ownership changes as a new
selection; preserve routes, frame and the single owner of each crossing.
Check exact headroom with
`alaya-world --workspace ../alaya-world-us areas san-francisco`.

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
- `scene: relief`: `peninsula.span.place` selects the deck caption.
  `span.wallRange` covers the 12 surveyed crossing walls with a 480 m
  sector margin. The downtown area no longer owns a district range.
  `span.traffic` selects three scenic lanes per direction and the
  visibility margins. Keep the grade and public walk separate.
- [Coastal survey](elevation.json): `layout.elevation` binds the relief
  grid, beach edges, Pacific swell, northern survey cuts and distant
  parks. The three grade edits are x, z (metres), elevation (decimetres)
  on the selected grid. Keep it in the shared root, not the bridge area.
  The survey supplies no sidewalk or bridge access.
- `elevation.view`: keep the sea square at 9,200 m half-width, 600 m
  beyond the visit range. Use distant mapped and roadside tree forms
  only beyond 125 m. Neither choice depends on park planting, distant
  buildings or the bridge. Keep both when omitting those layers.
- [Road survey](peninsula/survey.json): `roads` holds 172 points from
  the selected SGR1 (ODbL above). Guard five surface motorways. Replace
  only the drawing of the 12 raised ways. Keep each trace in pack order,
  including half-width, grade and flags. No separate highway or deck IDs.
- The [walk survey](peninsula/survey.json) holds 16 whole SGR1 ways in
  sidewalk, south approach and vista order, including the unused end
  of the last way. The [toll plaza](peninsula/plaza.json) owns the
  other 16 ways in eight directed lane pairs and all nine SGC2 replacement
  walls (ODbL above). Keep source heights. The [Vista Point roofs](art/heights.json),
  [café](art/round-house.json), [skyline](art/skyline-walls.json) and
  [Steiner walls](peninsula/steiner.json) belong to their own layers.
- Edit the plaza centre, booth mounts, apron and two ranges (replacement
  margin and canopy visibility, metres) together. Lane order runs from
  negative to positive across the split-to-merge axis. Keep both halves
  joined at the booth. World derives the taper and inventories.
- `apron.guides` keeps three lanes on approach. At 14 m half-width
  divide into eight lanes; beyond 15.8 m use continuous paint.
  The reviewed stripe spacing is 0.242 of each half-width. Omit
  `step` to follow the booth pitch on a new layout.
- `span.finish.walk.sign` sets both signs 5 m beyond the sidewalk
  ends and 3.12 m to the outside. Check them and the returns on both
  approaches. Paving, rail and camera clearance share the deck edge.
- `span.connection`: south and north list whole ways going out from
  each portal. A negative ID reverses the survey. Stop after the first
  segment of the last vista way. Do not supply unsigned approaches,
  duplicate toll IDs or ranges. `extent`: half-width/depth about the
  span centre. `labels`: plaza, vista and trail radii. `clear`: toll,
  approach depth and row setbacks. All in metres.
- `span` follows the Golden Gate east sidewalk. Match each portal node
  and its rail to the approach. No pedestrian access from the road
  drawing. Keep the toll replacements separate from
  nearby roofs. The tower positions also orient the Span 1 assembly.
- `art.suspension` in the city sets the leg offset, clearance, splice
  heights, brackets, cable profile and hangers. Keep the two tower
  bypasses unobstructed. Review clearance with the camera, not as paint.
- [Round House Café](art/round-house.json): `round-house` pairs the
  directed 34-point wall with the `round-house-eaves` Detail. Keep the
  zero source height and 5.1 m local height. Check the sign and entry
  from `/at/37.807824,-122.475862?heading=105`. Neither the door nor
  the roof grants access. Omit the area, `art.rotundas` and the Detail
  together to see the unmodified mapped building.
- [Vista Point](art/vista.json): the `vista` area pairs a 15 m wall and
  two posts with the `vista-glasses` Detail. Check both viewers facing
  the span at `/at/37.832363,-122.480036?heading=194`. Keep the apron
  on grade. Omitting this area, `art.overlooks` and its Detail leaves
  the nearby roofs, approach label and east walk intact.
- [Vista Point roofs](art/heights.json): check both buildings looking
  north from `/at/37.832613,-122.480454?heading=0`. Keep the original
  zero heights on both SGC2 rings. The 3.6 m local estimates set their
  drawings and camera ceilings, not skyline heights or entry rights.
  Omit `roofs` and `art.localHeights` together to use ordinary estimates.
- [Bay Bridge](art/bay-bridge.json) selects the resident `bay-bridge`
  area independently of the east walk. Keep both decks below the cables.
  The 20 m truss pitch divides the length and each half-run. Draw within
  6,900 m of the axis. The three complete SGR1 ways (ODbL above)
  replace only the mapped motorway drawings. Keep their original order,
  directions, grade and half-width. No support, access or traffic added.
- [Parkland](parkland.json) owns the resident 15 m planting grid. Fill
  Golden Gate Park and the northwestern belt first. Thin other mapped
  parks. Keep the lawns and views open at the Conservatory, Alamo
  Square, Civic Center, Twin Peaks and Union Square. Moving trunks
  changes contacts, not just foliage. Keep the five clearings in place.
  Retain both `parkland` and `rows` in SF. Separate selections can omit
  either area with its source field. Without the grid, mapped trees remain;
  recheck sign placement near removed trunks.
- [Marquees](art/marquees.json): Pier 39 then Fisherman’s Wharf.
  Ten strings of 16 pennants run back from the first board in its
  local −Z direction. The second mounts a [16-spoke wheel](art/details.json)
  with a red shell. Keep the shell’s camera box, post contacts and
  visibility fixed when revising lettering, paint or crest parts.
  Both signs share the `signs` area, not a bridge assembly.
- [Dragon Gate](art/gateways.json) and the [Grant lantern](art/details.json)
  share the `chinatown` area. Four solid columns support three tiled
  roofs. Leave the central opening clear on Grant Avenue. Nineteen
  wires carry nine silk lanterns each. Local checks: all four posts
  block walking; three paths through the arch stay open. Change paint
  and lamp parts in place, not the contacts, roofs, stationing or
  480 m visibility range.
- [Union Square and Castro](art/squares.json) share the `squares` area.
  The column’s drum phases cancel the 0.26 rad turn so the [winged
  figure](art/details.json) turns without rotating the plinth. Eight
  of ten palm stations clear the mapped exclusions at the column.
  The six Castro poles share one six-band flag. Preserve the contacts,
  planting order and both 480 m windows. Drawings adapt the MIT Ālaya
  peninsula models; the map notice applies to derived placements.
- [Lombard Street](borders.json) owns the `lombard` area. Match all 157
  points of SGR1 way 402111597, including its one-way and no-foot flags.
  Repeat the two flower rows every 1.24 m from each link start at a
  4.95 m offset. Keep 4.6 m clear of every bend and 0.55 m beyond other
  roads’ half-widths. Tint the whole way; draw flowers within 480 m of
  the focus. Only the five colors can change in a paint edit.
- [Alcatraz masonry](art/masonry.json) owns the resident `alcatraz`
  area. Select the first vertex strictly inside the box. Of 27 outlines,
  the island light keeps its explicit Structure; four ruins draw to 3.5 m.
  Keep the 4 m storey spacing, mapped heights and sloped foundations.
  Only wall, coping and roof colors change in place.
- [Layout](layout.json) keeps whole local walls from 46 m at the window
  edge (`peninsula.wholeHeight`). Keep that cutoff even when testing
  without the distant drawing. The 480 m span wall range is for sectors.
- [Horizon](art/horizon.json) owns the resident `horizon` area. Draw one
  low-rise silhouette per 60 m cell from 550 to 5,300 m. For the separate
  skyline, `mass.sky` adds 47 m per metre of height to 1,300 m, up to
  7,900 m. Retain City Hall’s 95 m height and omit replaced toll walls.
  Repaint only the roof and five stucco slots. No new contacts.
  Way IDs, footprints and derived positions follow the
  ODbL notice above; boat formations and colors are illustrative.
- [Street rows](art/rows.json): for unclaimed low-rise walls, pick a shop
  by retail use, box or corridor. Mission (Z) gets intermittent sunburst
  murals; Haight (X) gets solid awnings. Other homes may have projecting
  bays. Keep these rules together in the resident `rows` area. Change
  paint in place, not the selected uses or widths. Without the pattern,
  ordinary buildings fill those footprints. Steiner’s surveyed houses
  remain independent.
- `city.json → art.lettering.shops`: five illustrative storefront names
  in boutique, salon, cafe, books and gallery order. Edit in place.
- Edit `city.json → art.palettes` for the toll plaza and skyline.
  Use [borders](borders.json) for flowers and [street rows](art/rows.json)
  for shop fronts. Use `#RRGGBB` values.
  Keep flag stripe order and the sizes of the pastel and awning sets.
- Use `art.facades` for the rotated box tiers and stepped oval arena.
  Check full widths, level joins and the mapped building way.
- [Skyline](art/skyline.json) (`art.landmarks`): eight profiles and
  four [mapped buildings](art/landmarks.json) share the Structure
  reader. Keep all 12 in the reviewed SF selection. Check their directed
  SGC2 rings, seven way IDs and original heights.
  The compiled models and both paint tables form one resident `downtown`
  area. A separate selection may omit the group, not part of it. That
  restores mapped heights without changing the crossing or terrain.
  A repaint cannot change the selection.
  The twin spires, island light, ballpark and five-tier pagoda use
  `art.palettes.frontage`; the earlier profiles use `art.palettes.skyline`.
  The drawings adapt the MIT Ālaya peninsula models. Survey coordinates
  and derived positions follow the ODbL notice above.
  - Ballpark: longer edges have a ground arcade. Place one light bank
    every sixth vertex; nine columns by three lamps, always facing 0.7 rad.
  - City Hall: 30 m in SGC2, 95 m locally and on the horizon. Keep
    both the hall and the radio mast whole at the local window edge.
  - Ferry clock: 15 m in SGC2. The older 78 m drawing remains a
    silhouette; [Market Hall 1](#ferry-building-marketplace) owns the local wall.
  - Pagoda: keep source height zero and the 30 m local override separate.
    Never promote the local height into the distant skyline.
  - These are exterior drawings, not entrances or walkable roofs.
- Keep all four independent groups in the reviewed selection: waterfront
  signs, Dragon Gate, Powell car and squares, in that drawing order.
  Removing a group also removes its unused models and area references;
  this requires a new selection.
- World dev.107+ reads [eleven Solo gatherings](gatherings.json) from
  `art.gatherings`. Coordinates use the district metre frame. These
  fictional groups share the existing resident budget.
- [F Market & Wharves](streetcar.md) uses `art.streetcar` (World dev.107+).
  The [track and boarding points](streetcar.json)
  follow both directions from Castro to Fisherman’s Wharf and back.
  Travel is Solo; it does not replace shared street contacts.
- [Powell turnaround](art/turnaround.json) owns the 648 m double track
  and cable slots, 5.5 m turntable radius and 2.43 × 8.24 m contact.
  The [stationary car](art/details.json) is a replaceable Detail 4
  drawing, adapted from the MIT Ālaya street model. Keep both in
  `powell`. Only the model parts and existing paint values are editable
  without a new selection. No boarding or road traffic changes.
- [Places](places.json): city entrance via Ferry Building and 49 stops.
  Put alternate names in `search`, durable old URLs in `aliases`.
  Coordinates follow the street selection below. Preserve its ODbL terms.
  Framing, editorial labels and bridge styling are Ālaya interpretations,
  not survey data or a grant to publish new art.
- `city.json` → `visit`: open panorama, 8,600 m range, ocean and
  trail following. Match the terrain pack to this same selection.
- The east walk binds 53 points in portal order. Keep the open landing,
  approach mouths, rail clearance and carriageway offset together.
- **Local check only:** in a scratch copy, add just `trails` from
  [Bernal Ridge](../bernal-ridge/layout.json) to [layout](layout.json)
  and assign `"path":["layout.trails"]` in `city.json` → `areas`.
  Keep SF’s own grade, places and crossing. At
  `/at/37.74356378,-122.41448627?heading=111`, check Map → City at
  1440 × 940 for both routes, then Back → Wander for the 11 surface
  nodes. No new access. Do not include Bernal Ridge as a second city.
- **Mapped approach study only** (World dev.107 and matching Solo host):
  in a scratch copy, append both ways of each plaza lane to
  `survey.roads`. Set `span.toll:null` and `connection.clear:[24,23]`;
  omit `signs.plaza`. Remove the booth drawing and paint slots per
  [Cities](../../../alaya-world/docs/CITIES.md) and the `toll-canopy`,
  `toll-island` and `lane-signal` Details. Expect all nine original
  walls, no apron contact and no access to the lanes. Check the merge
  with the window centred both 340 and 355 m east of it. At
  `/at/37.813847,-122.477729?heading=355&solo=1`, choose Wander.
  Check both bends around the south tower. Keep the maintained plaza.
- `alaya-world --workspace <us-root> city san-francisco` (World dev.107)
  writes the current draft to stdout. Keep generated snapshots out of Git here.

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
  The compiler marks 17,795 mapped kerbs with node bit 128 alongside
  crossing paint. SGR1 keeps its barrier bit. No second pass or implied
  pedestrian access. All four packs matched the reviewed selection
  byte for byte from the pinned PBF and DEM.
  SGC2: coastline and pier exteriors, 107 water and 4,283 green rings,
  161,253 building exteriors (140,600 positive mapped or level-derived
  heights), 61 upper volumes, 10,927 tree candidates. No interiors.
- SFE1: little-endian west/north int32, pitch/width/height uint32 then
  row-major signed decimetres. 891 × 741, 20 m pitch. Bilinear resampling,
  sea floor clamped at zero. Visual slopes and bridge profiles are estimates.

## Landmark and visit design

[Golden Gate](peninsula/golden-gate.json) owns the survey, road and walk profiles,
approach structures and finishing sections. Edit paint, lane stripes,
lamp stations, truss and arch, walk detail or railing under finish. The declared
walk deck still owns height, width and landings: reducing visible detail
does not change clearance. The suspension design binds to the survey
from city → art. Seasonal haze and the local playlist live under city → visit.

## Ferry Building Marketplace

- San Francisco walk-v3: select [Market Hall 1](art/ferry-building.json)
  with the downtown `clock` survey (50 vertices, way 558731934), matching
  World compiler and client. Keep walk-v2 without it. No change to SGR1
  access, shoreline or the Live room.
- Local metres: southeast along +X, Embarcadero toward +Z. The 201 × 47 m
  main block and projecting portico follow the mapped outline. The
  tower is set back from the portico, not centred on the public aisle.
  Use a 3.5 m floor and graded apron. Both ends and three cross passages
  are public; no upper-floor, clock, pier, kitchen or staff access.
- [Marketplace directory](https://www.ferrybuildingmarketplace.com/map/)
  and [September 2026 plan](https://www.ferrybuildingmarketplace.com/wp-content/uploads/Building-Map-Sept-2026-2-scaled.png):
  bays follow unit order. ±1 = southbound left (−, bay) and right (+,
  street) banks; ±2 = waterfront and street-side signs. Equal divisions
  within a bank approximate tenant widths; kiosks share the frontage.
  No assertion of live tenancy, opening hours or exact displays.
- [Port drawings](https://www.sfport.com/media/9504/download?inline=)
  pp. 46–48, 75–76: use existing conditions, not proposed enclosures.
  [SF Landmark 90](https://sfplanninggis.org/docs/landmarks_and_districts/LM90.pdf)
  pp. 5–6 and [BCV](https://bcvarch.com/projects/commercial-community/case-studies-commercial/case-study-the-ferry-building-marketplace/)
  distinguish the historic upper hall and narrower public market.
  [Street](https://www.ferrybuildingmarketplace.com/wp-content/uploads/Ferry-Building-_-Featured.jpg),
  [inside](https://www.ferrybuildingmarketplace.com/wp-content/uploads/Ferry-Building-_-0211.jpg)
  and [bay](https://www.ferrybuildingmarketplace.com/wp-content/uploads/FerryBuilding6231-Cropped2.jpg)
  photos inform the original geometry and finishes. No photos or plans
  embedded; details are interpretive, not a measured as-built survey.

### Façade flags · local study only

With World dev.162 and a supporting private Solo client, opt in **only in
an isolated working copy**: add `"flags":"study/flags.json"` to
`art/ferry-building.json` (Market Hall 1). Staging and Live stay unchanged.

- [Flag slots](study/flags.json) follow local X in metres:
  `[-17.45,-36,-64,-95,17.45,36,64,95]`. Each side repeats the original
  solids from the centre out: cream, blue, gold, cream. A `null` slot
  removes only the cloth, keeping the pole. The tower flag is separate.
- Keep the two folds and their exact seams at local (ΔX, ΔZ) offsets
  `(0, 0)`, `(1.27, 0.36)`, `(2.52, -0.19)` m from each pole. Use up to
  16 named motifs, each with 1–12 bands and at most 24 expanded patches.
  The last number in each band is the RGB paint as a decimal integer.

## Shore and harbor

- [Elevation 1](elevation.json): the survey finish excludes trees
  from Ocean and Baker beaches, shades the slopes and closes the Marin
  crop. Do not use a finish to change elevation or access.
- [Detail 3](art/details.json): 12 fishing boats, 28 sloops and five
  sea-lion rafts. Each mount owns a fixed height, bearing, paint and
  draw order. Only model parts are independently editable. Keep the
  three whole models in the waterfront area. No new physical contacts.
- The profiles and placements adapt the MIT Ālaya peninsula drawings.
  The bridge, east walk and toll survey do not supply these models.

## Painted houses

The `steiner` area pairs seven directed SGC2 walls (ODbL above) with
[shared drawings](../../library/painted-row/README.md). The corner house
has a taller shell and turret. The six neighbors share a shorter profile.
Adjust individual colors and poses in [the survey](peninsula/steiner.json);
keep footprints, source heights, foundation and camera contact intact.

## Edit a mounted model

[Local details](art/details.json) contains our original highway lantern, toll
canopy, island, signal, Round House eaves and Vista Point binoculars. One
lantern serves both shoulders. For a first edit, change the mast radius
from 0.095 to 0.08 m. Do not move the deck or the post stations.

Pair [drawing profiles](art/drawings.json) with the [area and paint map](city.json).
Keep the bridge deck, relief grid and survey contacts on their layout.

Use World dev.107 and the matching portable Solo host:

    alaya-world --workspace ../alaya-world-us package san-francisco > "$work/sf.bin"
    bun --no-env-file --no-install "$host/serve.js" --city "$work/sf.bin"

Follow the printed loopback link. For model-only edits keep the model key,
place, bounds, slots, budget and placement unchanged. Check the result from
the east walk and both approaches. New placements and physical changes
need a new selection.

## Assemble a local city

Run the trusted World dev.107 CLI from outside the proposed checkout:

    alaya-world --workspace ../alaya-world-us assemble san-francisco "$inputs" "$new"

Use approved local packs named by role and guide captures under
`places/<image-id>.jpg`. [City](city.json) pins the exact bytes. Captures
are Ālaya Solo views using the credited map, not covered by the source
licence. Do not commit the distribution, input binaries or captures here.
