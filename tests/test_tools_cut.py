"""The cutter (CUT): the cards' thresholds, the clip lists, and what cut() asks ffmpeg for (ffmpeg stubbed: no
ffmpeg needed). The real cut of a made-up recording is in test_pipeline.py.

    python tests/test_tools_cut.py
"""
import json, os, shutil, sys, tempfile, time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, done, TOOLS  # noqa: E402
sys.path.insert(0, TOOLS)
import vs_cut, fs25_video  # noqa: E402

W, H = vs_cut.SW, vs_cut.SH


def frame(top, code=1, top_share=1.0, cell=None):
    """a 32x18 frame: rows 1.. of the top 70% in `top` (top_share of them), the bottom cells for `code`"""
    px = [[(90, 120, 60)] * W for _ in range(H)]
    rows = list(range(1, int(H * 0.7)))
    want = int(round(top_share * len(rows) * W))
    k = 0
    for y in rows:
        for x in range(W):
            if k < want:
                px[y][x] = top
            k += 1
    for y in range(int(H * 0.75), H):
        for x in range(W):
            bit = (code >> (7 - x // (W // 8))) & 1
            px[y][x] = (255, 255, 255) if bit else (0, 0, 0)
    if cell is not None:          # cell 0 half light, half dark
        for y in range(int(H * 0.8), H - 1):
            for x in range(1, W // 8 - 1):
                px[y][x] = (255, 255, 255) if x % 2 else (0, 0, 0)
    return bytes(c for row in px for p in row for c in p)


MAG, CYAN = (255, 0, 255), (0, 255, 255)
check(vs_cut.classify(frame(MAG, 3, 0.81)) == ("start", 3) and vs_cut.classify(frame(MAG, 3, 0.78)) == (None, None)
      and vs_cut.classify(frame(CYAN, 3, 0.81)) == ("end", 3), "CUT-001 START/END when at least 80% of the top is the card's color")
check(vs_cut.classify(frame((171, 89, 171), 5)) == ("start", 5) and vs_cut.classify(frame((170, 80, 200), 5)) == (None, None)
      and vs_cut.classify(frame((89, 171, 171), 5)) == ("end", 5) and vs_cut.classify(frame((60, 200, 90), 5)) == (None, None),
      "CUT-001 magenta: red and blue over 170, green under 90; cyan the other way round")
check(vs_cut.classify(frame(MAG, 0)) == (None, None), "CUT-002 the number 0 is no card")
check(vs_cut.classify(frame(MAG, 0b10000001, cell=True)) == (None, None), "CUT-002 a cell half light, half dark: no card")
gray = bytearray(frame(MAG, 0b01000000))
for y in range(int(H * 0.8), H - 1):
    for x in range(1, W // 8 - 1):
        i = (y * W + x) * 3
        gray[i:i + 3] = bytes([150, 150, 150])
check(vs_cut.classify(bytes(gray)) == (None, None), "CUT-002 a cell neither light (185+) nor dark (70-): no card")
runs = vs_cut.runs([(0, "start", 1), (1, "start", 1), (2, None, None), (3, "start", 1), (4, "end", 1), (5, "end", 2)])
check(runs == [("start", 1, 0, 1), ("start", 1, 3, 3), ("end", 1, 4, 4), ("end", 2, 5, 5)], f"CUT-003 runs, a gap splits them ({runs})")
short = vs_cut.find_clips([("start", 1, 0, 9), ("end", 1, 26, 30)])      # frames 10..25: 16, less 2+2 = 12
shorter = vs_cut.find_clips([("start", 1, 0, 9), ("end", 1, 25, 30)])
check(short == [(1, 12, 23)] and shorter == [], "CUT-004 at least 12 frames after the trim")
other = vs_cut.find_clips([("start", 1, 0, 9), ("start", 2, 50, 59), ("end", 2, 200, 210), ("end", 1, 300, 310)])
check(other == [(2, 62, 197)], f"CUT-004 a START of another number before the END: the first is no clip ({other})")
check(vs_cut.find_clips([("start", 4, 0, 9), ("end", 4, 100, 110)], trim=0) == [(4, 10, 99)], "CUT-004 the trim is 2 by default, 0 here")

# ---------------------------------------------------------------- the clip lists
tmp = tempfile.mkdtemp(prefix="vs_cut_")
studio = os.path.join(tmp, "studio")


def clip_list(folder, stamp, clips, mtime, **root):
    d = os.path.join(studio, folder)
    os.makedirs(d, exist_ok=True)
    r = ET.Element("clips", **root)
    for c in clips:
        ET.SubElement(r, "clip", c)
    p = os.path.join(d, f"_clips_{stamp}.xml")
    ET.ElementTree(r).write(p)
    os.utime(p, (mtime, mtime))
    return p


now = time.time()
pa = clip_list("FS25_A", "1", [{"n": "1", "code": "1", "shot": "orbit", "duration": "6.000", "hour": "18.50", "fov": "40.0",
                                "blocked": "2", "hud": "false", "colorIndex": "1", "colorCount": "3"}], now - 100,
               mod="FS25_A", what="A", map="M", version="1.0")
pb = clip_list("FS25_B", "2", [{"n": "2", "code": "2", "shot": "ui", "hud": "true"}], now - 50, mod="FS25_B")
clip_list("FS25_C", "3", [{"n": "3", "code": "3", "shot": "static"}], now - 1000)
clip_list("FS25_D", "4", [{"n": "4", "code": "4", "shot": "drone"}], now + 1000)
got = vs_cut.read_manifests(since=now - 200, studio=studio, until=now)
c0 = got[0]
check([c["shot"] for c in got] == ["orbit", "ui"] and c0["duration"] == 6.0 and c0["hour"] == 18.5 and c0["fov"] == 40.0
      and c0["n"] == 1 and c0["code"] == 1 and c0["blocked"] == 2 and c0["colorIndex"] == 1 and c0["hud"] is False
      and got[1]["hud"] is True and c0["run"] == {"mod": "FS25_A", "what": "A", "map": "M", "version": "1.0", "list": pa},
      f"CUT-010 the lists written in the window, oldest first; numbers, hud, the run ({[c['shot'] for c in got]})")
m = vs_cut.match([(1, 0, 10), (1, 20, 30), (9, 40, 50)], [{"code": 1, "shot": "a"}, {"code": 1, "shot": "b"}])
check([x[3]["shot"] if x[3] else None for x in m] == ["a", "b", None], "CUT-011 each entry used once; no entry: None")

# ---------------------------------------------------------------- cutting (ffmpeg stubbed)
calls = []
rec = os.path.join(tmp, "rec")
os.makedirs(rec)
json.dump({"video": "master.mkv", "audio": "game.wav", "video_start": 1000.5, "audio_start": 1000.0, "started": now - 60,
           "stopped": now - 10}, open(os.path.join(rec, "recording.json"), "w"))
open(os.path.join(rec, "game.wav"), "w").close()
frames = [(i, None, None) for i in range(5)] + [(5 + i, "start", 1) for i in range(10)] + [(15 + i, None, None) for i in range(100)] \
    + [(115 + i, "end", 1) for i in range(5)] + [(120 + i, "start", 2) for i in range(10)] + [(130 + i, None, None) for i in range(60)] \
    + [(190 + i, "end", 2) for i in range(5)]
seen = {}
vs_cut.read_frames = lambda video, fps=60: iter(frames)
vs_cut.ffmpeg = lambda args, **kw: calls.append(list(args))
vs_cut.probe = lambda path: {"width": 1920, "height": 1200, "duration": 3.0, "fps": 60}
orig_read = vs_cut.read_manifests


def fake_read(since=0, studio=None, until=None):
    seen["window"] = (since, until)
    return [{"code": 1, "shot": "orbit", "what": "Tiger"}, {"code": 2, "shot": "colors", "color": "Deep Red / 2", "what": "Tiger"}]


vs_cut.read_manifests = fake_read
out = vs_cut.cut(rec, echo=lambda *a: None)
args = calls[0]
fc = args[args.index("-filter_complex") + 1]
check([c["file"] for c in out] == ["01_orbit.mov", "02_colors_DeepRed2.mov"], f"CUT-020 CUT-021 the clips' names ({[c['file'] for c in out]})")
check("[v0]trim=start_frame=17:end_frame=113" in fc and "crop=1920:1080:0:60,scale=1600:900:flags=lanczos,setsar=1" in fc
      and "[0:v]fps=60,split=2" in fc and args.count("libx264") == 2 and args[args.index("-crf") + 1] == "14"
      and "yuv420p" in args and args[args.index("-r") + 1] == "60",
      "CUT-020 16:9 from the middle, 1600x900 lanczos, 60 fps, x264 crf 14, yuv420p")
check("[1:a]apad,asplit=2" in fc and "[a0]atrim=start=0.7833:end=2.3833" in fc and "pcm_s16le" in args
      and args[-1].endswith("02_colors_DeepRed2.mov"),
      f"CUT-021 the sound cut at the same moments, moved by the clocks' difference (0.5 s), padded, PCM in .mov")
cj = json.load(open(os.path.join(rec, "clips", "clips.json")))
c0 = cj["clips"][0]
check(cj["fps"] == 60 and cj["size"] == [1600, 900] and cj["audio"] is True and cj["recording"] == os.path.abspath(rec)
      and c0["file"] == "01_orbit.mov" and c0["frames"] == 96 and abs(c0["seconds"] - 96 / 60) < 1e-9
      and c0["first_frame"] == 17 and c0["last_frame"] == 112 and c0["what"] == "Tiger",
      f"CUT-022 clips.json ({c0})")
check(seen["window"] == (now - 60 - 5, now - 10 + 30), "CUT-010 the lists from 5 s before the start to 30 s after the stop")
os.remove(os.path.join(rec, "game.wav"))
calls.clear()
vs_cut.read_manifests = lambda since=0, studio=None, until=None: [{"code": 2, "shot": "ui"}]
out = vs_cut.cut(rec, echo=lambda *a: None)
check([c["file"] for c in out] == ["01_clip.mp4", "02_ui.mp4"] and "-map" in calls[0] and "pcm_s16le" not in calls[0]
      and out[0]["shot"] == "clip", "CUT-020 CUT-022 no sound: .mp4; a clip with no list entry is 'clip'")

# the contact sheet
from PIL import Image  # noqa: E402


def grab(args, **kw):
    calls.append(list(args))
    Image.new("RGB", (320, 180), (200, 100, 50)).save(args[-1])


vs_cut.ffmpeg = grab
calls.clear()
sheet = vs_cut.contact_sheet(os.path.join(rec, "clips"))
im = Image.open(sheet)
times = [float(a[a.index("-ss") + 1]) for a in calls]
secs = [c["seconds"] for c in json.load(open(os.path.join(rec, "clips", "clips.json")))["clips"]]
check(os.path.basename(sheet) == "_sheet.jpg" and im.size == (3 * 320 + 4 * 8, 2 * (180 + 26 + 8) + 8)
      and all(abs(t - max(0, s * f - 0.02)) < 1e-3 for t, (s, f) in zip(times, [(s, f) for s in secs for f in (0.03, 0.5, 0.97)]))
      and all("scale=320:180" in a for a in calls), f"CUT-023 the contact sheet: a row per clip, frames at 3/50/97%, 320x180 ({im.size})")

# the commands
got = {}
vs_cut.cut = lambda recording, trim=2, since=None, **kw: got.update(rec=recording, trim=trim, since=since) or [{"file": "x"}]
vs_cut.contact_sheet = lambda d: got.setdefault("sheet", d)
rc = fs25_video.main(["cut", rec, "--trim", "3"])
check(rc == 0 and got == {"rec": rec, "trim": 3, "since": 0, "sheet": os.path.join(rec, "clips")},
      f"CUT-024 cut <recording> --trim 3: every clip list (since 0), then the sheet ({got})")
vs_cut.cut = lambda *a, **k: []
check(fs25_video.main(["cut", rec]) == 1, "CUT-024 no clip found: exit 1")
got.clear()
check(fs25_video.main(["sheet", "x"]) == 0 and got == {"sheet": "x"}, "CUT-024 sheet <clips> only makes the sheet")

shutil.rmtree(tmp, ignore_errors=True)
done()
