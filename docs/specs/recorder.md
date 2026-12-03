# The recorder (REC)
`tools/vs_record.py` records the game window and the game's sound while the runner films, or while the player
films by hand (`fs25_video.py record`, `tools\record.cmd`).

## Picture
- **REC-001** The game window is captured with ffmpeg's `gfxcapture` (Windows Graphics Capture: it works while
  other windows cover the game) of `FarmingSimulator2025Game.exe`, at most 60 fps, without the mouse cursor, each
  frame stamped with the wall clock (`setpts=RTCTIME`, `-copyts`), into `master.mkv`.
- **REC-002** The master is HEVC on the graphics card at a constant quality of 17 (NVIDIA: hevc_nvenc, AMD:
  hevc_amf), else x264 ultrafast at crf 14 (17 - 3, never below 10) on the processor; a keyframe every 120 frames.
- **REC-003** The game's sound is recorded from the speakers (WASAPI loopback) into `game.wav`, 48 kHz, 2
  channels, 16 bits, with the wall clock time of its first sample (the time the first chunk came, less the
  chunk's length).
- **REC-007** Without the `soundcard` package the recording goes on without sound and says
  `! no game sound: pip install --user soundcard`.
- **REC-004** Stopping sends `q` to ffmpeg (killed after 30 s) and writes `recording.json`: the video, encoder,
  fps, started and stopped times, the video's first timestamp, size and length, the sound file, its start and
  length, and any sound or ffmpeg trouble.
- **REC-005** `fs25_video.py record [--seconds s] [--no-audio]` records the running game (it stops when the game
  isn't running) until Enter (or for that many seconds), then cuts the clips into
  `<VS_VIDEOS>/<time>_manual/clips` and makes the contact sheet.
- **REC-006** That the capture shows the game window and its sound lines up in the real game. [manual]
