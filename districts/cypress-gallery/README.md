# Cypress Gallery

Fictional San Francisco design study, not a real building, public route or
access claim. Local Solo selection only. Keep it separate from the
overlapping San Francisco selection.

Five copper fans shelter an off-centre arcade. Two return walls frame
seats inside the gallery. A planted bank rises on each side.
From `/cypress/front`, walk straight to the lift; visit the lookout,
return and choose a bench. `/cypress/alcove` enters beside one seat.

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
- At the regional root, use World dev.96, its matching Solo client and
  the approved four-pack directory:
  `alaya-world --workspace . assemble cypress-gallery "$inputs" "$new"`.
  This does not register a destination or authorize publication.

Local check: sector rejoin matched direct assembly. Desktop GPU Solo
verified the approach, cancellation, lift both ways, exit and bench
alongside a flat Singapore hall. No device, Live or public qualification.
