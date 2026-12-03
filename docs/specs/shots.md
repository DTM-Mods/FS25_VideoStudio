# Shots and options (SHOT)
The camera moves the mod can film (`vsShot <shot> [options]`), what each one does by default, the options that
change it, and the showcase sets (`vsShowcase`). A pose is given around the middle of the subject: an angle off
its front (90 = its left side, 180 = its rear), an elevation in degrees and a distance in "framed" units (1 = the
whole subject fills the picture, see FRAME-010).

## The shots
- **SHOT-001** There are 20 shots, listed in this order: orbit, arc, pushin, pullback, crane, drone, topdown,
  front, rear, flyby, pass, static, timelapse, follow, side, lead, flypast, pov, ui, colors.
- **SHOT-002** Each shot's default length in seconds and its easing: orbit 16 sine, arc 9 sine, pushin 8 out,
  pullback 9 inout, crane 9 sine, drone 12 sine, topdown 9 sine, front 7 out, rear 8 sine, flyby 8 linear,
  pass 9 linear, static 8 linear, timelapse 12 linear, follow 12 linear, side 10 linear, lead 10 linear,
  flypast 10 linear, pov 10, ui 8, colors 3 linear.
- **SHOT-003** The moves around a parked subject: orbit starts 35 degrees off the front, 14 degrees up, at
  distance 1.0 and turns to 395 degrees (once all the way round); arc goes from 15 to 70 degrees, 4 up, at 0.95;
  pushin comes in from 1.75 to 1.0 at 35 degrees, 9 up; pullback starts on a detail (28 degrees, 6 up, 0.42, the
  look point 0.7 forward and 0.15 up) and ends on all of it (40 degrees, 12 up, 1.1); crane rises from 2 to 40
  degrees up while it backs off from 1.0 to 1.25; drone goes from -25 degrees, 52 up, 2.5 to 65 degrees, 36 up,
  1.45; topdown looks from 84 degrees up, from 1.45 to 1.05, turning from 0 to 40; front pushes in head-on
  (0 degrees, 3 up) from 1.6 to 0.95; rear arcs from 150 to 210 degrees, 10 up; static stays at 35 degrees,
  12 up, 1.0; timelapse looks from 35 degrees, 14 up, 1.15 to 1.05.
- **SHOT-004** flyby slides the camera along the subject's left side (90 degrees, 8 up) from 0.9 ahead to 0.9
  behind, always looking at the middle; pass slides closer (0.5, 10 up) from 0.55 to -0.55 with the look point
  sliding along.
- **SHOT-005** The shots for a moving machine: follow from behind (180 degrees, 15 up, 1.2) with 0.45 s of camera
  lag, side alongside (90 degrees, 6 up, 1.05) with 0.35 s, lead in front looking back (22 degrees, 8 up, 1.25)
  with 0.45 s, and flypast from a tripod (see WORK-002).
- **SHOT-006** pov and ui use no camera of the mod's: the player's own camera is filmed; ui keeps the HUD and
  the menus in the picture.
- **SHOT-007** The six easings run from 0 at the start to 1 at the end: linear; sine (0.5 - 0.5 cos(pi t));
  inout (cubic, 4t^3 in the first half); out (1 - (1 - t)^3); in (t^3); smooth (6t^5 - 15t^4 + 10t^3). An unknown
  easing name is sine.

## Options
- **SHOT-010** Options are `key=value` words after the shot. The key is letters or underscores with at most one
  digit at the end, read in lower case; a number value is a number, anything else stays text; words without `=`
  are ignored.
- **SHOT-011** `dur=` sets the length in seconds. `dur=0` (or `dur=until`) films until stopped, for at most `max=`
  seconds (default 300, never more than 1800).
- **SHOT-012** `angle=` sets the start angle and moves the end angle by as much; `deg=` makes the end angle the
  start angle plus deg; `dir=-1` turns the other way round.
- **SHOT-013** `side=left` or `side=right` takes the move on that side of the machine (its left is the positive
  angle), mirrored when it was on the other side.
- **SHOT-014** `elev=` sets the start elevation and moves the end elevation by as much; `dist=` multiplies the
  start and the end distance; `height=` lifts the camera by that many meters; `fov=` sets this clip's field of
  view (else `vsFov`'s, else 40 degrees).
- **SHOT-015** Raw pose keys set one value of the start (`<key>0=`) or the end (`<key>1=`) pose: `a0= a1= e0=
  e1= d0= d1= lz0= fov1=` and the others.
- **SHOT-016** `angle=`, `side=`, `a0=` and `a1=` fix the angle: such a clip is never turned by the obstacle
  check or the sun (see FRAME-031, FRAME-040).
- **SHOT-017** `ease=` picks one of the six easings; `smooth=` sets the seconds of camera lag; `hud=1` keeps the
  HUD in the picture.
- **SHOT-018** timelapse takes `from=` and `to=` (game hours, default 6 and 21); colors takes `max=` (most colors,
  default 12) and `config=` (the configuration to go through).
- **SHOT-019** `vsShot` with an unknown shot answers `No shot called <shot>: vsShots lists them` and queues
  nothing; `vsShot` alone answers `vsShot <shot> [options]: vsShots lists the shots`.
- **SHOT-020** `vsShots` logs every shot in order with its default length and what it is, then the options, and
  answers `20 shots listed in the log`.
- **SHOT-021** `anchor=world` keeps the camera's move and its look point where the subject stood when the clip
  started: when the machine drives on, the camera doesn't go with it.

## Showcases
- **SHOT-030** `vsShowcase <set>` queues a set of clips and answers `Showcase <set>: <n> clips`: vehicle (pushin,
  orbit, pullback, arc, crane, flyby, rear, drone), quick (pushin, orbit, arc, drone), building (pushin `e0=8
  d0=1.5 d1=0.9`, orbit `e0=12 dist=0.95 dur=20`, arc `dist=0.9`, crane `e1=30`, flyby `e0=8 dist=0.9`, drone
  `d0=1.6 d1=1.15 e0=38 e1=28`) and work (follow, side, lead, flypast, side `angle=-90`, drone).
- **SHOT-031** `vsShowcase` without a set takes building when the subject is a building, else vehicle.
- **SHOT-032** An unknown set answers `Showcases: building, quick, vehicle, work` and queues nothing.
