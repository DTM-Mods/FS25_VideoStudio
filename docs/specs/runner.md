# The runner (RUN)
`tools/fs25_video.py run` films a plan in one go: it checks the setup, sets the game window, backs the savegame
up, writes the autorun file (see AUTO-001), starts the game through Steam, presses START, records, ends the game
without saving, puts everything back and cuts the clips. `tools/vs_game.py` holds the game side.

## Plans
- **RUN-001** Eight plans, each ending with `quit` and explained by `fs25_video.py plans`: smoke (vsEnter, a 3 s
  static and a 6 s orbit), showcase (golden light, vsShowcase, colors, light off), quick (golden, the quick
  showcase), colors (midday, colors), building (golden, vsSun on, the building showcase, a time-lapse), work
  (midday, vsWork on, vsDrive 9, wait 4, the work showcase, vsDrive stop, vsWork off), lights (an arc at dawn, a
  push-in in morning mist, a 10 s orbit at midday, a crane at golden hour, an 8 s arc at night) and full (the
  showcase, colors, a drone in morning mist, an arc from the right, a 12 s orbit at night).
- **RUN-002** `--target <name>` puts `vsTarget <name>` first (any other vsTarget step goes); `--light <id>` turns
  every vsLight step except `vsLight off` into that light; `--fov` and `--folder` add `vsFov` and `vsFolder` right
  after vsEnter (at the start without one).
- **RUN-003** The vehicle plans (smoke, showcase, quick, colors, lights, full) move the machine to open ground:
  `vsMove` right before the first vsShot or vsShowcase (after the light, so it turns to that sun) and
  `vsMove back` before `quit`; `--no-move` films it where it stands, `--move` moves it in any plan, and
  `--steps` films only the steps given (`--move` to move).

## Before the game starts
- **RUN-010** The run stops before anything is written when the game is running, when the mods folder has no
  `FS25_VideoStudio.zip`, or when its modDesc version isn't the repository's; `--anyway` goes on regardless. The
  runner never copies the mod into the mods folder.
- **RUN-011** A savegame without Video Studio switched on gets it, and every mod a plan lists in `with_mods`, for
  this run only: a `<mod modName="<name>" title="<English title>" version="<version>" required="false"
  fileHash=""/>` line after the last mod line of `careerSavegame.xml` (title from the zip's modDesc, quotes and `&`
  made safe; version `1.0.0.0` when it has none). Mods already on, or without a zip in the mods folder, are left
  out.
- **RUN-012** Every farm in the savegame's `farms.xml` gets a neutral name for the session as the first steps
  (`vsFarmName <id> <name>`, the names Green Valley Farm, Riverside Acres, Hilltop Grain Co., Meadow Brook Farm and
  Oak Lane Farm in turn), so no real farm or player name is in a video.
- **RUN-013** The game window is set in `game.xml` to the run's size (`--window`, default 1600x900) and windowed:
  only `width`, `height` and `fullscreenMode` inside `<display>` change; the old values go back after the run.
- **RUN-014** The savegame folder is zipped to `modSettings/FS25_VideoStudio/autorun/backup_<folder>_<time>.zip`
  first; after the run, a savegame the game changed (any file's size or time) is moved aside and the backup put
  back, and the changed copy is deleted unless `--keep-changed`. Only the 3 newest backups are kept.
- **RUN-015** The autorun file gets the savegame's number, the time now and the steps (`quit` added unless
  `--keep-open`); it is removed after the run.
- **RUN-016** `--dry-run` prints the savegame and the numbered steps and stops: nothing is written, the game isn't
  started.
- **RUN-017** `fs25_video.py saves` lists every `savegame<n>` with a `careerSavegame.xml`: its number, whether
  Video Studio is on in it, its name, map and date, and the installed and the repository version of the mod.

## The game
- **RUN-020** The game is started through Steam (`-applaunch 2300320 -autoStartSavegameId <n> -skipStartVideos`);
  when Steam waits for an answer of its own (a cloud dialog) the runner says so and stops (exit 2), and when the game
  hasn't started within 3 minutes it says so and stops (exit 1).
- **RUN-021** The runner presses Enter in the game window on the screens that wait for it (mod updates, START):
  once the log has been quiet for 12 s after the savegame started loading, at most every 10 s, at most 8 times,
  never after the game is in play or the autorun has started.
- **RUN-022** The recording starts once the autorun has started and stops after the last step; the game is ended
  without saving (closed by force if it doesn't quit within 20 s); the game's log is copied into the recording
  folder.
- **RUN-023** After the run the clips are cut (see CUT-020) and the contact sheet made; with `--make` the video is
  made too (see EDIT-001).

## The log
- **RUN-040** The runner follows the game's `log.txt` as it grows and keeps: the mod loaded, the savegame
  auto-started, play entered, the autorun started, done, quitting or refused (`not run`), the step running, each
  clip as it starts (number and shot, from the mod's lines only), the clips done, and the error lines
  (`Error` or `LUA call stack`). It shows the mod's lines, and error lines and indented lines within 6 lines after
  one of them.
- **RUN-041** Keys to type come from `vsKeys` steps and from the mod's `keys:` lines (see CLIP-034); each is typed
  once, in order.
- **RUN-042** Key words: `click@x,y`, `rclick@`, `mclick@`, `move@`, `wheel@` (in 1920x1080 game coordinates,
  also `x` between them), `hold@<keys>:<seconds>`, `<keys>*<n>` (pressed n times), `pause` (1 s), keys joined
  with `+` (pressed together), key names (enter, esc, tab, space, arrows, f1-f12, num0-num9, the shift, ctrl and
  alt keys ...) and anything else typed as text.
- **RUN-043** Typing into the game window: it is restored and brought to the front first, and nothing is typed
  when it isn't in front (or there is no game window); mouse positions are scaled from 1920x1080 to the window's
  inside, and a click is a button down and up there.
- **RUN-044** That the keys and clicks reach the real game. [manual]

## Folders
- **RUN-050** Recordings, clips and videos go to `<VS_VIDEOS>`, else `<user folder>/FS25 Video Studio`, a folder
  per run named `<YYYYmmdd_HHMMSS>_<plan>`; the game's folder is `<FS25_DOCS>`, else
  `Documents/My Games/FarmingSimulator2025` (OneDrive's Documents first).
- **RUN-051** Every ffmpeg the tools start runs at low priority on Windows, and while the game runs with half the
  processor's threads (at least 2); ffmpeg is found on the PATH or in winget's packages, else the tool stops with
  `ffmpeg not found: install it (winget install Gyan.FFmpeg) and open a new terminal`.
- **RUN-052** `fs25_video.py list` lists every recording folder with how many clips it has and its videos.
