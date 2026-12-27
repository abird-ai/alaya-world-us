# Cypress Gallery

Fictional San Francisco design study, not a real building, public route or
access claim. Local Solo selection only. Keep it separate from the
overlapping San Francisco selection.

Five copper fans shelter an off-centre arcade. Two return walls frame
seats inside the gallery. A planted bank rises on each side.
From `/cypress/front`, walk straight to the lift; visit the lookout,
return and choose a bench. `/cypress/alcove` enters beside one seat.
[Seating](leisure.json) assigns a guest to the first bench and keeps the
other usable. Removing the programme’s seating leaves both solids in place.

- Original layout, finishes, fan model, names and text: Ālaya contributors,
  MIT. The [model](details.json) repeats at the [front piers](layout.json).
  Keep the approach and clearances when changing either.
- [Grid and pack identities](city.json): `sf-streets-v1`, metres east/south.
  USGS 3DEP N38W123, US public domain. Approximate survey; the level
  pad is fictional. Its 25 grid nodes span x −980…−900, z −3940…−3860
  at 4.2 m. The five fan origins use that height. The 6.2 m lift
  reaches 10.4 m. Keep the grade and fan mounts together.
  [Source and terms](../san-francisco/README.md): roads, context and
  detail © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), not MIT.
  Retain attribution and offer all three databases under the same terms.
- At the regional root, use World dev.119, its matching Solo client and
  the approved four-pack directory:
  `alaya-world --workspace . assemble cypress-gallery "$inputs" "$new"`.
  This does not register a destination or authorize publication.

### East Beach Loop

From `/cypress/loop`, choose **Cycle → Wander**. Follow the cycleway
west, turn onto the shared road and return east to the path. Steer to
leave the circuit. Zoom in on the map for the gold line.

[City](city.json) selects five joined ways, no walks, guide or waterfront.
The 352 m centreline gives about 349 m of riding around the corners.
The two connectors and East Beach Road use 2.5 m/s, the cycleway 5 m/s.
For a gentler ride in a Solo copy, set `visit.cycle.pace.cycle` to 3.5.

`visit.riders` uses `loop.route: "lap"` for the cycleway only. Resident
cyclists keep right, 0.55 m from the centreline. Omit `visit.riders`
to keep the guided lap without resident cyclists.

The way IDs and joins follow the street database terms above. This is
a simulation, not a route recommendation.

### Optional approach panorama

In a Solo copy, replace only `visit.panorama` in [city.json](city.json):

```json
{"schema":1,"zones":[{"bounds":{"west":-980,"north":-3940,"east":-900,"south":-3860},"reach":110}]}
```

The 1,900 m view opens within 110 m of the level pad. Compare
`/cypress/front` with the 290 m view on the Tennessee Hollow Trail
at `/at/37.8041892,-122.4522588?heading=0`. To cross on foot, head
north from `/at/37.8055856,-122.4495346?heading=0` to East Beach
Road and return past the starting point. The view follows the last
accepted window, not each footstep. Restore `"open"` for the long
view everywhere.

Local check: sector rejoin matched direct assembly. Desktop GPU Solo
verified the approach, cancellation, lift both ways, exit and bench
alongside a flat Singapore hall. No device, Live or public qualification.
