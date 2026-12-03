# Specs

What DTM Video Studio must do, as numbered requirements: the mod (`scripts/VideoStudio.lua`) and the tools that
record, cut and edit (`tools/`). The offline tests in `tests/` name the IDs they check (`python tests/run_all.py`);
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs"), and
the CI build runs it with `spec-check: strict`.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**SHOT-012**~~ Retired in 0.2.0.0, replaced by SHOT-041.`); its number is never used
again.

| File | Area | IDs |
|------|------|-----|
| [package.md](package.md) | The mod zip: modDesc, script, texts, the five keys, loading and leaving a savegame | `PKG-` |
| [shots.md](shots.md) | The 20 shots, their options and the showcase sets | `SHOT-` |
| [clips.md](clips.md) | The run of clips, the START/END cards, timing, camera, HUD, stopping | `CLIP-` |
| [cliplist.md](cliplist.md) | The clip list `_clips_<time>.xml` each run writes | `LIST-` |
| [framing.md](framing.md) | The subject, its box, the distance, things in the way, the sun | `FRAME-` |
| [work.md](work.md) | Moving machines (follow, tripod) and the time-lapse | `WORK-` |
| [vehicles.md](vehicles.md) | vsTarget, vsList, vsEnter, vsDrive, vsWork, vsPower, vsUnfold, vsSpawn, vsFarmName, vsSave | `VEH-` |
| [colors.md](colors.md) | Every color: copies, sweep, hitched machines, folding | `COLOR-` |
| [light.md](light.md) | Light presets, mist, weather, the vehicle lights | `LIGHT-` |
| [quiet.md](quiet.md) | Other mods' drawing muted during clips | `QUIET-` |
| [place.md](place.md) | vsMove (open ground, next to a tree), vsMove back, vsSpot | `PLACE-` |
| [console.md](console.md) | The console commands, vsFolder, vsFov, vsClear, vsRadius, vsKeys, vsMenu, vsTab | `CMD-` |
| [autorun.md](autorun.md) | The autorun file and its steps | `AUTO-` |
| [cut.md](cut.md) | The cutter: cards found, clips cut, the clip lists, the contact sheet | `CUT-` |
| [runner.md](runner.md) | The runner: plans, checks, window, backup, the game, its log, keys | `RUN-` |
| [modplans.md](modplans.md) | A video per mod (`videos/*.json`), batches, complete | `PLAN-` |
| [editor.md](editor.md) | The editor: storyboard, styles, pieces, sound, thumbnail, chapters, teaser, Shorts, check, brand | `EDIT-` |
| [recorder.md](recorder.md) | The recorder: the game window and its sound | `REC-` |
| [prompt.md](prompt.md) | The step window and the steps filmed by hand | `PROMPT-` |
| [extras.md](extras.md) | The music generator, trailers, the tools zip, the icon | `XTRA-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not
built.

Written in American English, like everything the player reads (color, center, meter; cover crop, not
`catch crop`): the spec check reports British spellings and terms.
