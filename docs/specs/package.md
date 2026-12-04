# Package and keys (PKG)
What the mod zip is (modDesc, the script, its texts, the card texture), the five keys, and what happens when a
savegame loads and is left. Video Studio is a modder's tool for single player; it never goes to a server or the
ModHub.

## modDesc and files
- **PKG-001** `modDesc.xml` has descVersion 116, the author `DTM Mods, Fennell`, the English title
  `DTM Video Studio`, the German title `DTM Videostudio` and the icon `icon_videoStudio.png`, a 256x256 PNG in the
  repository.
- **PKG-002** The mod is single player only: `<multiplayer supported="false"/>`.
- **PKG-003** It loads one script, `scripts/VideoStudio.lua` (extraSourceFiles), and its texts from
  `translations/translation_<language>.xml` (l10n filenamePrefix `translations/translation`); the English and the
  German file exist.
- **PKG-004** The script runs in Lua 5.1, the game's version: the tests load it with lupa's Lua 5.1.
- **PKG-005** The texture the START/END cards are drawn with, `textures/white.png`, is in the mod: a plain white
  PNG.

## Keys
- **PKG-010** modDesc declares five actions with a keyboard binding each: `VS_SHOWCASE` Right Shift + 1,
  `VS_ORBIT` Right Shift + 2, `VS_FOLLOW` Right Shift + 3, `VS_LIGHT` Right Shift + 4 and `VS_STOP` Right Shift + 0
  (`KEY_rshift KEY_<n>` on `KB_MOUSE_DEFAULT`).
- **PKG-011** Every action has its text `input_<action>` in English and in German. The English texts are
  `Video Studio: showcase (a set of camera moves)`, `Video Studio: 360 degree orbit`,
  `Video Studio: chase camera while you drive (on/off)`,
  `Video Studio: light (golden hour, mist, midday, overcast, dawn, night, off)` and `Video Studio: stop`.
- **PKG-012** The five actions are registered when the game registers the player's global action events (appended
  to `PlayerInputComponent.registerGlobalPlayerActionEvents`), each with its help text hidden from the F1 box.
- **PKG-013** Right Shift + 1 runs the showcase for the subject (as `vsShowcase` without a set, see SHOT-031);
  Right Shift + 2 queues one `orbit` with its defaults; Right Shift + 3 queues `follow dur=0` (a chase camera
  until stopped), or stops the follow clip that is playing; Right Shift + 4 goes to the next light (see
  LIGHT-002); Right Shift + 0 stops (see CLIP-040).

## The docs match the mod
- **PKG-020** Every console command the English modDesc description and the README name (`vs...`) is one the
  mod registers, and every shot in the README's shot table is one of the mod's shots.
- **PKG-021** The README's and the modDesc description's key list matches the bindings: Right Shift + 1
  showcase, + 2 orbit, + 3 follow, + 4 light, + 0 stop.

## Loading and leaving a savegame
- **PKG-030** When a savegame loads, the mod registers its console commands (see CMD-001), reads its settings
  (see PLACE-031), takes its version from the mod manager and logs
  `[VideoStudio] Loaded <version>. Right Shift + 1 showcase, 2 orbit, 3 follow, 4 light, 0 stop. vsShots lists the shots.`
- **PKG-031** Leaving the savegame ends a run that is going (the HUD and the player's camera come back; the clip
  list is written with the clips finished so far, the clip still rolling left out, see LIST-001 and LIST-003), gives
  other mods their drawing back, deletes color copies and shows the originals, puts a moved machine back (see
  PLACE-020), removes every console command, removes and deletes the mod's camera, and forgets the light preset,
  the autorun, the target and the queue.
- **PKG-032** The mod's every log line starts with `[VideoStudio] `: the runner reads the game's log by it (see
  RUN-040).
