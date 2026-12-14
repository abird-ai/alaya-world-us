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

No model assets are present yet. The exact asset metadata schema will be
qualified with the first compiler slice.
