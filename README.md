# Ālaya World — United States

Community-authored world source for United States, part of
[Ālaya World](https://github.com/abird-ai/alaya-world).

**Status: planned seed.** No geographic data, Blender models, playable
coverage, runtime catalogs or automatic arrivals are included or enabled.

## Contents

- [region.json](region.json): logical source identity and development owner.
- [sources.json](sources.json): research candidates; none imported or approved.
- [PLAN.md](PLAN.md): ordered regional work and qualification.
- [library/](library/README.md): reusable model-source conventions.
- [districts/](districts/README.md): place and layout conventions.
- [CONTRIBUTING.md](CONTRIBUTING.md): contribution and rights boundaries.

## Development

Edit metadata and planning files directly. Blender sources will live here in
ordinary Git as independent assets. Generated runtime packs belong in build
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

The private Ālaya application remains independently runnable with its built-in
sanctuary. It will read compiled published content, not this Git repository.

## License

New scaffold code, documentation and original metadata are MIT licensed.
Imported geography, models, photographs and recordings require their own
explicit rights and attribution. This seed imports none. Candidate URLs in
sources.json are research references, not redistribution grants.
