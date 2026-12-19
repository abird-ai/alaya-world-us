# Ālaya World — United States

Community-authored world source for United States, part of
[Ālaya World](https://github.com/abird-ai/alaya-world).

**Status: local San Francisco source.** [Street and terrain selection](districts/san-francisco/README.md)
for the first outdoor city. No regional publication, national coverage
or automatic arrivals.

## Contents

- [region.json](region.json): logical source identity and development owner.
- [sources.json](sources.json): unselected candidates only; reviewed OSM and USGS inputs live with the city compiler.
- [City selection](districts/san-francisco/README.md#city-selection): places, guide, map and landmark inputs.
- [PLAN.md](PLAN.md): ordered regional work and qualification.
- [library/](library/README.md): reusable model-source conventions.
- [districts/](districts/README.md): place and layout conventions.
- [CONTRIBUTING.md](CONTRIBUTING.md): contribution and rights boundaries.

## Development

Keep the city compiler and its input notes together. Blender sources belong
in ordinary Git as independent assets. Generated runtime packs belong in build
output and published artifact storage.

The current central metadata checker can validate this checkout when its
source is available:

```sh
bun /path/to/alaya-world/tools/check.ts .
```

This is an optional seed check, not a distributed SDK or world compiler.
The later SDK will be pinned to an actual released revision so regional
authors can obtain it without the private application source. No fictitious
package, floating remote executable or sibling dependency is required to
edit this seed.

The application runs independently using selected data, not a runtime
checkout of this repository.

## License

Code, documentation and original metadata are MIT licensed.
Imported geography, models, photographs and recordings require their own
explicit rights and attribution. See the city selection for data-specific
rights. Candidate URLs are research references, not redistribution grants.
