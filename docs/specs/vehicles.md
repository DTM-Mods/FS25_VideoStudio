# Targets and vehicles (VEH)
Picking what to film, getting into it, and the console commands that make a machine drive, work, run or unfold
for the camera, load one from the shop, or rename a farm for the video.

## Target and list
- **VEH-001** `vsTarget <text>` looks for the text (any case) in the name, the mod and the file name of every
  vehicle (pallets left out) and building. A hitched one wins (a header on its harvester), then the nearest. It
  answers `Target: <vehicle|building> <name> (<mod>, <d> m[, on <root vehicle>])` plus
  ` (<n> more match; the nearest wins)` when more matched.
- **VEH-002** With no match it answers `Nothing called '<text>'. vsList shows the names near you.` and logs the 8
  nearest with their mod and distance; the target stays as it was.
- **VEH-003** `vsTarget` alone forgets the target and answers
  `Target: what you sit in, or the nearest vehicle/building`.
- **VEH-004** A target that was deleted (or lost its root node) is forgotten, with a log line, and the subject is
  found again as without one (see FRAME-001).
- **VEH-005** `vsList [text]` logs the vehicles and buildings, nearest first, as
  `<d> m  <kind> <name> (<mod>)[  on <root>]`: all within 150 m, or with text every match; at most 40 lines. It
  answers `<n> found; vsTarget <part of a name> picks one`, `Nothing called '<text>'` or `Nothing within 150 m`.

## Getting in
- **VEH-010** `vsEnter [name]` gets into a vehicle with a seat and answers `Getting into <name> (<d> m)`: with a
  name, the nearest whose name holds it; without, the target's root vehicle, else the nearest. Already sitting in
  the target's root vehicle it answers `Already in <name>`. With nothing found it answers `No vehicle` or
  `No vehicle called <name>`.
- **VEH-011** A target without a seat (a building, an implement on its own): the player goes on foot to 60 m from
  it, 35 degrees round from its front (leaving the vehicle first), so its full detail loads, and the answer is
  `On foot 60 m from <name> (it has no seat), so its detail loads`.
- **VEH-012** 2 s after getting in, the engine is started and the vehicle's first outside camera is chosen.

## Driving, working, power, folding
- **VEH-020** `vsDrive <km/h>` (sitting in a vehicle) starts the engine and sets cruise control on at that speed:
  it drives straight on, nobody steers. It answers `Driving straight on at <km/h> km/h (vsDrive stop)`.
  `vsDrive stop`, `vsDrive 0` or `vsDrive` alone turn cruise control off (`Cruise control off`); anything else
  answers `vsDrive <km/h> or vsDrive stop`; a vehicle without cruise control answers
  `This vehicle has no cruise control`.
- **VEH-021** `vsWork on` (the default) unfolds, lowers and switches on what is hitched, the way the game's helper
  starts work (the AI start events, each implement's start line, switched on when it can be); `vsWork off` raises
  and switches it off again. It answers `Work on (lowered, switched on): <n> implement(s)` or
  `Work off (raised): <n> implement(s)`.
- **VEH-022** `vsPower` starts the engine and switches on the vehicle and everything hitched that can be (nothing
  lowered or unfolded); `vsPower off` switches them off and stops the engine. It answers
  `Engine <running|off>, <n> part(s) switched <on|off>`.
- **VEH-023** `vsUnfold` unfolds the target (else what the player sits in) and everything hitched to it the way it
  works (its turn-on fold direction, unfold when it has none); `vsUnfold fold` folds it. It answers
  `Unfolding <n> part(s) of <name>` or `Folding ...`, `Nothing foldable on <name>`, or
  `Nothing to unfold: sit in it or vsTarget it`.
- **VEH-024** `vsDrive`, `vsWork` and `vsPower` on foot answer `Sit in the vehicle first (vsEnter)`.

## For the video only
- **VEH-030** `vsSpawn <text>` loads the shop vehicle whose name, file or mod holds the text (a mod's first, then
  the shortest name) 25 m ahead of where the camera looks, 0.2 m above the ground, not saved with the game, for the
  player's farm 1; once loaded it is the target. It answers `Loading <name> (<mod or base game>)`; no match
  answers `No shop vehicle with '<text>' in its name, file or mod`; no text answers `vsSpawn <part of a shop name>`.
- **VEH-031** `vsFarmName <farm id> <name>` renames that farm for this session only (the runner never saves the
  game) and answers `Farm <id>: '<old>' -> '<name>' (this session only)`; an unknown farm answers
  `No farm <id>`, missing words `vsFarmName <farm id> <name>`.
- **VEH-032** `vsSave` saves the game now, while the player plays, and answers `Saving the game`
  (`Can't save here` when the game can't).
