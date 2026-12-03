# The step window (PROMPT)
`tools/vs_prompt.py`: a small window beside the game window that tells the player what is going on while the
runner films (hands off, or your turn), says the steps filmed by hand out loud, and waits for "next". The recorder
only grabs the game window, so the step window is never in the video.

## What it shows
- **PROMPT-001** The runner writes what to show into `<VS_VIDEOS>/prompt.json` (state, title, detail, a countdown
  time, the next step, the runner's process id and the progress bar), as a whole new file each time and only when
  something changed; the window reads it a few times a second.
- **PROMPT-002** While the mod runs its steps the window says hands off (`wait`) with what the step does in plain
  words (`Filming every color`, `Filming a slow circle round it`, `Filming the screen`, `Filming a camera move`,
  `Putting the machine back where it was`, `Putting the time of day back`, and one line per command, e.g.
  `Setting the light and the time of day`; `Filming: hands off` for others) and `Step <i> of <n>: <command>`.
- **PROMPT-003** When it closes it says `Done` and the window goes 8 s later (or when the runner is gone).
- **PROMPT-004** The bar: each step weighs about as long as it takes (a clip its length plus 3 s, colors 70 s, a
  showcase 95 s (quick 50, building 80, work 60), a wait its seconds, a clip filmed by hand as long as its steps),
  it fills with the steps done plus the time in the one running, and its label is the mod being filmed
  (`Mod <i> of <n>: <title>` in a batch), with the time left.
- **PROMPT-005** The window sits right of the game window, else left of it, else below, else over the game's top
  right corner.
- **PROMPT-006** How the window looks, that it follows the game window, never takes the focus and lets clicks
  through to the game. [manual]

## Steps by hand
- **PROMPT-010** A clip with `hand=<mod>` (from `hand=1`, see PLAN-003) is filmed by hand when the plan has `hand`
  steps: `Get ready: your turn` with the first step, a countdown to 2 s after the clip's log line (its START
  card and settle come first), then each step in turn (`YOUR TURN`, what to do, why, and the next step).
- **PROMPT-011** Each step waits for the player, however long: "next", "go", "ready", "done" (said) or Right Shift
  + 9 goes to the next step; "pause", "wait" or Right Shift + 8 pauses, and "go on", "continue" or Right Shift + 8
  goes on with the step started over, so the pause isn't in the video.
- **PROMPT-012** Each step is said out loud when it starts (the first with `Your turn: <mod's title>.` before it);
  the voice control doesn't listen while it speaks and for 0.8 s after, so its own words don't count.
- **PROMPT-013** When each step really started (seconds into the clip, pauses left out) is kept for the cuts
  (`hand_times.json`, see PLAN-016).
- **PROMPT-014** After the last step it says `Thanks. Hands off now.` and stops the clip (types Right Shift + 0),
  once more 6 s later if the clip still runs.
- **PROMPT-015** Right Shift + 8 and + 9 are read from the keyboard itself, once per press, so they work in every
  game menu; speech is Windows' own offline recognition and voice, only the few words above. [manual]
