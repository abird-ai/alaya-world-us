# New York City · Manhattan Island

`earth/us` · `new-york` · `/us/nyc` (`/nyc`) · City 1 `streets` · `nyc/walk-v1`.
Local source only. Start at `/us/nyc/central-park` facing Bethesda Fountain.
All drawing and contact data use the shared street reader. No custom client,
external service, guide photographs or Live grant.

## Explore

- **Central Park**: `/nyc/mall` follows 380 m of the elm promenade. Continue
  toward Bethesda Terrace. `/nyc/bow` and `/nyc/gapstow` start beside the
  crossings. `/nyc/belvedere`, `/nyc/boathouse`, `/nyc/strawberry-fields`,
  `/nyc/great-lawn`, `/nyc/sheep-meadow`, `/nyc/reservoir`, `/nyc/harlem-meer`.
- **Park edge**: `/nyc/met`, `/nyc/guggenheim`, `/nyc/plaza`, `/nyc/columbus-circle`.
- **Midtown and downtown**: try `/nyc/times-square`, `/nyc/grand-central`,
  `/nyc/chrysler`, `/nyc/empire-state`, `/nyc/flatiron`, `/nyc/world-trade`,
  `/nyc/battery`. North: `/nyc/harlem`, `/nyc/washington-heights`,
  `/nyc/fort-tryon`, `/nyc/inwood`. All 32 starts in [places.json](places.json).

## Assemble offline

From the application root with the three checkouts side by side, Python 3.13
(standard library), Bun 1.4.5 and the matching World CLI. Use a fresh directory:

```sh
work=$(mktemp -d .cache/nyc.XXXXXXXX)
mkdir "$work/assets"
python3 -I ../alaya-world-us/districts/new-york/streets/compile.py "$work/inputs"
bun --no-env-file --no-install ../alaya-world/src/cli.ts --workspace ../alaya-world-us areas new-york
bun --no-env-file --no-install ../alaya-world/src/cli.ts --workspace ../alaya-world-us \
  assemble new-york "$work/inputs" "$work/assets/nyc" > "$work/city.json"
```

The output row selects the assembled body, not the source `city.json`. Preserve
[geography attribution and download rights](SOURCES.md). Four geography packs:
10,687,293 bytes total; largest 5,305,868. Compact root 15,928 bytes;
`nyc/manhattan` 92,562; `nyc/central-park` 43,886. `buildings.json` is close
to the **source** file ceiling (64 KiB); the Structure budget is full (32).

## Edit and check

- [City](city.json): local frame, visits, horizon and areas. Four direct models
  bind the Naumburg Bandshell, One Times Square and both Broadway frontages
  between 43rd and 44th by first vertex and count. Two tiered facades bind
  Columbus Circle and 432 Park Avenue by way. [Buildings](buildings.json) and [outlines](outlines.json): 28 Structure
  drawings with directed centimetre surveys. Preserve winding, first point,
  source height and mapped way when present. Foundation follows the high side
  of each footprint. Extend storefronts below the shared −0.16 m plinth line.
  Heights and all parts above it are in metres.
- [Details](details.json): local XYZ, yaw in radians. Absolute mounts for the
  terrace, fountain, bridge trims, Strawberry Fields and the last section of
  One WTC's mast. [Stands](stands.json): terrain-relative mounts and contact
  for balustrades, planters, benches and lanterns. Contact does not come from
  the display meshes. [Planting](parkland.json) and the four authored elm rows
  in [the encoder](streets/compile.py) also affect walking.
- [Layout](layout.json): 20 m relief, local grade edits and a mapped Mall walk.
  Its end indices refer to the packed nodes, not OSM node IDs. Stop before the
  blocked final segment of way 1315433305. Review contact again after map edits.
- Local checks: offline pack compilation and digest comparison, CLI `areas`
  and `assemble`, application `checkStreetScene`, finite mesh positions at all
  32 starts in 390 m windows with skyline, arrival and straight-line clearance
  3 m ahead / 5 m behind, Mall path segments and both bridge centerlines.
  Local GPU Solo views: Times Square, Bethesda, Bow, Gapstow and the reservoir.
  Not mobile, complete route, publication or real-world access validation.

## High Line · walking edition

The [expanded guide](../README.md#local-walking-editions) includes
`/nyc/chelsea-high-line`. [Preparation](study/prepare.py) mounts the
[screen](../../library/greenway/terminal-upright.json) at the last
[span](study/greenway.json), 11.76 m above datum. Edit the two upright
sections and seven rivets as one row member. Keep the fitted bounds,
171-face budget and 1.13 m pitch. The matching NYC walk-v2 worker
draws this inside 109 m of the span, **not** the terminal point.
The end plate, glass and camera envelope stay with the viaduct.
No upper walking level or new access. No change to the compact edition.

## Upper Bay · private Solo walking edition

Use World dev.156 and the matching private Solo client for `nyc/walk-v2`.
[Preparation](study/prepare.py) stages [upper-bay.json](study/upper-bay.json)
as `art.upperBay` when the guide includes both `nyc-whitehall` and
`nyc-st-george`. Keep both view starts within 17 m of their boarding
points. With neither, the short guide has no crossing. One alone is
invalid. To disable the ferry, set `"service": false`. Keep the component:
omitting `art.upperBay` selects legacy behavior.

- `seconds`: integer crossing duration, 60–120 seconds each way.
- Each view uses four fractions of elapsed crossing time: ease-in start,
  full start, full end, ease-out end. Each value after the first must be
  at least 0.04 greater than the previous one. Inclusive bounds:
  `libertyOutbound` 0.12–0.5, `libertyReturn` 0.4–0.8, `downtownReturn` 0.3–1.

The trusted client controls the vessel, course, view targets, contacts and
access. Only timing and service availability are editable. Restore the
client and edition together on rollback. No publication.

## Limits

- Covers the principal island, not the borough's separate islands, other
  boroughs, New Jersey or full cross-river spans. The surrounding river surface
  continues beyond the survey. Ignore apparent continuations of cropped roads.
- Outdoor, stylized massing. The wider city uses actual mapped rings, shared
  facades and grouped distant blocks, not surveyed architecture on every lot.
  No interiors, public transit service, dynamic signs or complete construction
  history. Skyline views, tree clearances and street furniture need visual review.
- One ground surface; banks and lake paint drape over terrain. Bow and Gapstow
  use dry strips and decorative rails, not vertical deck simulation. The
  terrace is compressed onto one grade. Other elevated routes, tunnels,
  building passages and shoreline edges can be discontinuous or inaccessible.
