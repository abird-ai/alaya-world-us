# Ālaya World — United States

Community-authored United States source for
[Ālaya World](https://github.com/abird-ai/alaya-world).
Local authoring only. No regional publication, national coverage or automatic arrivals.

## Where to edit

| Work | Source |
| --- | --- |
| Chicago Riverwalk, Loop and lakefront | [Coverage, assembly and rights](districts/chicago/README.md) |
| Manhattan, from the Battery to Inwood | [Central Park, other walks and assembly](districts/new-york/README.md) |
| San Francisco streets, terrain and rights | [Input notes](districts/san-francisco/README.md) and [geography compiler](districts/san-francisco/compile.py) |
| Guides, routes, shore, grades and areas | [Places](districts/san-francisco/places.json), [layout](districts/san-francisco/layout.json) and [city](districts/san-francisco/city.json) |
| Golden Gate and its approaches | [Crossing](districts/san-francisco/peninsula/golden-gate.json), [walk survey](districts/san-francisco/peninsula/survey.json) and [toll plaza](districts/san-francisco/peninsula/plaza.json) |
| Local heights | [Vista Point](districts/san-francisco/art/heights.json) and [Wind Rose outbuilding](districts/windward-strand/heights.json) |
| Rotundas | [Round House Café](districts/san-francisco/art/round-house.json) and [Wind Rose](districts/windward-strand/wind-rose.json) |
| Overlooks | [Vista Point](districts/san-francisco/art/vista.json) and [North sand](districts/windward-strand/overlook.json) |
| Reflections | [Windward twin span](districts/windward-strand/mirror.json) |
| Moving boats | [Windward sailing circuit](districts/windward-strand/regatta.json) |
| Scenic spans | [Bay Bridge](districts/san-francisco/art/bay-bridge.json) and [Windward breakwater](districts/windward-strand/breakwater.json) |
| Pier 39 and Fisherman’s Wharf | [Signs and pennants](districts/san-francisco/art/marquees.json) |
| Dragon Gate and Grant Avenue | [Tiled roofs and lantern wires](districts/san-francisco/art/gateways.json) |
| Union Square and Castro | [Column, palms and flags](districts/san-francisco/art/squares.json) |
| Distant blocks and skyline | [San Francisco](districts/san-francisco/art/horizon.json) and [Bernal Ridge](districts/bernal-ridge/horizon.json) |
| Alcatraz Island | [Masonry and ruins](districts/san-francisco/art/masonry.json) |
| Lombard Street | [Hairpin survey, flowers and tint](districts/san-francisco/borders.json) |
| Park planting and view clearings | [Mapped parkland](districts/san-francisco/parkland.json) |
| Sand, survey cuts and sea extent | [Coastal elevation](districts/san-francisco/elevation.json) and [Windward Strand](districts/windward-strand/layout.json) |
| Surveyed landmarks | [San Francisco skyline](districts/san-francisco/art/skyline.json) and [Kite Press](districts/bernal-ridge/landmarks.json) |
| Models and finishes | [Powell turnaround](districts/san-francisco/art/turnaround.json), [street rows](districts/san-francisco/art/rows.json), [painted row](library/painted-row/README.md) and [Steiner survey](districts/san-francisco/peninsula/steiner.json) |
| Independent studies | [Tideglass House](districts/tideglass-house/README.md), [Cypress Gallery](districts/cypress-gallery/README.md), [Bernal Ridge](districts/bernal-ridge/README.md) and [Windward Strand](districts/windward-strand/README.md) |

## Geography and contribution

- [region.json](region.json): logical source identity and development owner.
- [sources.json](sources.json): unselected candidates only; reviewed OSM and USGS inputs live with the city compiler.
- [PLAN.md](PLAN.md): ordered regional work and qualification.
- [library/](library/README.md): reusable model-source conventions.
- [districts/](districts/README.md): place and layout conventions.
- [CONTRIBUTING.md](CONTRIBUTING.md): contribution and rights boundaries.

## Development

With Bun 1.4.5 and the trusted local World dev.108 CLI, set `tool` to
the standalone `alaya-world.js` and `region` to this checkout's absolute
path. No package has been published.

```sh
bun --no-install --no-env-file "$tool" --workspace "$region" city san-francisco
bun --no-install --no-env-file "$tool" --workspace "$region" city cypress-gallery
bun --no-install --no-env-file "$tool" --workspace "$region" city bernal-ridge
bun --no-install --no-env-file "$tool" --workspace "$region" city windward-strand
```

[Assembly](districts/san-francisco/README.md#assemble-a-local-city)
also needs approved packs and captures. Keep generated outputs out of Git.
The optional metadata check (`bun /path/to/alaya-world/tools/check.ts .`)
neither compiles a city nor activates it.

## License

Code, documentation and original metadata are MIT licensed.
Imported geography, models, photographs and recordings require their own
explicit rights and attribution. See the city selection for data-specific
rights. Candidate URLs are research references, not redistribution grants.
