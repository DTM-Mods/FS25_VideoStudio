"""A video per mod and batches (PLAN), the step window (PROMPT), the recorder (REC), trailers and the tools zip
(XTRA). No game, no ffmpeg: they are stubbed.

    python tests/test_tools_misc.py
"""
import glob, io, json, os, re, shutil, subprocess, sys, tempfile, time, types, zipfile
from contextlib import redirect_stdout

TMP = tempfile.mkdtemp(prefix="vs_misc_")
os.environ["FS25_DOCS"] = os.path.join(TMP, "docs")
os.environ["VS_VIDEOS"] = os.path.join(TMP, "videos")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, done, TOOLS, ROOT, Mod, lua_list  # noqa: E402
sys.path.insert(0, TOOLS)
import vs_common, vs_cut, vs_edit, vs_prompt, vs_record, fs25_video, make_trailer, build_tools_zip  # noqa: E402

VIDEOS = os.environ["VS_VIDEOS"]

# ---------------------------------------------------------------- the plan files
mod = Mod()
COMMANDS = {c[1] for c in lua_list(mod.VS.COMMANDS)} | {"wait", "quit"}
SHOTS = set(lua_list(mod.VS.SHOT_ORDER))
bad = []
plans = sorted(glob.glob(os.path.join(ROOT, "videos", "*.json")))
for f in plans:
    p = json.load(open(f, encoding="utf-8"))
    name = os.path.basename(f)[:-5]
    if p.get("mod", name) != name or not name.startswith("FS25_"):
        bad.append(f"{name}: mod {p.get('mod')}")
    if "plan" in p and p["plan"] not in fs25_video.PLANS:
        bad.append(f"{name}: plan {p['plan']}")
    for st in p.get("steps", []):
        w = st.split()
        if w[0] not in COMMANDS or (w[0] == "vsShot" and w[1] not in SHOTS):
            bad.append(f"{name}: {st}")
check(len(plans) > 20 and not bad, f"PLAN-002 every plan in videos/ names its mod, known commands, shots and plans ({bad})")
check(fs25_video.load_mod_plan("fs25_f1toggle")["mod"] == "FS25_F1Toggle" and fs25_video.load_mod_plan("Tiger6S")["mod"] == "FS25_RopaTiger6S_ProEdition",
      "PLAN-001 a plan by its name (any case) or part of it")
own = os.path.join(TMP, "plans")
os.makedirs(own)
json.dump({"save": 4, "steps": ["vsShot orbit"]}, open(os.path.join(own, "FS25_Nameless.json"), "w"))
fs25_video.MOD_PLANS = own
try:
    fs25_video.load_mod_plan("zebra")
    msg = ""
except SystemExit as e:
    msg = str(e)
check(fs25_video.load_mod_plan("nameless")["mod"] == "FS25_Nameless" and msg == f"No plan for zebra in {own} (fs25_video.py mods lists them)",
      "PLAN-001 a plan without mod takes its file name; none found: stops")
st = fs25_video.mod_steps({"mod": "FS25_X", "target": "Tiger", "light": "morning", "fov": 30})
st2 = fs25_video.mod_steps({"mod": "FS25_X", "steps": ["vsEnter", "vsLight golden", "vsShot pov dur=5 hand=1"], "folder": "Other"})
st3 = fs25_video.mod_steps({"mod": "FS25_X", "steps": ["vsEnter", "vsShot pov"], "move": "tree"})
check(st == ["vsTarget Tiger", "vsEnter", "vsFov 30", "vsFolder FS25_X", "vsLight morning", "vsMove", "vsShowcase", "vsShot colors",
             "vsLight off", "vsMove back", "quit"]
      and st2 == ["vsEnter", "vsFolder Other", "vsLight golden", "vsShot pov dur=5 hand=FS25_X"]
      and st3 == ["vsEnter", "vsFolder FS25_X", "vsMove tree", "vsShot pov", "vsMove back"],
      f"PLAN-003 the plan's steps: target, light, fov, folder, the move only for vehicle plans by default, hand=1 ({st})")
complete = os.path.join(VIDEOS, "complete")
os.makedirs(os.path.join(complete, "Done"))
open(os.path.join(complete, "Done", "FS25_Nameless.mp4"), "w").close()
json.dump({"mod": "FS25_Other", "kind": "script", "save": 5}, open(os.path.join(own, "FS25_Other.json"), "w"))
with redirect_stdout(io.StringIO()) as o:
    fs25_video.main(["mods"])
lines = o.getvalue().splitlines()
check(lines[0].startswith("FS25_Nameless") and "made: complete" in lines[0] and lines[1].startswith("FS25_Other")
      and "script" in lines[1] and "save  5" in lines[1] and lines[1].endswith("not made yet"), f"PLAN-004 mods lists every plan ({lines})")

# ---------------------------------------------------------------- on top of the storyboard
def board(*clips, **kw):
    sb = {"sections": [{"clip": c} for c in clips], "thumbnail": {"clip": clips[0], "at": 0.85, "text": "T"}, "hook": {"clip": clips[0]}}
    sb.update(kw)
    return sb


sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov"), {"title": "New", "kicker": "K", "line": "L", "style": "clean",
                                                                         "grade": "warm", "bars": 2, "music": "none", "music_seed": 4,
                                                                         "game_audio": 0, "hook": None, "url": "u", "description": "d",
                                                                         "thumbnail": {"text": "Words", "accent": "W"}})
check(sb["title"] == "New" and sb["kicker"] == "K" and sb["line"] == "L" and sb["style"] == "clean" and sb["grade"] == "warm"
      and sb["bars"] == 2 and sb["music"] == "none" and sb["music_seed"] == 4 and sb["game_audio"] == 0 and sb["hook"] is None
      and sb["url"] == "u" and sb["description"] == "d" and sb["thumbnail"]["text"] == "Words" and sb["thumbnail"]["accent"] == "W"
      and sb["thumbnail"]["clip"] == "01_pushin.mov", "PLAN-010 the plan's words and choices replace the storyboard's")
sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov", "03_rear.mov", "04_drone.mov"), {"drop": ["rear"], "order": ["drone", "pushin"]})
check([s["clip"] for s in sb["sections"]] == ["04_drone.mov", "01_pushin.mov", "02_orbit.mov"], "PLAN-011 drop and order")
sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov"), {"steps": ["vsShot ui"]})
check([s["clip"] for s in sb["sections"]] == ["01_pushin.mov", "02_orbit.mov"], "PLAN-011 none of the shots its steps film: all kept")
sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov"), {"steps": ["vsShowcase", "vsShot ui"]})
check(len(sb["sections"]) == 2, "PLAN-011 a showcase among the steps: every shot kept")
sb = fs25_video.apply_mod_plan(board("01_ui.mov", "02_ui.mov", "03_orbit.mov"),
                               {"sections": {"ui#2": {"caption": {"heading": "Second"}}, "ui": {"caption": {"heading": "Any"}},
                                             "orbit": {"chapter": "Round"}}})
check([s.get("caption", {}).get("heading") for s in sb["sections"]] == ["Any", "Second", None] and sb["sections"][2]["chapter"] == "Round",
      "PLAN-012 sections by <shot>#<n>, else by <shot>")
sb = fs25_video.apply_mod_plan(board("01_a_x.mov", "02_b.mov", "03_c.mov", hook=None), {"sections": {"b": {"end_card": True}}})
check(sb["sections"][0].get("title") and sb["sections"][1].get("end_card") and not sb["sections"][2].get("end_card"),
      "PLAN-013 the title on the first; the end card stays where a section has it")
sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov", thumbnail={"clip": "09_gone.mov"}), {"thumbnail": {"at": 0.3}})
check(sb["thumbnail"]["clip"] == "01_pushin.mov" and sb["thumbnail"]["at"] == 0.3 and sb["hook"] == {"clip": "01_pushin.mov"},
      "PLAN-014 the storyboard's pick gone: the first section, at the plan's at")
sb = fs25_video.apply_mod_plan(board("01_pushin.mov", "02_orbit.mov", hook={"clip": "03_x.mov"}), {"drop": ["x"]})
check(sb["hook"] is None and sb["thumbnail"]["at"] == 0.85, "PLAN-014 a hook whose clip was left out goes; a pick still in the video stays")

clips_dir = os.path.join(TMP, "handclips")
os.makedirs(clips_dir)
json.dump({"clips": [{"file": "01_ui.mov", "seconds": 60.0}]}, open(os.path.join(clips_dir, "clips.json"), "w"))
sb = board("01_ui.mov", clip_dir=clips_dir, hook={"clip": "01_ui.mov"})
sb = fs25_video.apply_mod_plan(sb, {"cuts": [{"from": 4, "to": 13, "caption": {"heading": "A"}, "keys": [{"keys": ["F1"]}], "chapter": "How",
                                              "zoom": [0, 0, 0.5]},
                                             {"from": 50, "to": 70, "caption": {"heading": "B"}, "speed": 2}, {"from": 58}],
                                    "thumbnail": {"second": 45}})
secs = sb["sections"]
check([[round(t, 6) for t in s["trim"]] for s in secs] == [[4.0, 47.0], [50.0, 0.3], [58.0, 0.3]] and secs[0]["keys"] == [{"keys": ["F1"]}]
      and secs[0]["chapter"] == "How" and secs[0]["zoom"] == [0, 0, 0.5] and secs[1]["speed"] == 2 and secs[0]["speed"] == 1.0
      and secs[0]["title"] and secs[-1]["end_card"] and sb["hook"] is None and sb["thumbnail"]["clip"] == "01_ui.mov"
      and sb["thumbnail"]["at"] == 0.75, f"PLAN-015 cuts of one long clip ({[s['trim'] for s in secs]})")
hc = fs25_video.hand_cuts({"hand": [{"at": 10, "do": "x", "caption": {"heading": "A"}, "skip": 1.5}, {"at": 20, "do": "y"}]})
check(hc == [{"from": 11.5, "to": 19.8, "caption": {"heading": "A"}}], f"PLAN-016 skip moves the start ({hc})")

# ---------------------------------------------------------------- batches
for name, save, extra in (("FS25_A", 5, ["FS25_Z"]), ("FS25_B", 5, ["FS25_Y", "FS25_Z"]), ("FS25_C", 6, None), ("FS25_D", 5, None)):
    p = {"mod": name, "save": save, "steps": ["vsShot ui dur=5"]}
    if extra:
        p["with_mods"] = extra
    if name == "FS25_D":
        p["skip"] = True
    json.dump(p, open(os.path.join(own, name + ".json"), "w"))
got = {}
fs25_video.run = lambda save, steps, **kw: got.update(save=save, steps=steps, **kw) or 0
try:
    fs25_video.batch(["FS25_A", "FS25_C"], dry_run=True)
    msg = ""
except SystemExit as e:
    msg = str(e)
with redirect_stdout(io.StringIO()):
    fs25_video.batch(["FS25_A", "FS25_B"], dry_run=True)
check(msg == "These plans use different savegames ([5, 6]): one batch per savegame" and got["save"] == 5
      and got["extra_mods"] == ["FS25_Y", "FS25_Z"] and got["steps"].count("vsMenu close") == 1 and got["dry_run"] is True,
      "PLAN-020 one savegame per batch; every mod's with_mods on; the steps joined with a menu closed between")
open(os.path.join(complete, "FS25_A.mp4"), "w").close()
json.dump({"mod": "FS25_C", "save": 5, "steps": ["vsShot ui dur=5"]}, open(os.path.join(own, "FS25_C.json"), "w"))
with redirect_stdout(io.StringIO()):
    fs25_video.batch(["todo"], dry_run=True)
check([s.split()[1] for s in got["steps"] if s.startswith("vsFolder")] == ["FS25_B", "FS25_C", "FS25_Other"],
      f"PLAN-020 todo: every plan not skipped without a video ({[s for s in got['steps'] if s.startswith('vsFolder')]})")
with redirect_stdout(io.StringIO()):
    fs25_video.batch(["FS25_A", "FS25_B"])
src = os.path.join(TMP, "batchclips")
os.makedirs(src)
lists = {m: os.path.join("x", "FS25_VideoStudio", m, "_clips_1.xml") for m in ("FS25_A", "FS25_B")}
json.dump({"fps": 60, "clips": [{"file": "01_ui.mov", "run": {"list": lists["FS25_A"]}}]}, open(os.path.join(src, "clips.json"), "w"))
open(os.path.join(src, "01_ui.mov"), "w").close()
json.dump({"FS25_A": [1.5, 9.0], "FS25_B": [2.0]}, open(os.path.join(src, fs25_video.HAND_TIMES), "w"))
made = []


def make(d, repo=None, plan=None, **kw):
    made.append(plan["mod"])
    if plan["mod"] == "FS25_A":
        raise RuntimeError("bad clip")
    return 0


fs25_video.make_video = make
with redirect_stdout(io.StringIO()) as o:
    rc = got["on_clips"](src, "20261120_1200")
a_dir = os.path.join(VIDEOS, "20261120_1200_FS25_A", "clips")
check(rc == 1 and json.load(open(os.path.join(a_dir, fs25_video.HAND_TIMES))) == {"FS25_A": [1.5, 9.0]}
      and os.path.isfile(os.path.join(a_dir, "01_ui.mov")) and "! No clips for: FS25_B" in o.getvalue()
      and "! FS25_A: bad clip" in o.getvalue() and made == ["FS25_A"],
      "PLAN-021 each mod's clips and its hand times in its folder; a mod with none named; a failing video doesn't stop the run")
json.dump({"fps": 60, "clips": [{"file": "01_ui.mov", "run": {"list": lists["FS25_A"]}}, {"file": "02_ui.mov", "run": {"list": lists["FS25_B"]}}]},
          open(os.path.join(src, "clips.json"), "w"))
open(os.path.join(src, "01_ui.mov"), "w").close()
open(os.path.join(src, "02_ui.mov"), "w").close()
made.clear()
with redirect_stdout(io.StringIO()) as o:
    rc = got["on_clips"](src, "20261120_1300")
check(made == ["FS25_A", "FS25_B"] and rc == 1, "PLAN-021 every mod's video is made, even after one fails")

for st, mtime in (("20261101_0000", 100), ("20261102_0000", 200)):
    v = os.path.join(VIDEOS, f"{st}_FS25_B", "video")
    os.makedirs(v)
    for f in ("b_1600x900.mp4", "thumbnail.jpg", "description.txt"):
        open(os.path.join(v, f), "w").write(st)
    os.utime(os.path.join(v, "b_1600x900.mp4"), (mtime, mtime))
open(os.path.join(complete, "FS25_B.mp4"), "w").write("old")
moved = fs25_video.complete(["FS25_B", "FS25_None"], echo=lambda *a: None)
check(moved == ["FS25_B"] and open(os.path.join(complete, "FS25_B.mp4")).read() == "20261102_0000"
      and open(os.path.join(complete, "FS25_B_thumbnail.jpg")).read() == "20261102_0000"
      and os.path.isfile(os.path.join(complete, "FS25_B_description.txt")), "PLAN-022 complete: the newest video, thumbnail and description")
check(fs25_video.video_done("FS25_B") == os.path.join(complete, "FS25_B.mp4") and fs25_video.video_done("FS25_Nameless").endswith(os.path.join("Done", "FS25_Nameless.mp4"))
      and fs25_video.video_done("FS25_None") is None and fs25_video.video_done("FS25_A") is not None,
      "PLAN-022 a video counts as made in complete/, a folder in it, or a run folder")

# ---------------------------------------------------------------- the step window
pf = os.path.join(TMP, "prompt.json")
writes = []
real_replace = vs_prompt.os.replace
vs_prompt.os.replace = lambda a, b: writes.append(b) or real_replace(a, b)
d = vs_prompt.Director(path=pf, window=False, clock=lambda: 50.0)
d.say("wait", "A", "B")
d.say("wait", "A", "B")
data = json.load(open(pf))
check(len(writes) == 1 and data == {"state": "wait", "title": "A", "detail": "B", "until": None, "next": None, "pid": os.getpid(), "bar": None}
      and not os.path.exists(pf + ".tmp"), "PROMPT-001 the whole file, written only when something changed")
vs_prompt.os.replace = real_replace
says = {s: vs_prompt.step_says("1/9 " + s) for s in ("vsShot colors", "vsShot orbit", "vsShot ui dur=3", "vsShot arc", "vsMove back",
                                                    "vsLight off", "vsLight golden", "vsSpawn x", "quit", "vsBogus")}
check(says == {"vsShot colors": "Filming every color", "vsShot orbit": "Filming a slow circle round it", "vsShot ui dur=3": "Filming the screen",
               "vsShot arc": "Filming a camera move", "vsMove back": "Putting the machine back where it was",
               "vsLight off": "Putting the time of day back", "vsLight golden": "Setting the light and the time of day",
               "vsSpawn x": "Loading the machine from the shop (not saved)", "quit": "Closing the game", "vsBogus": ""}
      and vs_prompt.step_text("5/12 vsShot orbit dur=8 deg=90") == "Step 5 of 12: vsShot orbit", f"PROMPT-002 the step in plain words ({says})")
w = types.SimpleNamespace(step="2/3 vsBogus thing", clips=[], keys=[])
d.tick(w)
check(json.load(open(pf))["title"] == "Filming: hands off" and "Step 2 of 3: vsBogus thing" in json.load(open(pf))["detail"],
      "PROMPT-002 a step it has no words for: Filming: hands off")
d2 = vs_prompt.Director(path=pf, window=False, clock=lambda: 50.0, steps=["vsShot orbit", "quit"])
d2.tick(types.SimpleNamespace(step="1/2 vsShot orbit", clips=[], keys=[]))
d2.close("Done filming", "Yours.")
data = json.load(open(pf))
check(data["state"] == "exit" and data["after"] == 8 and data["bar"]["frac"] == 1.0 and data["bar"]["left"] == 0,
      "PROMPT-003 close: done, then the window goes 8 s later; the bar full")
ss = vs_prompt.step_seconds
check([ss(x) for x in ("vsShowcase", "vsShowcase quick", "vsShowcase building", "vsShowcase work", "vsShot orbit dur=8", "vsShot orbit",
                       "vsShot colors", "vsShot colors dur=2", "wait 3", "wait", "vsLight golden", "vsMove", "vsEnter", "vsPower", "quit", "vsFov 30")]
      == [95, 50, 80, 60, 11.0, 12, 70, 5.0, 3.0, 1, 4, 6, 2, 4, 1, 1.5], "PROMPT-004 what each step weighs")
pr = vs_prompt.Progress(["vsFolder FS25_A", "vsShot orbit dur=7"], {"FS25_A": "Mod A"}, clock=lambda: 0)
b = pr.at("2/2 vsShot orbit dur=7")
check(b["label"] == "Mod A" and b["left"] == round(pr.total - 1.5) and pr.at(None) == {"frac": 0.0, "label": "Starting", "left": pr.total},
      f"PROMPT-004 one mod: its title; the time left ({b})")

# ---------------------------------------------------------------- the recorder
vs_record.ffmpeg_exe = lambda name="ffmpeg": name
cmd = vs_record.capture_command("m.mkv", "nvenc")
fc = cmd[cmd.index("-filter_complex") + 1]
check(fc == r"gfxcapture=window_exe=(?i)FarmingSimulator2025Game\.exe:max_framerate=60:capture_cursor=0,setpts=RTCTIME/1000000/TB"
      and "-copyts" in cmd and cmd[-1] == "m.mkv", "REC-001 the game window, 60 fps, no cursor, wall clock stamps")
nv, amf, x = vs_record.encoder_args("nvenc"), vs_record.encoder_args("amf"), vs_record.encoder_args("x264")
check(nv[1][:2] == ["-c:v", "hevc_nvenc"] and nv[1][nv[1].index("-qp") + 1] == "17" and nv[1][nv[1].index("-g") + 1] == "120"
      and amf[1][:2] == ["-c:v", "hevc_amf"] and amf[1][amf[1].index("-qp_i") + 1] == "17" and amf[1][amf[1].index("-g") + 1] == "120"
      and x[0] == ",hwdownload,format=bgra" and x[1][x[1].index("-crf") + 1] == "14" and x[1][x[1].index("-preset") + 1] == "ultrafast"
      and vs_record.encoder_args("x264", qp=12)[1][3 + 2] == "10", "REC-002 HEVC on NVIDIA and AMD at 17, x264 crf 14 (never below 10)")
encs = []
for vendor in ("nvidia", "amd", "other", ""):
    vs_record.gpu_vendor = lambda v=vendor: v
    encs.append(vs_record.Recorder(os.path.join(TMP, "r"), audio=False).encoder)
check(encs == ["nvenc", "amf", "x264", "x264"], "REC-002 the graphics card picks the encoder")


class Proc:
    def __init__(self):
        self.stdin, self.stderr, self.done = io.BytesIO(), io.BytesIO(b"some warning"), None

    def poll(self):
        return self.done

    def wait(self, timeout=None):
        self.done = 0


rd = os.path.join(TMP, "rec1")
r = vs_record.Recorder(rd, audio=False)
r.proc, r.started_at = Proc(), 1000.0
open(r.video, "wb").write(b"x")
vs_record.probe = lambda p: {"duration": 1795230060.0, "start": 1795230000.0, "width": 1600, "height": 900}
meta = r.stop()
check(r.proc.stdin.getvalue() == b"q" and meta["video"] == "master.mkv" and meta["encoder"] == "x264" and meta["fps"] == 60
      and meta["started"] == 1000.0 and meta["video_start"] == 1795230000.0 and meta["seconds"] == 60.0 and meta["width"] == 1600
      and meta["ffmpeg"] == "some warning" and json.load(open(os.path.join(rd, "recording.json"))) == meta,
      f"REC-004 stop: q to ffmpeg, recording.json with the times, size and length ({meta})")
r2 = vs_record.Recorder(os.path.join(TMP, "rec2"), audio=True)
r2.audio.start_time, r2.audio.frames, r2.audio.error = 1795229999.5, 48000 * 3, None
open(r2.audio.path, "wb").close()
r2.proc = Proc()
r2.audio.stop = lambda: None
meta2 = r2.stop()
check(meta2["audio"] == "game.wav" and meta2["audio_start"] == 1795229999.5 and meta2["audio_seconds"] == 3.0, "REC-004 the sound's start and length")
said = []
saved_sc = sys.modules.get("soundcard")
sys.modules["soundcard"] = None            # as if it isn't installed: the import fails
r3 = vs_record.Recorder(os.path.join(TMP, "rec3"), audio=True, echo=said.append)
started = []
vs_record.subprocess = types.SimpleNamespace(Popen=lambda cmd, **kw: started.append(cmd) or Proc(), PIPE=-1, DEVNULL=-3)
vs_record.time = types.SimpleNamespace(time=time.time, sleep=lambda s: None)
r3.start()
if saved_sc is None:
    del sys.modules["soundcard"]
else:
    sys.modules["soundcard"] = saved_sc
check(said[0] == "! no game sound: pip install --user soundcard" and r3.audio is None and started
      and said[1].startswith("Recording the game window (x264) to "), f"REC-007 no soundcard: recorded without sound, and it says so ({said})")

# the game's sound, through a stand-in for the soundcard package: the default speakers' loopback
import numpy as np  # noqa: E402
asked = []
ar = vs_record.AudioRecorder(os.path.join(TMP, "game.wav"))


class FakeLoopback:
    chunks = 0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def record(self, numframes):
        FakeLoopback.chunks += 1
        if FakeLoopback.chunks >= 3:
            ar._stop.set()
        return np.full((numframes, 2), 0.5)


fake_sc = types.SimpleNamespace(
    default_speaker=lambda: types.SimpleNamespace(name="Speakers (Game)"),
    get_microphone=lambda id, include_loopback: asked.append(("mic", id, include_loopback)) or types.SimpleNamespace(
        recorder=lambda samplerate, channels: asked.append(("rec", samplerate, channels)) or FakeLoopback()))
saved_sc, saved_time = sys.modules.get("soundcard"), vs_record.time
sys.modules["soundcard"] = fake_sc
vs_record.time = types.SimpleNamespace(time=lambda: 5000.0, sleep=lambda s: None)
try:
    ar._run()
finally:
    vs_record.time = saved_time
    if saved_sc is None:
        del sys.modules["soundcard"]
    else:
        sys.modules["soundcard"] = saved_sc
import wave  # noqa: E402
with wave.open(ar.path, "rb") as wf:
    wav = (wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes())
check(asked == [("mic", "Speakers (Game)", True), ("rec", 48000, 2)] and wav == (48000, 2, 2, 3 * 1200)
      and ar.frames == 3600 and ar.error is None and abs(ar.start_time - (5000.0 - 1200 / 48000)) < 1e-9,
      f"REC-003 the speakers' loopback into game.wav, 48 kHz, 2 channels, 16 bits; the first sample's wall clock ({wav}, {ar.start_time})")
seen = {}


class FakeRec:
    def __init__(self, folder, audio=True):
        seen["folder"], seen["audio"] = folder, audio

    def start(self):
        seen["started"] = True

    def stop(self):
        return {"seconds": 5}


vs_record.Recorder = FakeRec
vs_game = fs25_video.game
vs_game.game_running = lambda: False
try:
    fs25_video.record(seconds=0.01)
    msg = ""
except SystemExit as e:
    msg = str(e)
vs_game.game_running = lambda: True
fs25_video.stamp = lambda: "20261120_190000"
vs_cut.cut = lambda rec_dir, since=None, **k: seen.update(cut=rec_dir, since=since) or [{"file": "01_orbit.mp4"}]
vs_cut.contact_sheet = lambda d: seen.update(sheet=d)
t0 = time.time()
with redirect_stdout(io.StringIO()):
    fs25_video.record(audio=False, seconds=0.01)
check(msg == "The game isn't running" and seen["folder"] == os.path.join(VIDEOS, "20261120_190000_manual") and seen["audio"] is False
      and seen["cut"] == seen["folder"] and abs(seen["since"] - (t0 - 5)) < 1 and seen["sheet"] == os.path.join(seen["folder"], "clips"),
      "REC-005 record: the running game into <time>_manual, cut, the contact sheet")

# ---------------------------------------------------------------- trailers
for m, title in (("FS25_RopaTiger6S_ProEdition", None), ("FS25_NoPlanMod", None)):
    for st in ("20261101_0000", "20261102_0000"):
        dd = os.path.join(VIDEOS, f"{st}_{m}", "clips")
        os.makedirs(dd)
        open(os.path.join(dd, "04_arc.mov"), "w").write(st)
make_trailer.VIDEOS = VIDEOS
make_trailer.vs_edit.probe = lambda p: {"duration": 10.0}
spec = {"name": "My trailer!", "title": "DTM", "kicker": "K", "line": "L", "description": "D", "tdur": 0.5, "music_seed": 7,
        "end_card": {"heading": "H", "url": "u"}, "thumbnail": {"text": "Free", "accent": "Free", "shot": 1},
        "shots": [{"mod": "FS25_RopaTiger6S_ProEdition", "clip": "04_arc", "title": True, "zoom": [0, 0, 0.5]},
                  {"mod": "FS25_NoPlanMod", "clip": "04_arc", "from": 2, "seconds": 5, "speed": 2, "cut": True, "end_card": True,
                   "caption": {"heading": "C"}}]}
sb = make_trailer.storyboard(spec)
s0, s1 = sb["sections"]
plan_title = json.load(open(os.path.join(ROOT, "videos", "FS25_RopaTiger6S_ProEdition.json")))["title"]
check(open(s0["clip"]).read() == "20261102_0000" and s0["trim"] == [0.25, 10 - 0.25 - 3.5] and s0["seconds"] == 3.5 and s0["speed"] == 1.0
      and s0["chip"] == {"label": plan_title, "prefix": ""} and s0["title"] is True and s0["zoom"] == [0, 0, 0.5] and "transition" not in s0
      and s1["trim"] == [2.0, 3.0] and s1["speed"] == 2.0 and s1["chip"]["label"] == "NoPlanMod" and s1["transition"] == "cut"
      and s1["end_card"] and s1["caption"] == {"heading": "C"}, f"XTRA-010 the shots from each mod's newest run, chips, options ({s0['chip']})")
check(sb["hook"] is None and sb["game_audio"] == 0 and sb["intro"] and sb["outro"] and sb["outro_seconds"] == 8 and sb["watermark"]
      and sb["music"] == "generated" and sb["music_seed"] == 7 and sb["tdur"] == 0.5 and sb["url"] == "https://dtmmods.com"
      and sb["thumbnail"] == {"clip": s1["clip"], "at": 0.5, "text": "Free", "accent": "Free"} and sb["end_card"] == {"heading": "H", "url": "u"},
      "XTRA-011 no hook, no game sound, intro and outro (8 s), watermark, generated music, the thumbnail from its shot")
sb_default = make_trailer.storyboard({k: v for k, v in spec.items() if k != "tdur"})
check(sb_default["tdur"] == 0.4 and sb_default["transition"] == "fade", f"XTRA-011 0.4 s dissolves by default ({sb_default['tdur']})")
rendered = {}
make_trailer.vs_edit.render = lambda sbx, out, draft=False, teaser=True, **k: rendered.update(out=out, teaser=teaser) or {}
json.dump(spec, open(os.path.join(TMP, "spec.json"), "w"))
sys.argv = ["make_trailer.py", os.path.join(TMP, "spec.json")]
with redirect_stdout(io.StringIO()):
    make_trailer.main()
out_dir = os.path.join(VIDEOS, "trailers", "My_trailer_")
from PIL import Image  # noqa: E402
make_trailer.subprocess = types.SimpleNamespace(run=lambda cmd, check=True: Image.new("RGB", (320, 180)).save(cmd[-1]))
sys.argv += ["--sheet"]
rendered2 = dict(rendered)
rendered.clear()
with redirect_stdout(io.StringIO()):
    make_trailer.main()
mj = Image.open(os.path.join(out_dir, "moments.jpg"))
check(rendered2 == {"out": out_dir, "teaser": False} and os.path.isfile(os.path.join(out_dir, "storyboard.json"))
      and rendered == {} and mj.size == (960, 360), "XTRA-012 into trailers/<name>/ without a teaser; --sheet: only moments.jpg")
tspec = json.load(open(os.path.join(ROOT, "trailers", "dtm_channel.json"), encoding="utf-8"))
missing = [s["mod"] for s in tspec["shots"] if not os.path.isfile(os.path.join(ROOT, "videos", s["mod"] + ".json")) or not s.get("clip")]
check(tspec["shots"] and not missing, f"XTRA-013 the channel trailer's shots all name a mod with a plan, and a clip ({missing})")

# ---------------------------------------------------------------- the tools zip
path, files = build_tools_zip.build(os.path.join(TMP, "dist"))
names = zipfile.ZipFile(path).namelist()
tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
want = [f for f in tracked if f.startswith(("tools/", "tests/", "presets/")) or f in (".vscode/tasks.json", "scripts/VideoStudio.lua",
                                                                                      "modDesc.xml", "README.md", "LICENSE.txt")]
check(os.path.basename(path) == "VideoStudio_Tools.zip" and sorted(names) == sorted("VideoStudio_Tools/" + f for f in want)
      and "VideoStudio_Tools/tools/fs25_video.py" in names and "VideoStudio_Tools/modDesc.xml" in names
      and not any("__pycache__" in n or n.startswith("VideoStudio_Tools/docs/") for n in names),
      f"XTRA-020 the tools zip: tracked tools, tests, presets, script, modDesc, README, license in VideoStudio_Tools/ ({len(names)} files)")
yml = open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8").read()
check(re.search(r"^\s+zips: FS25_VideoStudio VideoStudio_Tools\s*$", yml, re.M) and re.search(r"^\s+modhub: false", yml, re.M)
      and "--name FS25_VideoStudio $NO_MODHUB && python3 tools/build_tools_zip.py dist" in yml,
      "XTRA-021 the release builds both zips, not checked against the ModHub rules")


def cmd(name):
    return open(os.path.join(TOOLS, name), encoding="utf-8").read()


py, film, rec_cmd, make_cmd, test_cmd = cmd("_py.cmd"), cmd("film.cmd"), cmd("record.cmd"), cmd("make.cmd"), cmd("test.cmd")
check('where py >nul 2>&1 && set "VS_PY=py -3" || set "VS_PY=python"' in py and '%VS_PY% "%VS_DIR%fs25_video.py" %*' in py,
      "XTRA-022 _py.cmd runs fs25_video.py with py -3, else python")
check('call "%~dp0_py.cmd" run %SAVE% --plan %PLAN% %VS_TARGET% --make' in film and 'set /p "SAVE=' in film
      and 'set /p "PLAN=' in film and 'set /p "TARGET=' in film and 'call "%~dp0_py.cmd" run %*' in film
      and 'call "%~dp0_py.cmd" record %*' in rec_cmd and 'set /p "CLIPS=' in make_cmd
      and 'call "%~dp0_py.cmd" make "%CLIPS%" %VS_ARGS%' in make_cmd and 'call "%~dp0_py.cmd" --test' in test_cmd,
      "XTRA-022 film (asks for savegame, plan and target, then --make), record, make (asks for the clips folder), test")
test_part = py[py.index(":test"):]
check(r'%VS_PY% "%VS_DIR%..\tests\run_all.py"' in test_part and "exit /b %ERRORLEVEL%" in test_part
      and "test_video_studio" not in test_part and "exit /b %RC%" in test_cmd,
      "XTRA-022 test runs tests/run_all.py (every offline test); exit code 1 when one fails")

# tests/run_all.py on a folder of made-up tests: one passes, one fails, a heavy one fails too
import run_all  # noqa: E402
fake = os.path.join(TMP, "fake_tests")
os.makedirs(fake)
for n, body in (("test_good", 'print("ok  fine")'), ("test_bad", 'print("FAIL broken"); raise SystemExit(1)'),
                ("test_pipeline", 'print("FAIL heavy"); raise SystemExit(1)')):
    open(os.path.join(fake, n + ".py"), "w", encoding="utf-8").write(body + "\n")
open(os.path.join(fake, "harness.py"), "w", encoding="utf-8").write('raise SystemExit("not a test")\n')


def run_fake(ci):
    saved_here, saved_ci = run_all.HERE, os.environ.pop("CI", None)
    if ci:
        os.environ["CI"] = "true"
    run_all.HERE = fake
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = run_all.main()
    run_all.HERE = saved_here
    os.environ.pop("CI", None)
    if saved_ci is not None:
        os.environ["CI"] = saved_ci
    return rc, buf.getvalue()


rc_local, out_local = run_fake(False)
check(rc_local == 1 and "FAIL  test_bad.py" in out_local and "FAIL  test_pipeline.py" in out_local
      and "ok    test_good.py: 1 checks" in out_local and "harness" not in out_local
      and "1 passed, 0 skipped, 2 failed" in out_local,
      f"XTRA-024 run_all runs every tests/test_*.py, test_pipeline too, and exits with 1 when one fails ({out_local!r})")
rc_ci, out_ci = run_fake(True)
check(rc_ci == 1 and "skip  test_pipeline.py" in out_ci and "FAIL  test_pipeline.py" not in out_ci
      and "1 passed, 1 skipped, 1 failed" in out_ci,
      f"XTRA-024 with CI set, test_pipeline is left out ({out_ci!r})")
os.remove(os.path.join(fake, "test_bad.py"))
rc_ok, out_ok = run_fake(True)
check(rc_ok == 0 and "1 passed, 1 skipped, 0 failed" in out_ok, f"XTRA-024 exit code 0 when all pass ({out_ok!r})")

shutil.rmtree(TMP, ignore_errors=True)
# ---------------------------------------------------------------- the icon
icon_tmp = tempfile.mkdtemp(prefix="vs_icon_")
try:
    os.makedirs(os.path.join(icon_tmp, "tools"))
    shutil.copy(os.path.join(TOOLS, "make_icon.py"), os.path.join(icon_tmp, "tools"))
    r = subprocess.run([sys.executable, os.path.join(icon_tmp, "tools", "make_icon.py")], capture_output=True, text=True)
    drawn = Image.open(os.path.join(icon_tmp, "icon_videoStudio.png"))
    drawn.load()
    shipped = Image.open(os.path.join(ROOT, "icon_videoStudio.png")).convert("RGBA")
    check(r.returncode == 0 and drawn.size == (256, 256) and drawn.mode == "RGBA"
          and list(drawn.getdata()) == list(shipped.getdata()),
          "XTRA-030 make_icon.py draws icon_videoStudio.png (256x256 RGBA) in the repository's root: the shipped icon")
finally:
    shutil.rmtree(icon_tmp, ignore_errors=True)

done()
