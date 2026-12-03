# Subject and framing (FRAME)
What a clip films (the subject), how big the camera takes it to be, how far back it stands so all of it is in
the picture, and how a move goes round something in the way.

## The subject
- **FRAME-001** The subject is the target (`vsTarget`, see VEH-001), else what the player sits in, else on foot
  the nearest vehicle within 40 m (pallets and vehicles without a config file left out), else the nearest
  building within 150 m. Between vehicles or buildings a mod's one wins over a game's one up to 50 m further away.
- **FRAME-002** A vehicle comes with everything hitched to it: the root vehicle and all its child vehicles are
  framed together.
- **FRAME-003** Sitting in a vehicle, the clip is named after a hitched machine from a mod (the last one in the
  list), else the root vehicle; a target vehicle is named after itself. The subject's mod is its mod's name, or
  `basegame`.

## How far back
- **FRAME-010** The camera stands as far back as it must for every corner of the subject's box to fit in 74% of
  the 16:9 picture at the clip's field of view, from the pose's angle and elevation (distance 1 in a pose); never
  closer than 3 m.
- **FRAME-011** A vehicle's box is its size box (width, length and height with their offsets; 3 x 4 x 3 m when it
  has none) for every vehicle of the group, plus the nodes of its work areas when it is unfolded (and up to 3 m
  above them), plus every component's node.
- **FRAME-012** One distance for the whole clip: the widest any of 9 poses along the move needs, so an orbit
  keeps the same distance all the way round.
- **FRAME-013** The camera never goes lower than 0.7 m above the ground under it.
- **FRAME-014** The box is kept in the subject's own frame: when the machine drives or turns, the moves go with it.

## Buildings
- **FRAME-020** A building with a placement area is framed by the area's footprint, as high as the building's own
  meshes standing on that footprint reach (their bounding spheres' middle plus 0.6 of the radius), at most 60 m
  above the footprint; an area that is flat gets a height of 0.45 of its longer side, between 4 and 18 m.
- **FRAME-021** A building without a placement area is framed by its meshes: the biggest visible mesh (radius
  0.3 to 120 m) and those whose middle is within 1.5 of its radius, as a box of 0.75 of each radius around them,
  not reaching below the ground; at most 6000 nodes are looked at.
- **FRAME-022** A building with neither is an 18 m radius box (as high as 0.8 of the radius) around its root;
  `vsRadius <m>` makes every building that radius instead (see CMD-005).
- **FRAME-023** The building's size is logged once per building:
  `<name>: framed as <x>x<z>x<y> m by its <how> (meshes alone: <size>)`.

## Something in the way
- **FRAME-030** A camera position is clear when rays from it to 27 points of the subject's box (corners, edge
  middles, face middles and the middle, from a little above its bottom) hit nothing up to 0.8 m before the box,
  other than the ground and the subject's own parts; and when no tree crown (overlap boxes of 4.5 m every 4.5 m
  along the way) is between it and the box. What is in the way is named: a vehicle's or a building's name, else
  the node's name in quotes, or `trees (<d> m from the camera)`.
- **FRAME-031** Before a clip, 7 poses along the move are checked. If any is blocked, the other ways round are
  tried in this order: mirrored, 12 degrees higher, mirrored and 12 higher, 60 degrees further round, -60, 120,
  -120, 24 degrees higher (never above 80 degrees); the first with nothing in the way is taken, else the one with
  the fewest blocked views, else the move as it was. The log says
  `Clip <n> <shot>: <what> in the way of <b>/7 views, taken <how> (<left> blocked now)` or
  `... from every side; taken anyway`.
- **FRAME-032** A clip whose angle is fixed (see SHOT-016), a pov or ui clip and a tripod clip are never turned
  round; with `vsClear off` (see CMD-004) nothing is checked.

## The sun
- **FRAME-040** With `vsSun on`, a move around a building whose angle isn't fixed is turned so that it starts
  35 degrees round from the side the sun shines on (a building can't be turned to the light). The sun's
  direction is the game's sun light node's (its +Z flipped up when it points down), found as `sunLightId`,
  `sunLight`, `sunId` or `sunNode` of the lighting or the environment.
- **FRAME-041** `vsSun on|off` (empty toggles) answers `Moves start on the sun side: on|off`, with
  ` (sun <d> degrees up)` or ` (no sun found)`.
