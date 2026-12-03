# The clip list (LIST)
Each run of clips writes a list of what it filmed, which the cutter reads to name and arrange the clips (see
CUT-020). It goes into the mod's folder in modSettings, in a folder per filmed mod.

## Where
- **LIST-001** A run with at least one finished clip writes
  `<profile>/modSettings/FS25_VideoStudio/<folder>/_clips_<YYYYmmdd_HHMMSS>.xml`, the time being when the run
  started; the folders are made when the run starts.
- **LIST-002** The folder is the one `vsFolder` set, else the filmed subject's mod (`basegame` for the game's own
  machines), else `misc` when nothing is framed; every character other than letters, digits, `-` and `_` becomes
  `_`.
- **LIST-003** A run that finished no clip (stopped before the first one rolled, or nothing to film) writes no
  list.

## What
- **LIST-010** The root `clips` has `mod` (the subject's mod at the start of the run), `what` (its name), `stamp`
  (the time in the file name), `version` (Video Studio's version) and `map` (the map's title).
- **LIST-011** Each finished clip is a `clip` with `n` (its number), `code` (the number on its cards, see
  CLIP-012), `shot`, `args` (the clip's text as queued, options included), `duration` (the seconds it really
  rolled, 3 decimals), `what` and `mod` (its subject's; `own camera` and the run's mod for a pov or ui clip with no subject), `light` (the light preset's
  id, or `game`), `hour` (the game hour, 2 decimals), `fov` (1 decimal), `blocked` (how many of its views
  something was in, see FRAME-031), `hud` (`true`/`false`) and `description` (the shot's text).
- **LIST-012** A color clip also has `color` (the color's name), `colorIndex` and `colorCount` (see COLOR-020).
- **LIST-013** Clips are listed in the order they were filmed; a clip that was skipped (a copy that didn't load,
  nothing to film) isn't in it.
