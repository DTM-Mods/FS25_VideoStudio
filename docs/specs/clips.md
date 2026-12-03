# Clips, cards and the run (CLIP)
How a clip is filmed: the queue and the run of clips, the START and END cards the cutter finds in the recording
(see CUT-001), the timing, the camera, the HUD and the player while filming, and stopping. The game can't record
video; the tools record its window, so everything here is about what is on screen, frame by frame.

## Queue and run
- **CLIP-001** Clips are filmed in single player only: in a multiplayer game `vsShot` and `vsShowcase` answer
  `Single player only`, and they and the keys film nothing; with no mission they answer `No game`.
- **CLIP-002** `vsShot` queues one clip and answers `1 clip(s) queued`. Clips queued while a run is going play
  after the ones before them; the first clip queued starts a run.
- **CLIP-003** A run hides the HUD for every clip that doesn't keep it (ui, `hud=1`) and makes the mod's camera
  the active one; when the run ends the HUD is as it was before the run and the player's camera is active again.
- **CLIP-004** At the end of a run the mod shows the notification `Video Studio: <n> clip(s) filmed`, except
  while the autorun is filming (it would be in the next clip's picture).
- **CLIP-005** A clip that has nothing to film (no target, not in a vehicle, no vehicle within 40 m and no
  building within 150 m) is skipped with the notification `Video Studio: nothing to film nearby`, and the next one
  plays; pov and ui need no subject.

## The cards
- **CLIP-010** The START card goes up in the same frame the clip starts: the whole screen magenta (1, 0, 1).
  The END card is the whole screen cyan (0, 1, 1).
- **CLIP-011** Both cards carry the clip's number as 8 cells along the bottom quarter of the screen (each 1/8 of
  the width, 0.25 high), white for 1 and black for 0, the most significant bit on the left.
- **CLIP-012** Clip numbers count up over every run of the session, from 1; the number on the card is
  ((n - 1) mod 255) + 1, so it is never 0.
- **CLIP-013** The cards are drawn with an image overlay of `textures/white.png` colored per cell when the engine
  can make one, else with `drawFilledRect`; both are the engine's own functions, kept when the mod loads, so
  muting other mods' drawing (see QUIET-001) never hides them. The log says which when the mod loads:
  `Cards: image overlay` or `Cards: drawFilledRect`.
- **CLIP-014** The cards are the last thing drawn in a frame: in the mod's draw, over the GUI (menus), and after
  the mission's draw even when another mod appends its own drawing to the mission's draw later (the mission's
  draw is wrapped again when the clip starts).

## Timing
- **CLIP-020** The START card stays up while the camera jumps and the view streams in: 3.0 s before the first
  clip of a run, 1.6 s before every later one; at most 0.8 s before a pov or ui clip.
- **CLIP-021** Then the card goes and the clip rolls for its length (`dur=`), the camera moving with the clip's
  easing; then the END card shows for 0.45 s, and the next clip starts.
- **CLIP-022** A clip filmed until stopped (`dur=0`) rolls until `vsStop`, Right Shift + 0 or its `max=`.
- **CLIP-023** Clips run on the game's real time, and also go on from the GUI's update while a menu pauses the
  mission.

## Camera, HUD and player
- **CLIP-030** The mod's camera is made once (40 degrees field of view) and added to the camera manager; for each
  frame of a clip it is put at the pose's position looking at the pose's look point, with the clip's field of
  view.
- **CLIP-031** pov and ui clips leave the player's camera on (the mod's camera never takes over); pov hides the
  HUD, ui keeps it.
- **CLIP-032** `help=0` on a clip hides the game's F1 help box while it rolls (the HUD's input help); it comes
  back when the run ends.
- **CLIP-033** On foot, the player's own character is hidden while a clip with the mod's camera rolls, and shown
  again when the run ends.
- **CLIP-034** `keys=<key words>` (key words joined with `,`) at `at=` seconds (default 0.5) into the roll logs
  `[VideoStudio] keys: <words>` once, which the runner types into the game (see RUN-041); `keys2=`..`keys5=`
  with `at2=`..`at5=` give more. `run=<command>` (`:` for spaces) runs a console command at that time and logs
  its answer.

## Stopping
- **CLIP-040** `vsStop` (and Right Shift + 0) clears the queue. While a clip rolls it answers
  `Stopping: the clip ends now`: the END card follows at once and the run ends. Otherwise (before the clip rolls,
  or while its END card shows) it answers `Stopped`: the clip is dropped (one whose END card was up is not in the
  clip list either) and the run ends at once. With nothing going it answers `Nothing running`.
