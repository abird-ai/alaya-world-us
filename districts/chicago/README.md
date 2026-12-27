# Chicago · lakefront and central neighborhoods

City 1 · `earth/us` · `chicago` · `streets` · right traffic · mph · America/Chicago.
[Geography, visual references and rights](SOURCES.md) · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The address window is about **10 × 21 km including Lake Michigan**, from
Montrose to Jackson Park. It covers the Loop, Near North, West Loop, Pilsen,
Chinatown, parts of the North and South Sides and the lakefront parks. Not
the full municipal boundary, O’Hare or the metropolitan area. Local Solo
candidate, not selected or published by this repository.

## Build offline

From the US workspace with Python 3.13 (standard library) and Bun 1.4.5
with the adjacent World dev.105 CLI. Use fresh output directories:

```sh
python3 -I districts/chicago/streets/compile.py exports/chicago-inputs
world=../alaya-world/src/cli.ts
bun --no-env-file --no-install "$world" --workspace . areas chicago
bun --no-env-file --no-install "$world" --workspace . assemble chicago \
  exports/chicago-inputs exports/chicago > exports/chicago.json
```

The encoder checks the four [pack identities](city.json) before writing.
`assemble` writes the city and packs; stdout is **one selection row**.
No regional app code, picture downloads, bus pack, court walks or live
connections. Review and select the row, files, map credit and database
downloads together in the consumer. No registration or arrival grant implied.

## Explore

[31 starting views](places.json). Append the suffixes below to either
`/us/chicago` or `/chicago`.

- City arrival or `/riverwalk`: look upriver from the promenade railings
  towards Michigan Avenue. `/river-trail`: choose **Wander** to follow
  1.36 km west from near Lake Shore Drive towards Marina City. The
  [guide](layout.json) uses 16 joined footways, 113 nodes, SGR1 indices
  79801 → 107775. `/dusable`, `/marina-city`, `/state-street` and
  `/merchandise-mart` give separate views of the bend and main stem.
- `/millennium`, `/pavilion`, `/crown`, `/art-institute`, `/buckingham`:
  the stone plaza, steel arch, park, museum frontage and Grant Park basin.
  `/lakefront` looks
  towards the skyline from the Adler shore. `/museum-campus` faces the
  Field Museum. `/navy-pier` and `/ballroom` are on the pier itself.
- `/willis`, `/trade`, `/loop`, `/theatre`, `/michigan-avenue` and
  `/oak-street`: bundled tubes, the LaSalle canyon, steel elevated railway,
  theater district, Water Tower, Hancock and the lakeside sand.
- Explore separately at `/wrigleyville`, `/montrose`, `/lincoln-park`,
  `/wicker-park`, `/west-loop`, `/united-center`, `/pilsen`, `/chinatown`,
  `/hyde-park` and `/jackson-park`. These are not extra follow routes.

## Riverwalk furniture · walking edition

The [v2 study](study/prepare.py) adds close details to the existing
[stands](stands.json) in `river-and-parks`. The v1 build above is unchanged.

- Edit the [five slats and armrests](../../library/riverwalk/quay-slats.json)
  on 12 benches, [twin lanterns](../../library/riverwalk/wacker-finial.json)
  on 10 posts, or [parasol ribs and chairs](../../library/riverwalk/cafe_ribs.py)
  at five tables. Original Ālaya artwork, [MIT](../../LICENSE).
- Keep these drawings paired with the stand centers, angles, 2.2 m grade
  and inclusive 104 m range. The base stands own all contact. The details
  use 1,656 units; 2,803 of 4,096 display units total.
- Follow [walking edition preparation](../README.md#local-walking-editions)
  with World dev.120. Preparation writes three Detail 4 drawings and 27
  mounts. Only the JSON goes to the compiler. From `/chicago/wacker-quay`,
  look west along the lamps. Removing both finial tips per post removed
  32 triangles at this start. The original and edit reopened offline.

## Edit and check

- [City](city.json) owns 12 directly bound structures and 29 tiered
  facades. [Landmarks](landmarks.json) adds 20 [drawings](buildings.json)
  with [directed wall traces and height choices](outlines.json). Keep first
  vertex, count, ordered steps, way identity when present and original
  height paired with the exact context. The shared Structure limit is 32.
- [Details](details.json) include the elevated loop, trains, boats, fountain
  jets and bridge steelwork. Absolute displays are decorative. [Walls](walls.json)
  replace seven mapped exteriors. [Stands](stands.json), [signs](marquees.json)
  and [Chinatown gate](gateways.json) have contacts. [Rows](rows.json),
  [masonry](masonry.json), [trees](parkland.json) and [horizon](horizon.json)
  carry the district finishes. Keep mounts, terrain, street geometry, guide
  and walk frame together when reviewing physical changes.
- Local checks: offline compile, `areas` and `assemble` passed. Root and
  four areas fit 512 KiB each; largest 100,291 B. Largest geography
  file 11,882,000 B. On the matching app reader the pack, structure and
  trail bindings passed. Mesh windows with the skyline had finite positions
  at all 31 direct starts; ground was free at each and the horizontal
  segments 3 m forward and one camera distance behind were clear. The
  112 guided links, the east-west passage under the arch and two sidewalk
  samples on Michigan and State passed ground sweeps. Reviewed initial
  app renders and reframed the plaza and river with mesh projections.
  Not a continuous movement, complete crossing, driving, device,
  publication or accessibility review.
