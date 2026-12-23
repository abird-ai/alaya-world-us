# Windward Strand

Local Solo study at Ocean Beach, San Francisco. The three dinghies,
colors, names and beach finish are a design, not observed vessels or
a statement about access. Do not combine overlapping selections.

- [City](city.json): plain streets in `sf-streets-v1`, metres east/south.
  [Shore](layout.json) uses the original 20 m grid without grade edits.
  The west sand line excludes trees; the shade marks the park behind it.
  No bridge survey, landing, crossing permission or skyline kit.
- [Three sails](places.json): start at `/strand/sails`. Walk north or south
  on the sand. The [dinghy](details.json) repeats offshore with three
  silk colors. Its height is absolute, not an offset from the beach.
  Edit a sail inside the model bounds; moving a boat needs a new selection.
- Original model, composition and text: Ālaya contributors, MIT.
  [Sources and dates](../san-francisco/README.md): roads, context, detail
  and derived geography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), not MIT.
  Retain attribution and offer all three databases under the same terms.
  USGS 3DEP N38W123: US public domain, approximate elevation.
- From this regional root, use World dev.68 and approved San Francisco packs:
  `alaya-world --workspace . assemble windward-strand "$inputs" "$new"`.
  Keep the four identities and grid together. No default or hosted changes.

Local checks: sector rejoin matched direct assembly. Desktop GPU Solo
opened all three views. A sail edit and rollback restored the respective
entry meshes offline without a new client.
