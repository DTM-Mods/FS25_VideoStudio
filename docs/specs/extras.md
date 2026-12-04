# Music, trailers, the tools zip and the icon (XTRA)
The music generator, trailers cut from many mods' videos, how the tools are packed for the release, and the
script that draws the mod's icon.

## Music
- **XTRA-001** `vs_music.py` (`fs25_video.py music <out.wav> <seconds> [--seed n]`) writes a WAV of exactly that
  many seconds, 48 kHz, 2 channels, 16 bits, from nothing but numbers (nobody's recording): its loudest sample at
  0.89 of full scale.
- **XTRA-002** The same seed, key and tempo make the same track; another seed makes another one (another chord
  progression for seeds 1 to 4, another arpeggio for odd and even seeds).
- **XTRA-003** It fades in from silence over its first 1.5 s and out to silence over its last 5 s (a sixth of
  it when shorter).
- **XTRA-004** How it sounds: a calm pad, a picked arpeggio, a round bass, drums after the first 4 bars and gone
  for the last 4. [manual]

## Trailers
- **XTRA-010** `make_trailer.py <spec.json>` makes a storyboard from the spec's shots: each is a clip of a mod
  (`<clip>.*` in the mod's newest run folder `<VS_VIDEOS>/<time>_<mod>/clips`), from `from` (default 0.25 s) for
  `seconds` (default 3.5) at `speed`, with a chip naming the mod (`label`, else the title of its plan in
  `videos/`, else its name without `FS25_`), and its zoom, title, end card and caption; `cut` joins it straight.
- **XTRA-011** A trailer has no hook and no game sound, the brand's intro and outro (`outro_seconds`, default 8),
  the watermark, generated music, 0.4 s dissolves (`tdur`), the link https://dtmmods.com, and its thumbnail from
  the spec's `thumbnail.shot` (default the first) at its middle.
- **XTRA-012** It goes to `<VS_VIDEOS>/trailers/<name>/` without a teaser; `--sheet` makes only `moments.jpg`,
  the start, middle and end of every shot.
- **XTRA-013** `trailers/dtm_channel.json` is valid: every shot names a mod that has a plan in `videos/`, and a
  clip.

## The tools zip
- **XTRA-020** `tools/build_tools_zip.py [out]` makes `VideoStudio_Tools.zip` with every file git tracks under
  `tools/`, `tests/` and `presets/`, `.vscode/tasks.json`, `scripts/VideoStudio.lua`, `modDesc.xml`,
  `README.md` and `LICENSE.txt`, all in the folder `VideoStudio_Tools/` (no `__pycache__`).
- **XTRA-021** The release has both zips: the build makes `FS25_VideoStudio` (not checked against the ModHub rules:
  it never goes there) and `VideoStudio_Tools`.
- **XTRA-022** The `.cmd` shortcuts run `fs25_video.py` (through `_py.cmd`) with `py -3`, else `python`: `film`
  (`run`, asking for the savegame, plan and target when started without arguments, then `--make`), `record`,
  `make` (asks for the clips folder) and `test` (`tests/run_all.py`: every offline test, see XTRA-024; exit code
  1 when one fails).
- **XTRA-023** The shortcuts pause at the end only when double-clicked in Explorer, not when started from a
  terminal. [manual]
- **XTRA-024** `tests/run_all.py` runs every `tests/test_*.py`, each in its own Python, and exits with 1 when one
  fails. With the environment variable `CI` set it leaves out `test_pipeline.py` (it encodes a whole video, minutes):
  every requirement it checks is checked by a faster test too, so the CI build still covers them.

## The icon
- **XTRA-030** `tools/make_icon.py` draws the mod's icon, `icon_videoStudio.png` (256x256, RGBA), into the
  repository's root; the icon in the repository is exactly what it draws.
