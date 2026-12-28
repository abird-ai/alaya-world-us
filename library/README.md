# Reusable regional assets

Store independently editable regional components here: building families,
vegetation, materials, street furniture and architectural elements.

For a real contribution, use a small directory per asset containing its
original .blend or generator source, relative texture inputs, license and
provenance metadata. Keep render exports, LOD output and build caches out of
Git. A generator should be pinned and reproducible; AI generation creates
source artifacts, not a required AI call during each build.

Prefer one reusable building family plus text parameters over thousands of
nearly identical Blender files. Promote cross-region components into the
central library only when reuse justifies it.

[Painted row](painted-row/README.md) is the first local family. Its
editable Detail 4 JSON is the source, not generated mesh output. Districts
reference each drawing by region-root path and supply their own surveys.
This does not define a general asset interchange format.

[Breaker](tideglass/breaker.json) is an original MIT-licensed Detail 4
drawing for [Tideglass House](../districts/tideglass-house/README.md).
One wave canopy, four mounts, two regional paint schemes.

[Chicago Riverwalk](../districts/chicago/README.md#riverwalk-furniture--walking-edition)
pairs two editable drawings with a café furniture generator. MIT.
The walking edition derives the 27 mounts from the district's stands.

[High Line screen](greenway/terminal-upright.json) repeats one pair of
uprights and its rivets nine times. Original MIT-licensed Detail 4 art.
See [New York](../districts/new-york/README.md#high-line--walking-edition).

[Platform benches](platform/platform-bench.json) and [bins](platform/platform-bin.json)
are original Ālaya Detail 4 art under the repository MIT license.
[New London](../districts/new-london/study/railway.json) supplies the
bay layout and contact dimensions separately.

[Sound ferries](sound-ferries/deckhouses.py) shares a generator between
two ships. Original Ālaya art under the repository MIT license. See
[New London](../districts/new-london/README.md) for offline preparation.
