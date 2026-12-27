# District and place source

Group named neighborhoods and precincts in readable directories. Give each
place a stable ID independent of its directory name or repository. Keep local
layouts and geographic connections in reviewable text.

Unique landmark Blender sources may live beside their place layout. Reusable
components belong in ../library. Source district boundaries do not dictate
the runtime streaming cell size, presence room or repository layout.

Use real geographic identity for observed features; record any deliberate
fictional additions separately. A model's artistic fidelity and confidence in
its factual reconstruction are distinct.

[San Francisco](san-francisco/README.md) owns the initial citywide street and elevation selection.

[Cypress Gallery](cypress-gallery/README.md) and
[Tideglass House](tideglass-house/README.md) are alternative walk-in
halls on the same San Francisco site. Select one at a time. Local studies only.

[Bernal Ridge](bernal-ridge/README.md) pairs the USGS relief grid with
a fictional kite display on ordinary streets. Local study only.

[Windward Strand](windward-strand/README.md) uses the same survey with
a sand line and three offshore sailboats. No crossing kit.

## Local walking editions

- [New London, Connecticut](new-london/README.md) has its own preparation.
- [Chicago](chicago/study/) · [input sources](chicago/SOURCES.md).
- [New York](new-york/study/) · [input sources](new-york/SOURCES.md).
  Put both USGS DEM tiles beside the outer rows.

For the expanded maps with outer rows, run from this root in an isolated
offline environment with the verified inputs, separate scratch directory
and `d=districts/<district>/study`:

```sh
python3 -B "$d/extract.py" . "$pbf" "$work/outer.jsonl.gz"
python3 -B "$d/prepare.py" . "$work" "$work/edition" "$d/places.json"
```

The [station and plaza](new-london/study/depot.json),
[High Line](new-york/study/greenway.json) and
[Museum Campus](chicago/study/exposition.json) own their fitted drawings.
Keep the last two as named components, not inline city data.

Use World dev.119 `--workspace "$work/edition/source" assemble` with
`"$work/edition/inputs"` and a fresh destination. The local guide and
`gatherings.json` select viewpoints and fictional groups in district
metres. `street-life.json` selects vehicle mix, lighting and link framing.
Keep mapped data under its original licence. These editions
still need matching client drawings. No public selection or Live grant.

[Chicago](chicago/study/railway.json) owns elevated and surface lines,
grade transitions, platforms, trains, stair and lift fits and mezzanines.
[New London](new-london/study/railway.json) owns the coastal railway
and the parallel bridge surveys. These are
static interpretations, not timetables or grants of access. Retain the
district source notices and ODbL attribution with all map-derived rows.
