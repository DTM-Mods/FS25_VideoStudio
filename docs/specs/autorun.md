# The autorun (AUTO)
The runner (`fs25_video.py run`, see RUN-020) writes a list of steps into a file, starts the game with that
savegame and watches the log; the mod reads the file and runs the steps one after the other.

## The file
- **AUTO-001** The file is `<profile>/modSettings/FS25_VideoStudio/autorun.xml`: `autorun#savegame` (the
  savegame's number), `autorun#created` (`YYYYmmdd_HHMMSS`) and the steps `autorun.step(i)` in order, each trimmed;
  empty steps are left out.
- **AUTO-002** It is looked at once, as soon as the mission has started and there is a local player.
- **AUTO-003** It is run only in the savegame it names; in another one it logs
  `autorun: autorun.xml is for savegame <n>, this is <m>: not run` and leaves the file.
- **AUTO-004** A file older than 20 minutes (or from the future) logs `autorun: autorun.xml is old (<created>),
  not run` and is deleted; a file that runs is deleted as soon as it is read.
- **AUTO-005** The time in the file and the game's date are compared in minutes of the calendar (leap years and
  month lengths counted), so a file from 23:55 is 10 minutes old at 00:05 the next day.

## The steps
- **AUTO-010** The first step starts 12 s after the file is read (`autorun: started, <n> steps, first in 12 s`).
  Before it, dialogs the game opened by itself are closed (and logged).
- **AUTO-011** A step is a console command with its words as arguments, `wait <seconds>` (default 1) or `quit`.
  Each logs `autorun: step <i>/<n> <step> -> <answer>`; a command that fails logs `ERROR <message>` as its answer
  and the steps go on; an unknown step answers `unknown step`.
- **AUTO-012** The next step starts when the clips a step queued are all filmed and its pause is over: vsLight 4 s,
  vsWeather 6, vsEnter 8, vsMenu 2, vsKeys 4, vsDrive 3, vsWork 4, vsPower 4, vsUnfold 10, vsTarget 1, vsMove 6,
  vsSpawn 10, vsTab 2, every other command 1 s (an unknown step 0 s).
- **AUTO-013** After the last step it logs `autorun: done, <n> clip(s)` (every clip filmed during the autorun);
  `quit` logs that and `autorun: quitting` and ends the game.
- **AUTO-014** The steps also go on while a menu is open (from the GUI's update).
