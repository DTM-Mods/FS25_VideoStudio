# A video per mod (PLAN)
`videos/<ModName>.json` says how one mod's video is filmed and made (`fs25_video.py mod <name>`); `batch` films
several mods in one game session. The plan's words go on top of the automatic storyboard (see EDIT-010).

## The plan file
- **PLAN-001** `fs25_video.py mod <name>` takes `videos/<name>.json` (any case), else the first plan whose file
  name holds the name; with none it stops with `No plan for <name> in <folder> (fs25_video.py mods lists them)`.
  A plan without `mod` takes its file name.
- **PLAN-002** Every plan in `videos/` is valid JSON, names a mod `FS25_...` that matches its file name, and every
  step it has is a console command of the mod (or `wait`, `quit`), every `vsShot` a shot of the mod and every
  `plan` one of the runner's plans.
- **PLAN-003** The plan's steps (its `steps`, else its `plan`'s, default showcase) get the target, the light, the
  field of view and `vsFolder <folder or mod>` as in RUN-002, the move of RUN-003 (`move` in the plan, by default
  only for vehicle plans without steps of their own; `"move": "tree"` is `vsMove tree`), and `hand=1` becomes
  `hand=<mod>` (see PROMPT-010).
- **PLAN-004** `fs25_video.py mods` lists every plan's mod, kind and savegame and whether its video is made.

## On top of the storyboard
- **PLAN-010** A plan's title, kicker, line, style, grade, bars, music, music_seed, game_audio, hook, url and
  description replace the storyboard's; its thumbnail words are added to the thumbnail.
- **PLAN-011** `drop` leaves those shots out; a plan with its own steps (no vsShowcase among them) keeps only the
  shots its steps film (all, if none of them is there); `order` sorts the sections by shot; a how-to
  (`"kind": "script"`) keeps the order it was filmed in and puts the end card on its last clip.
- **PLAN-012** `sections` adds to a section by `<shot>#<n>` (the n-th of that shot) or by `<shot>`.
- **PLAN-013** The title is on the first section and the end card on the last (unless a section has it already).
- **PLAN-014** The thumbnail's clip: the plan's `thumbnail.shot` (`ui#2`), else a how-to's first ui clip, else the
  storyboard's pick if it is still in the video, else the first section; at `thumbnail.at` (default 0.6). A hook
  whose clip was left out goes.
- **PLAN-015** `cuts` (or the steps filmed by hand) cut one long clip into sections: each from `from` to `to`
  seconds (to 0.3 s before the end when open), with its caption, keys, chapter, speed and zoom; the title on the
  first, the end card on the last, no hook, the thumbnail at `thumbnail.second`.
- **PLAN-016** Steps filmed by hand with a caption become the cuts: each from when it started (the times the step
  window saw, `hand_times.json`, else its `at`, plus its `skip`) to 0.2 s before the next step started; steps
  without a caption (walking somewhere) are left out.

## Several mods in one session
- **PLAN-020** `fs25_video.py batch <names>` films every plan's steps one after the other in one game session,
  with `vsMenu close` between two mods; the plans must use the same savegame (else it stops); every mod they list
  in `with_mods` is switched on for the run; `batch todo` takes every plan not skipped whose video isn't made yet.
- **PLAN-021** The batch's clips go to each mod's own folder, `<VS_VIDEOS>/<time>_<Mod>/clips/`, by the clip list
  each clip came from (its vsFolder), each with its own `clips.json` (and its part of `hand_times.json`); a mod
  with no clips is named, and each mod's video is made (one failing doesn't stop the others).
- **PLAN-022** `fs25_video.py complete <names>` moves each mod's newest finished video to
  `<VS_VIDEOS>/complete/<Mod>.mp4` with `<Mod>_thumbnail.jpg` and `<Mod>_description.txt`; a mod's video counts as
  made when it is in `complete/` (or a folder in it) or in a run folder of that mod.
