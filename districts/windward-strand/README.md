# Windward Strand

Local Solo study at Ocean Beach, San Francisco. The three moored dinghies, race,
offshore span, telescope, pavilion and beach finish are fictional,
not observed features or a claim about access. Do not combine overlapping selections.

- [City](city.json): plain streets in `sf-streets-v1`, metres east/south.
  [Shore](layout.json) uses the original 20 m grid without grade edits.
  The west sand line excludes trees; the shade marks the park behind it.
  No bridge survey, landing, crossing permission or skyline kit.
- `elevation.view`: extend the sea 4,800 m each way from the window
  centre. Omit `treeDetail` to keep full mapped and roadside forms.
  Removing `view` restores the 4,400 m sea without moving the shore.
- [Three sails](places.json): start at `/strand/sails`. Walk north or south
  on the sand. The [dinghy](details.json) repeats offshore with three
  silk colors. Its height is absolute, not an offset from the beach.
  Edit a sail inside the model bounds; moving a boat needs a new selection.
- [Sailing circuit](regatta.json): five smaller boats sail a closed
  lap at 3.8 m/s. Watch from Three sails or South sand. Each team
  has one color. Keep the closing turn west of the moorings. Omit
  `art.fleet` and the `regatta` area together to leave just the three
  moored boats. No access, contact or changes to the shore.
- [North sand](overlook.json): face southwest at `/strand/north`.
  The `dune` area pairs a 10 m sea wall with a single brass telescope
  pointing west. Edit the optical head in [details.json](details.json).
  The post and wall block movement; the paving follows the beach.
  Remove the area, `art.overlooks` and `brass-scope` together to omit it.
- [Wind Rose](wind-rose.json): start at `/strand/rose` facing northeast.
  The `rose` area pairs a 22-point SGC2 outline (ODbL below) with an
  original [lantern roof](details.json). Keep the 13 m mapped height.
  Twelve ribs divide the copper roof above a glazed ground floor.
  Edit the lettering or colors without moving the sign, wall or door.
  This is an exterior only. Remove the area, `art.rotundas` and the
  `wind-rose` Detail together to restore the mapped exterior.
- [Wind Rose outbuilding](heights.json): a 4.2 m local roof beside the
  pavilion. The four-point SGC2 outline (ODbL below) has no measured
  height. The estimate is fictional. Omit `roofs` and `art.localHeights`
  together to restore the default height without touching the pavilion.
- [Breakwater](breakwater.json): a copper-colored twin span behind
  the sails, 963 m west of the main view. Look southwest from North sand
  and northwest from South sand to see the beacons. Place one terminal
  Structure at each end. The four 700 m half-runs use 25 m trusses.
  Keep the 2,400 m visibility range and both ends together in the
  resident `breakwater` area. No mapped road replacement, contact,
  traffic or landing.
- [Reflection](mirror.json): look west from Three sails. The sea mirrors
  the four towers, central pier and two decks. Local offsets increase
  southward from the pier. Remove `art.waterscape` and its area path to
  omit the reflection alone. Omit the entire `breakwater` area and both
  `art.scenic` and `art.waterscape` to restore open sea.
- Original models, composition and text: Ālaya contributors, MIT.
  [Sources and dates](../san-francisco/README.md): roads, context, detail
  and derived geography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), not MIT.
  Retain attribution and offer all three databases under the same terms.
  USGS 3DEP N38W123: US public domain, approximate elevation.
- From this regional root, use World dev.100 and approved San Francisco packs:
  `alaya-world --workspace . assemble windward-strand "$inputs" "$new"`.
  Keep the four identities and grid together. No default or hosted changes.

Local checks: sector rejoin matched direct assembly. Desktop GPU Solo
opened all four views. The span kept grade and clearance at 17,066
points. Offline return, interrupted update, retry and rollback restored
the matching meshes on the same client, including the telescope and pavilion updates.
Removing and restoring the race changed one draw, not the landing.
