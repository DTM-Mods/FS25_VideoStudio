# The cutter (CUT)
`tools/vs_cut.py` (`fs25_video.py cut`) reads a recording frame by frame, finds the mod's START and END cards
(see CLIP-010) and cuts out exactly the frames between them, named from the mod's clip lists.

## Finding the cards
- **CUT-001** The recording is read at 60 fps, each frame scaled down to 32x18. A frame is a START card when at
  least 80% of its top 70% (from the second row) is magenta (red and blue over 170, green under 90), an END card
  when as much is cyan (red under 90, green and blue over 170). The HUD drawn over a corner of a card doesn't
  matter.
- **CUT-002** The clip number is read from 8 cells in the bottom 20% of the frame, left to right: a cell is 1 when
  at least 75% of it is light (luminance 185 or more), 0 when as much is dark (70 or less); a cell in between
  (a frame blended with the next) makes the frame no card, and so does the number 0.
- **CUT-003** Frames of the same card in a row are one run; frames without a card are left out.
- **CUT-004** A clip is every frame after a START run and before the next END run with the same number, less 2
  frames at each end (a card bleeds into the frame next to it), at least 12 frames long. A START with no END of its
  number before the next START of another number (the game ended) is no clip; a number used again later is
  another clip.

## Naming them
- **CUT-010** The clip lists read are every `_clips_*.xml` in a folder of `modSettings/FS25_VideoStudio/`,
  written from 5 s before the recording started to 30 s after it stopped, oldest first; numbers become numbers,
  `hud` true or false, and each clip knows its run (mod, what, map, version, the list's path).
- **CUT-011** The clips found are matched to the list entries by their number, in order, each entry used once.

## Cutting
- **CUT-020** Each clip is cut to `clips/<NN>_<shot>[_<Color>].mp4` (NN from 01 in order, the color with only its
  letters and digits, at most 20): 16:9 from the middle of the recording, scaled to 1600x900 (lanczos), 60 fps,
  x264 (crf 14) in yuv420p.
- **CUT-021** With the game's sound recorded, the clips are `.mov` with the sound as 16-bit PCM, cut at the
  same moments: the sound file's start is moved by the difference of the two wall clocks (see REC-003), and padded
  with silence where it ended before the picture.
- **CUT-022** `clips/clips.json` lists the recording, fps, size, whether there is sound, and per clip its list
  entry with `file`, `frames`, `seconds`, `first_frame` and `last_frame` (a clip with no entry is `clip`).
- **CUT-023** `clips/_sheet.jpg`, the contact sheet: a row per clip with its number, file, length, subject,
  light and color, and its frames at 3%, 50% and 97% of it, 320x180 each.
- **CUT-024** `fs25_video.py cut <recording> [--trim N]` cuts a recording made before (every clip list counts) and
  makes the contact sheet; it fails (exit 1) when it finds no clip. `fs25_video.py sheet <clips>` makes only the
  sheet.
