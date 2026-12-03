# Moving to a better place (PLACE)
Where a machine is parked there is often a shed, trees or other machines in the way. `vsMove` takes it, with
everything hitched to it, to a flat, open place the camera can go all the way round, or next to a tree for a
forestry machine; `vsMove back` returns it. `vsSpot` saves a place per map.

## vsMove
- **PLACE-001** `vsMove` moves the target vehicle (else what the player sits in) and everything hitched to it,
  through the attached implements of each.
- **PLACE-002** The place is the map's saved spot (see PLACE-030) when there is one. Otherwise it is searched on
  rings 40, 70, 100, 140, 190, 250, 320 and 400 m from the machine, 16 directions on each, nearest first: the
  ground within the machine's radius plus 16 m (at half and full distance, 8 directions) may rise or fall at most
  1.0 m plus 2% of that, there is no water, and nothing but the machine's own parts is in a box over it (that
  far each way, from 0.4 to 7.6 m above the ground).
- **PLACE-003** A place is taken only when the camera sees it from all round: from 16 directions on a ring 3 times
  the machine's radius plus 4 m (at least its radius plus 16 m), low (2.5 m) and high (9 m), a ray to the machine
  hits nothing but the ground and the machine. When no place passes that, the first place that passes PLACE-002
  is taken and the answer adds ` (no place seen clear from every side: something may be in some views)`.
- **PLACE-004** Moving: everything is unhitched, taken out of physics, each part set to its new position (turned
  round the middle of the whole, at the same height over the ground plus 0.05 m), put back into physics and hitched
  again as it was (lowered or not).
- **PLACE-005** It answers `Moved <name>[ with <n> hitched] <d> m to an open, flat place` (or `to your spot`),
  with `, facing the light` when turned to the sun and `; NOT hitched again: <names>` for anything that didn't
  hitch again.
- **PLACE-006** With the sun found (see FRAME-040) and not `vsMove keep`, the machine is turned so that the front
  three-quarter view (35 degrees) has the sun behind the camera.
- **PLACE-007** `vsMove` answers `Already moved: vsMove back first` after a move, `Buildings stay where they are`
  for a building target, `Nothing to move: sit in it or vsTarget it` with nothing, and
  `No open, flat place within 400 m: stand somewhere nice and vsSpot` when nothing fits.

## Back
- **PLACE-020** `vsMove back` puts everything back where it was (unhitched, moved, hitched again as in PLACE-004)
  and answers `Back where it was: <name>`, or `Nothing moved`. Leaving the savegame does it too.

## Next to a tree
- **PLACE-010** `vsMove tree` takes the forestry machine (the target vehicle, else what the player sits in) next
  to the nearest standing tree within 60, then 120, then 200 m: not a felled log (not static), not a stump, not a
  tree already cut, and with a trunk the head can cut (at most 0.9 of the head's cut diameter when known).
- **PLACE-011** The machine faces the tree with it 7 m ahead of the crane (with an automatic arm, a quarter of the
  way from its detection's least to its greatest radius, along its detection node's forward), from one of 12
  directions round the tree.
- **PLACE-012** A spot is taken only if no other tree is within the machine's radius plus 1.5 m, none is within
  2.8 m of the crane's way in or within 3 m on the near side of the tree, the ground under the machine varies at
  most 0.35 m, there is no water and nothing else (no building) is in the way.
- **PLACE-013** It answers `Moved <name> <d> m, next to a tree <reach> m ahead of its crane[ (trunk <w> m)]`, or
  `No tree with open ground next to it within 200 m`; `vsMove back` returns it.

## Spots
- **PLACE-030** `vsSpot` saves where the player stands and the way the camera looks as this map's spot (map id,
  else its title) and answers `Spot for <map> saved: vsMove puts machines here, facing the way you look`;
  `vsSpot clear` removes it and answers `No spot on this map: vsMove finds an open, flat place by itself`.
- **PLACE-031** Spots are saved in `modSettings/FS25_VideoStudio/settings.xml` as
  `videoStudio.spots.spot(i)` with `map`, `x` and `z` (2 decimals) and `yaw` (4 decimals), and read when a
  savegame loads. Screenshot Studio's spots (`modSettings/FS25_ScreenshotStudio/settings.xml`,
  `screenshotStudio.spots`) are read first, so Video Studio's own win for the same map.
