# Every color (COLOR)
`vsShot colors` films the machine in every color the shop offers: one short clip per color, with a copy of the
machine loaded in that color where it stands, and the camera carrying on round between them, so the cut from one
to the next looks like the paint changing.

## Which colors
- **COLOR-001** The machine is the subject's named machine (see FRAME-003). The configuration gone through is
  `config=` when the shop item has it; else the first of baseColor, baseMaterial, designColor, designMaterial,
  rimColor and wrappingColor with more than one choice whose title (the vehicle XML's
  `<name>Configurations#title`, with its l10n text) says body, paint, karosserie or lackierung; else the first
  of them whose title names no other part (hub, rim, wheel, tire, `tyre`, felge, nabe, seat, sitz, interior, innen,
  leather, leder, light, beacon, glass); else the first of them; else any configuration with "color" in its name
  and more than one choice (in alphabetical order).
- **COLOR-002** A machine with no such configuration logs `Colors: <name> has no color option: skipped` (with
  ` called <config>` when one was asked for) and the next clip plays.
- **COLOR-003** Only the choices the shop lets you pick are filmed (not `isSelectable = false`). With more than
  `max=` (default 12), that many are spread over the list, the first and the last always in: choice
  1 + round(k (n - 1) / (max - 1)) for k = 0 .. max - 1.
- **COLOR-004** `max=` is rounded down and is at least 1: `max=1` (or 0, or less) films only the first choice.

## The clips
- **COLOR-010** Each color is its own clip of `dur=` seconds (default 3), linear, played before whatever was
  queued after `vsShot colors`.
- **COLOR-011** The camera turns `deg=` degrees (default 70) over all the colors, from `angle=` (default 30): each
  color's clip starts where the last one stopped and turns sweep / n.
- **COLOR-012** Every color clip has the same distance: the widest the whole sweep needs.
- **COLOR-013** The second and later colors settle for 1.6 s under their START card (see CLIP-020).

## The copies
- **COLOR-020** For each color a copy is loaded the way the shop does it: the machine's configurations with the
  color changed, at the machine's position and rotation, the shop offset ignored, without physics, not saved with
  the game, for the machine's farm. The START card stays up until the copy has loaded. The clip list gets the
  color's name (or `<config> <i>` when it has none), its place and the count (see LIST-012).
- **COLOR-021** While the copies are filmed the machine and what is hitched to it are hidden; they are shown again,
  and the last copies deleted, when the next clip that isn't a color starts and when the run ends. Each color's
  copies are deleted when the next color loads.
- **COLOR-022** What is hitched changes color with it: a copy of each hitched machine that has the same
  configuration with more than one choice (else its own color configuration, picked as in COLOR-001), in the choice
  with the same name (any case), else the one at the same place in its list.
- **COLOR-023** A copy that doesn't load in 30 s is logged and its clip skipped; a copy that fails or loads in a
  bad state is deleted and, when it is the main machine's, the clip is skipped.
- **COLOR-024** A copy is put where the original is part by part (when they have as many parts) and folded like
  the original: each folding part's animation at the original's time, and the original's fold time and fold
  direction. This is done again every frame until the clip ends, so unfolded wings don't drift back.
- **COLOR-025** `fold=alt` leaves every second color (the 2nd, 4th ...) folded as it loads, placed only at the
  machine's spot; the others are unfolded like the original.
