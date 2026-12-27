# F Market & Wharves · San Francisco

[Streetcar 2](streetcar.json) is a local study of the surface electric
streetcar. No cable cars, subway tracks, depots or live service data.

- **Geography:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). This derivative
  database uses the [street selection’s BBBike extract](README.md),
  2026-12-12T00:00:00Z. Offer the JSON with the attribution.
- In [inbound](https://www.openstreetmap.org/relation/2007933) then
  [outbound](https://www.openstreetmap.org/relation/2007934) order, join
  the track ways at common nodes. Trim the overlap at 17th & Castro and
  Jones & Beach. Close the final segment back to the first vertex. Do not
  reverse Market or reuse Jefferson for the return via Beach Street.
- `track` and `head`: `[x,z]` metres east and south, rounded to centimetres
  in `sf-streets-v1` (`x = 88100 × (lon + 122.44)`,
  `z = 111000 × (37.77 − lat)`). `index` is the zero-based track vertex
  at a stop, not a walking point. `head` is an estimated right-hand
  boarding point on the pedestrian side, not the rails. Keep the street
  model and boarding locations together when changing the walk frame.
- **Stops:** one call per [SFMTA F stop](https://www.sfmta.com/routes/f-market-wharves),
  merging low and raised boarding positions. Stop IDs checked against
  [SFMTA / DataSF Muni Stops](https://data.sfgov.org/d/i28k-bkz6),
  2026-04-08, [PDDL 1.0](https://opendatacommons.org/licenses/pddl/1-0/).
  Prefer the mapped tram stop to the agency map pin; infer 13318 just
  beyond the turn at Noe onto 17th. Passenger labels are abbreviated.
- 740 track vertices, 58 directed calls including the two termini,
  approximately 16.29 km around the circuit. `kph` is an illustrative
  straight-line speed ceiling for the following leg, not a posted limit.
  No timetable, accessibility or navigation claim.

## Editing the service

World dev.107 and a matching client. Keep the walking frame, mapped
relations, licence and stop order intact. Edit `service` with the track.

- `termini`: pairs of stop ID and destination, in travel order. The
  first is the circuit origin; at the second the rollsign changes back.
  `shared` identifies the two Ferry Building stops with existing shelters.
- `median`: directed pairs of stop IDs along the Embarcadero. The
  worker keeps boarding approaches in concrete. `closeView` brings the
  camera inward along the tight Beach Street frontage. Use ordered,
  non-overlapping spans within each list; no wrap past the origin.
- `name` starts with the line letter. `via`, `operator`, `car` and the two
  `cards` supply the coach signs and lettering. The consumer draws the
  PCC model, fits overhead wires and controls boarding, speed and braking.
  This is not a general streetcar provider for other walking frames.
