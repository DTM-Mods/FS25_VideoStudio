# Machines at work and time-lapse (WORK)
Footage of a machine that moves (driven by the player or by `vsDrive`), and the time-lapse that runs the clock.

## Moving machines
- **WORK-001** follow, side and lead keep their pose around the machine while it drives; the camera eases
  towards where it should be with the shot's lag (see SHOT-005): k = 1 - e^(-dt/lag) of the way each frame, so it
  trails a little like a camera operator. A second update in the same frame moves nothing.
- **WORK-002** flypast puts the camera on a tripod: it stands still for the whole clip, 1.4 m above the bottom of
  the machine's box, ahead of it by `ahead=` meters (default the larger of 2.5 half-lengths and 45% of the way it
  drives in the clip at its speed now) and to its left by `sidem=` meters (default the larger of 5 m and 2.2
  half-widths); `side=right` puts it on the right. The camera turns to look at the machine as it passes.

## Time-lapse
- **WORK-010** timelapse runs the game clock from its `from=` hour to its `to=` hour (default 6 to 21) across the
  clip's roll, setting the time at most every 40 ms, on the same day.
- **WORK-011** When the time-lapse clip ends, the game's day and time are put back where they were before it.
