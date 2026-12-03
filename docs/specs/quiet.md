# Other mods' drawing (QUIET)
While a clip rolls, what other mods draw on the screen (Courseplay's bar, AutoDrive's lines and labels, the game's
hint boxes) would be in the video. Quiet mode swaps their drawing functions for nothing and gives them back after.

## Clips without the HUD
- **QUIET-001** While a run films a clip without the HUD, these drawing functions do nothing: renderText,
  renderOverlay, drawFilledRect, drawDebugLine, drawDebugPoint, drawDebugTriangle, drawDebugArrow,
  drawDebugAreaRectangle, renderText3D and renderTextAtWorldPosition. They are swapped in the game's global table,
  in every active mod's environment and in the tables behind their metatables (up to 4 levels).
- **QUIET-002** AutoDrive's drawing manager (`ADDrawingManager`, in its mod environment or global) is muted too:
  addLineTask, addArrowTask, addSmallSphereTask, addMarkerTask, addCrossTask and addSphereTask.
- **QUIET-003** When the run ends every muted function is back as it was: the original where it was its own, and
  nothing where it only came through a metatable; a frame without a run never leaves anything muted.

## Clips with the HUD
- **QUIET-010** A clip that keeps the HUD (ui, `hud=1`) while `vsFolder` names a mod mutes only the other mods'
  own drawing: the functions are shadowed in their mod environments, so the game, Video Studio, the `vsFolder` mod
  and the mods named in `keep=` (joined with `+` or `,`) draw as always. AutoDrive's tasks go too, unless
  `FS25_AutoDrive` is kept.
- **QUIET-011** A clip that keeps the HUD without `vsFolder` mutes nothing.

## Switching it off
- **QUIET-020** `vsQuiet on|off` (empty toggles) answers `Other mods' drawing during clips: hidden` or
  `... shown`; when off, nothing is muted.
