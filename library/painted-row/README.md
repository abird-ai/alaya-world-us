# Painted row

Original Detail 4 models, [MIT](../../LICENSE). No map data here.
[Steiner](../../districts/san-francisco/peninsula/steiner.json) supplies
the surveyed sites, paint and assembly order separately.

- Anchor at the middle of the street façade. Local +Z faces the street;
  +X runs along it. Heights are metres above the building foundation.
- Choose [shell](shell.json) or [corner](corner.json). Mount the
  [gable](gable.json) and [dentils](dentils.json) at the eaves.
  Repeat the [belt](belt.json) at each sill.
- [Bay](bay.json) includes the entrance steps. The [turret](turret.json)
  is optional. Neither grants access or changes the mapped street.
- Reference a drawing as `"model":"library/painted-row/gable.json"`
  in district art. Use World dev.69 or later. Check every consuming
  district after editing a shared model.
