# Console commands (CMD)
The console commands the mod adds, and the small ones that only set something. The commands that film, light,
move or drive have their own areas (SHOT, CLIP, LIGHT, PLACE, VEH).

## Registration
- **CMD-001** When a savegame loads the mod adds 28 console commands, each with a description: vsShot, vsShots,
  vsShowcase, vsStop, vsLight, vsWeather, vsVehicleLights, vsDrive, vsMove, vsSun, vsSpot, vsWork, vsUnfold,
  vsSave, vsPower, vsTarget, vsList, vsEnter, vsMenu, vsKeys, vsTab, vsSpawn, vsFarmName, vsFolder, vsFov,
  vsQuiet, vsClear and vsRadius. Leaving the savegame removes them all.

## Settings for the next clips
- **CMD-002** `vsFolder <name>` makes the clip lists go to that folder (see LIST-002) and answers
  `Folder: <name>` (letters, digits, `-` and `_`, the rest as `_`); `vsFolder` alone answers
  `Folder: the subject's mod`.
- **CMD-003** `vsFov <degrees>` sets the field of view of every shot without `fov=` and answers
  `Field of view: <degrees> degrees`; `vsFov` alone goes back to 40 (`Field of view: 40 degrees`).
- **CMD-004** `vsClear on|off` (empty toggles) switches the check for things in the way (see FRAME-031) and
  answers `Camera moves avoid things in the way: on|off`.
- **CMD-005** `vsRadius <m>` frames every building as that radius (see FRAME-022) and answers
  `Building size: <m> m`; `vsRadius` alone goes back to the building's own size and answers
  `Building size: from its placement area`.
- **CMD-006** `vsKeys <keys>` only answers `Keys for the runner: <keys>`: the runner reads the step in the log and
  types the keys (see RUN-041).

## Menus
- **CMD-010** `vsMenu` alone logs the in-game menu's pages (`<n> <name>`) and every screen and dialog, and answers
  `<n> menu pages, <m> screens/dialogs: listed in the log`.
- **CMD-011** `vsMenu <page name or number>` opens the in-game menu and goes to that page, answering
  `In-game menu, going to page <name>`; when the menu doesn't switch, it tries again every frame (8 times), then
  clicks the page's sidebar button, then selects its row in the sidebar list, then steps through the pages, and
  gives up with a log line after about 520 frames.
- **CMD-012** `vsMenu <screen or dialog>` opens the screen (a dialog as a dialog) whose name holds the text (an
  exact name wins) and answers `Opened <name>`; nothing matching answers
  `No screen, dialog or menu page called <name>: vsMenu lists them`.
- **CMD-013** `vsMenu close` closes every dialog and menu and answers `Menus closed`.
- **CMD-014** `vsTab <name or number>` switches the open menu page's tab (by its tab row, or by clicking a tab
  button a mod added) and answers `Tab <name>`; else, a menu page with that name answers `Page <name>`; else it logs
  the tabs and answers `No tab '<name>': the tabs are in the log`. With no page open it answers
  `No menu page open`.
