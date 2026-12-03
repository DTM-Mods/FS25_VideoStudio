"""The runner (RUN): plans, the checks, the savegame, the window, the autorun file, the log, keys, folders. The game,
Steam, the recorder and ffmpeg are stubbed; nothing outside a temp folder is touched.

    python tests/test_tools_run.py
"""
import io, json, os, shutil, sys, tempfile, threading, time, types, zipfile
from contextlib import redirect_stdout

TMP = tempfile.mkdtemp(prefix="vs_run_")
os.environ["FS25_DOCS"] = os.path.join(TMP, "docs")
os.environ["VS_VIDEOS"] = os.path.join(TMP, "videos")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, done, TOOLS, ROOT  # noqa: E402
sys.path.insert(0, TOOLS)
import vs_common, vs_game, vs_cut, fs25_video  # noqa: E402

DOCS, VIDEOS = os.environ["FS25_DOCS"], os.environ["VS_VIDEOS"]
check(vs_common.DOCS == DOCS and vs_common.VIDEOS == VIDEOS and vs_common.STUDIO == os.path.join(DOCS, "modSettings", "FS25_VideoStudio"),
      "RUN-050 FS25_DOCS and VS_VIDEOS set the folders")
real_expand = os.path.expanduser
home = os.path.join(TMP, "home")
os.makedirs(os.path.join(home, "Documents", "My Games", "FarmingSimulator2025"))
os.path.expanduser = lambda p: home if p == "~" else real_expand(p)
plain = vs_common.documents()
os.makedirs(os.path.join(home, "OneDrive", "Documents", "My Games", "FarmingSimulator2025"))
onedrive = vs_common.documents()
os.path.expanduser = real_expand
check(plain == os.path.join(home, "Documents", "My Games", "FarmingSimulator2025")
      and onedrive == os.path.join(home, "OneDrive", "Documents", "My Games", "FarmingSimulator2025"),
      "RUN-050 the game's folder: OneDrive's Documents first, else Documents")

# ---------------------------------------------------------------- plans
P = fs25_video.PLANS
check(P["smoke"] == ["vsEnter", "vsShot static dur=3", "vsShot orbit dur=6", "quit"]
      and P["showcase"] == ["vsEnter", "vsLight golden", "vsShowcase", "vsShot colors", "vsLight off", "quit"]
      and P["quick"] == ["vsEnter", "vsLight golden", "vsShowcase quick", "vsLight off", "quit"]
      and P["colors"] == ["vsEnter", "vsLight midday", "vsShot colors", "vsLight off", "quit"]
      and P["building"] == ["vsEnter", "vsLight golden", "vsSun on", "vsShowcase building", "vsShot timelapse", "vsLight off", "quit"]
      and P["work"] == ["vsEnter", "vsLight midday", "vsWork on", "vsDrive 9", "wait 4", "vsShowcase work", "vsDrive stop",
                        "vsWork off", "vsLight off", "quit"]
      and P["lights"] == ["vsEnter", "vsLight dawn", "vsShot arc", "vsLight morning", "vsShot pushin", "vsLight midday",
                          "vsShot orbit dur=10", "vsLight golden", "vsShot crane", "vsLight night", "vsShot arc dur=8", "vsLight off", "quit"]
      and P["full"] == ["vsEnter", "vsLight golden", "vsShowcase", "vsShot colors", "vsLight morning", "vsShot drone",
                        "vsShot arc side=right", "vsLight night", "vsShot orbit dur=12", "vsLight off", "quit"]
      and sorted(P) == sorted(fs25_video.PLAN_TEXT), "RUN-001 the eight plans' steps")
out = io.StringIO()
with redirect_stdout(out):
    fs25_video.main(["plans"])
check(all(f"{n:9s} {fs25_video.PLAN_TEXT[n]}" in out.getvalue() for n in P), "RUN-001 plans prints each plan with its text and steps")
s = fs25_video.with_target(["vsTarget Old", "vsEnter", "vsShot orbit"], " Tiger ")
check(s == ["vsTarget Tiger", "vsEnter", "vsShot orbit"] and fs25_video.with_target(["a"], None) == ["a"],
      "RUN-002 --target first, any other vsTarget goes")
check(fs25_video.with_options(["vsLight golden", "vsShot orbit"], 30, "F") == ["vsFov 30", "vsFolder F", "vsLight golden", "vsShot orbit"],
      "RUN-002 no vsEnter: fov and folder at the start")
mv = fs25_video.with_move(["vsEnter", "vsLight golden", "vsMove", "vsShowcase", "vsShot colors", "quit"], True)
check(mv == ["vsEnter", "vsLight golden", "vsMove", "vsShowcase", "vsShot colors", "vsMove back", "quit"]
      and fs25_video.with_move(["vsEnter", "vsShot pov"], "tree") == ["vsEnter", "vsMove tree", "vsShot pov", "vsMove back"]
      and fs25_video.with_move(["a"], False) == ["a"], "RUN-003 vsMove before the first clip, vsMove back before quit")
check(fs25_video.MOVE_PLANS == {"smoke", "showcase", "quick", "colors", "lights", "full"}, "RUN-003 the vehicle plans move")
captured = {}
fs25_video.run = lambda save, steps, **kw: captured.update(save=save, steps=steps, **kw) or 0
fs25_video.main(["run", "2", "--plan", "quick"])
quick = captured["steps"]
fs25_video.main(["run", "2", "--plan", "building"])
building = captured["steps"]
fs25_video.main(["run", "2", "--plan", "quick", "--no-move"])
nomove = captured["steps"]
fs25_video.main(["run", "2", "--plan", "building", "--move"])
moved = captured["steps"]
fs25_video.main(["run", "2", "--steps", "vsEnter", "vsShot orbit dur=20"])
own = captured
check("vsMove" in quick and "vsMove" not in building and "vsMove" not in nomove and "vsMove" in moved
      and own["steps"] == ["vsEnter", "vsShot orbit dur=20"] and own["plan"] == "custom",
      "RUN-003 vehicle plans move by default, --no-move and --move; --steps only the steps given")
fs25_video.main(["run", "2", "--plan", "smoke", "--window", "2240x1260", "--no-audio", "--make", "--style", "punchy"])
check(captured["window"] == (2240, 1260) and captured["audio"] is False and captured["make"] is True
      and captured["make_args"]["style"] == "punchy", "RUN-013 RUN-023 --window, --no-audio and --make reach the run")

# ---------------------------------------------------------------- savegames and mods
os.makedirs(os.path.join(DOCS, "mods"))
sg = os.path.join(DOCS, "savegame3")
os.makedirs(sg)
CAREER = ('<?xml version="1.0" encoding="utf-8" standalone="no"?>\r\n<careerSavegame>\r\n    <settings>\r\n'
          '        <savegameName>Film set</savegameName>\r\n        <mapTitle>Riverbend Springs</mapTitle>\r\n'
          '        <saveDateFormatted>2026-11-20</saveDateFormatted>\r\n    </settings>\r\n'
          '    <mod modName="FS25_Other" title="Other" version="1.0.0.0" required="false" fileHash=""/>\r\n</careerSavegame>\r\n')
open(os.path.join(sg, "careerSavegame.xml"), "w", newline="").write(CAREER)
open(os.path.join(sg, "farms.xml"), "w").write('<farms>\n<farm farmId="1" name="Big Koch Farms" color="1"/>\n'
                                               '<farm farmId="2" name="Steve" color="2"/>\n</farms>\n')
os.makedirs(os.path.join(DOCS, "savegame7"))          # no careerSavegame.xml: not a savegame


def mod_zip(name, title, version):
    with zipfile.ZipFile(os.path.join(DOCS, "mods", name + ".zip"), "w") as z:
        z.writestr("modDesc.xml", f"<modDesc><version>{version}</version><title><en><![CDATA[{title}]]></en></title></modDesc>"
                   if version else f"<modDesc><title><en>{title}</en></title></modDesc>")


mod_zip("FS25_VideoStudio", "DTM Video Studio", "0.1.0.25")
mod_zip("FS25_Q", 'Quote "Q" & Co', None)
saves = vs_game.savegames()
check([x["index"] for x in saves] == [3] and saves[0]["name"] == "Film set" and saves[0]["map"] == "Riverbend Springs"
      and saves[0]["date"] == "2026-11-20" and saves[0]["hasMod"] is False and saves[0]["mods"] == {"FS25_Other"},
      "RUN-017 savegames: number, name, map, date, whether Video Studio is on")
out = io.StringIO()
with redirect_stdout(out):
    fs25_video.main(["saves"])
check("  3           Film set" in out.getvalue() and f"installed FS25_VideoStudio: 0.1.0.25, repo: {vs_game.repo_version()}" in out.getvalue(),
      f"RUN-017 saves prints them and the installed and repo version ({out.getvalue().splitlines()[-1]})")
added = vs_game.with_mods(os.path.join(sg, "careerSavegame.xml"), ["FS25_Other", "FS25_VideoStudio", "FS25_Q", "FS25_NoZip"])
text = open(os.path.join(sg, "careerSavegame.xml"), newline="").read()
check(added == ["FS25_VideoStudio", "FS25_Q"]
      and '    <mod modName="FS25_Other" title="Other" version="1.0.0.0" required="false" fileHash=""/>\n'
          '    <mod modName="FS25_VideoStudio" title="DTM Video Studio" version="0.1.0.25" required="false" fileHash=""/>\n'
          '    <mod modName="FS25_Q" title="Quote \'Q\' &amp; Co" version="1.0.0.0" required="false" fileHash=""/>\n</careerSavegame>' in text,
      "RUN-011 mods switched on for the run: after the last mod line, title made safe, version 1.0.0.0 without one")
open(os.path.join(sg, "careerSavegame.xml"), "w", newline="").write(CAREER)
check(vs_game.farm_renames(sg) == ["vsFarmName 1 Green Valley Farm", "vsFarmName 2 Riverside Acres"]
      and vs_game.NEUTRAL_FARM_NAMES == ["Green Valley Farm", "Riverside Acres", "Hilltop Grain Co.", "Meadow Brook Farm", "Oak Lane Farm"]
      and vs_game.farm_renames(os.path.join(TMP, "nowhere")) == [], "RUN-012 every farm gets a neutral name")

# backup and restore
work = os.path.join(TMP, "work")
z1, before = vs_game.backup(sg, work=work, stamp="A")
check(vs_game.restore_if_changed(sg, z1, before, work=work, stamp="B") is None, "RUN-014 an unchanged savegame stays")
open(os.path.join(sg, "farms.xml"), "a").write("<!-- autosave -->\n")
open(os.path.join(sg, "new.xml"), "w").write("x")
kept = vs_game.restore_if_changed(sg, z1, before, work=work, stamp="C")
check(os.path.basename(z1) == "backup_savegame3_A.zip" and kept == os.path.join(work, "savegame3_changed_C")
      and "autosave" in open(os.path.join(kept, "farms.xml")).read() and "autosave" not in open(os.path.join(sg, "farms.xml")).read()
      and not os.path.exists(os.path.join(sg, "new.xml")), "RUN-014 a changed savegame moved aside, the backup put back")
for i, st in enumerate(("D", "E", "F", "G")):
    p = vs_game.backup(sg, work=work, stamp=st)[0]
    os.utime(p, (time.time() + i, time.time() + i))
vs_game.prune_backups(work=work)
check(sorted(os.path.basename(p) for p in os.listdir(work) if p.endswith(".zip")) == ["backup_savegame3_E.zip", "backup_savegame3_F.zip", "backup_savegame3_G.zip"],
      "RUN-014 only the 3 newest backups kept")
path = vs_game.write_autorun(["vsLight golden", "quit"], 3, now=__import__("datetime").datetime(2026, 11, 20, 18, 30, 5))
import xml.etree.ElementTree as ET  # noqa: E402
r = ET.parse(path).getroot()
check(path == os.path.join(vs_common.STUDIO, "autorun.xml") and r.get("savegame") == "3" and r.get("created") == "20261120_183005"
      and [e.text for e in r.findall("step")] == ["vsLight golden", "quit"], "RUN-015 the autorun file: savegame, time, steps")
check(vs_game.remove_autorun() is True and not os.path.exists(path) and vs_game.remove_autorun() is False, "RUN-015 removed after")

# ---------------------------------------------------------------- a whole run, the game stubbed
state = {"running": False, "log": []}
game_xml = os.path.join(DOCS, "game.xml")
open(game_xml, "w").write("<game><display><width>2560</width><height>1440</height><fullscreenMode>fullscreen</fullscreenMode></display></game>")
seen = {}


class FakeRecorder:
    def __init__(self, folder, audio=True):
        seen["rec_folder"], seen["rec_audio"] = folder, audio
        self.folder = folder

    def start(self):
        seen["rec_started_after_autorun"] = state.get("autorun_fed") is True
        seen["display_during"] = vs_game.read_display(game_xml)
        seen["autorun_during"] = open(os.path.join(vs_common.STUDIO, "autorun.xml")).read()
        seen["career_during"] = open(os.path.join(sg, "careerSavegame.xml")).read()

    def stop(self):
        seen["rec_stopped_after_done"] = state.get("done_fed") is True
        open(os.path.join(self.folder, "master.mkv"), "w").close()
        return {"seconds": 10, "width": 1600, "height": 900, "audio": True}


sys.modules["vs_record"] = types.SimpleNamespace(Recorder=FakeRecorder)


def follow(path, since, watch, should_stop, poll=0.3, echo=print):
    watch.feed("[VideoStudio] Loaded 0.1.0.25.\n")
    time.sleep(0.3)
    state["autorun_fed"] = True
    watch.feed("[VideoStudio] autorun: started, 3 steps, first in 12 s\n")
    if state.get("autosave"):
        open(os.path.join(sg, "farms.xml"), "a").write("<!-- autosave -->\n")
    time.sleep(0.3)
    state["done_fed"] = True
    watch.feed("[VideoStudio] Clip 1 static (static dur=1): 1.0 s\n[VideoStudio] Clip 1 done: 1.00 s\n[VideoStudio] autorun: done, 1 clip(s)\n")
    while not should_stop():
        time.sleep(0.05)


# Steam: the command it gets, Steam not found
real_start, real_steam, real_popen = vs_game.start_game, vs_game.steam_exe, vs_game.subprocess.Popen
launched = []
vs_game.steam_exe = lambda: "C:/Steam/steam.exe"
vs_game.subprocess.Popen = lambda cmd, **kw: launched.append(cmd)
real_start(3)
vs_game.steam_exe = lambda: None
try:
    real_start(3)
    msg = ""
except SystemExit as e:
    msg = str(e)
vs_game.steam_exe, vs_game.subprocess.Popen = real_steam, real_popen
check(launched == [["C:/Steam/steam.exe", "-applaunch", "2300320", "-autoStartSavegameId", "3", "-skipStartVideos"]] and msg == "Steam not found",
      "RUN-020 the game started through Steam with the savegame; no Steam: a clear stop")

waits = []


def fast_wait(cond, seconds, poll=1.0):
    """vs_game.wait_for, at most 3 s here: the run's waits are the same, only shorter"""
    waits.append(seconds)
    end = time.time() + min(seconds, 3)
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.01)
    return cond()


vs_game.wait_for = fast_wait
vs_game.game_running = lambda: state["running"]
vs_game.start_game = lambda save: state.update(running=not state.get("no_start"), started=save)
vs_game.end_game = lambda: state.update(running=False, ended=True)
vs_game.steam_waiting = lambda since, **k: None
vs_game.crash_logged = lambda since: None
vs_game.follow_log = follow
vs_game.game_window = lambda: (1, (1600, 900))
vs_cut.cut = lambda rec_dir, since=None, **k: seen.update(cut=rec_dir, since=since) or [{"file": "01_static.mp4"}]
vs_cut.contact_sheet = lambda d: seen.setdefault("sheet", d)
made = {}
fs25_video.make_video = lambda clip_dir, **kw: made.update(dir=clip_dir, **kw) or 0
# fs25_video.run was replaced above (to catch main's arguments): the real one from a fresh copy of the source
src = open(os.path.join(TOOLS, "fs25_video.py"), encoding="utf-8").read()
ns = {"__name__": "fs25_video_run", "__file__": os.path.join(TOOLS, "fs25_video.py")}
exec(compile(src, "fs25_video.py", "exec"), ns)
ns["time"] = types.SimpleNamespace(time=time.time, sleep=lambda s: None)
ns["make_video"] = lambda clip_dir, **kw: made.update(dir=clip_dir, **kw) or 0
ns["stamp"] = lambda: "20261120_183000"
RUN = ns["run"]

# a version that isn't the repo's: stop before anything is written
mod_zip("FS25_VideoStudio", "DTM Video Studio", "0.0.0.1")
try:
    with redirect_stdout(io.StringIO()) as o:
        RUN(3, ["vsEnter"], prompts=False)
    stopped = False
except SystemExit as e:
    stopped = "Stopped (--anyway" in str(e)
check(stopped and "your mods folder has FS25_VideoStudio 0.0.0.1, the repo is" in o.getvalue()
      and not os.path.exists(os.path.join(vs_common.STUDIO, "autorun.xml")) and state.get("started") is None
      and vs_game.read_display(game_xml)["width"] == "2560", "RUN-010 a wrong installed version: stopped, nothing written")
os.remove(os.path.join(DOCS, "mods", "FS25_VideoStudio.zip"))
try:
    with redirect_stdout(io.StringIO()) as o:
        RUN(3, ["vsEnter"], prompts=False)
except SystemExit:
    pass
check("FS25_VideoStudio.zip isn't in your mods folder: install it first (this script never copies it there)" in o.getvalue(),
      "RUN-010 no zip in the mods folder: stopped")
mod_zip("FS25_VideoStudio", "DTM Video Studio", vs_game.repo_version())
state["running"] = True
try:
    with redirect_stdout(io.StringIO()) as o:
        RUN(3, ["vsEnter"], prompts=False)
except SystemExit:
    pass
check("the game is running: close it first" in o.getvalue() and state.get("started") is None, "RUN-010 the game running: stopped")
state["running"] = False
with redirect_stdout(io.StringIO()) as o:
    rc = RUN(3, ["vsEnter", "vsShot static dur=1"], dry_run=True, prompts=False)
check(rc == 0 and "Dry run: nothing written, game not started." in o.getvalue() and " 3. vsEnter" in o.getvalue()
      and " 1. vsFarmName 1 Green Valley Farm" in o.getvalue() and not os.path.exists(vs_common.STUDIO + "/autorun.xml")
      and state.get("started") is None and not os.path.isdir(os.path.join(VIDEOS, "20261120_183000_custom")),
      "RUN-016 RUN-012 --dry-run: the numbered steps (the farm names first), nothing written")

# Steam waits for an answer; the game doesn't start
state["no_start"] = True
vs_game.steam_waiting = lambda since, **k: "waiting for user response to CloudConflict"
with redirect_stdout(io.StringIO()) as o:
    rc_wait = RUN(3, ["vsEnter"], prompts=False)
out_wait = o.getvalue()
vs_game.steam_waiting = lambda since, **k: None
waits.clear()
with redirect_stdout(io.StringIO()) as o:
    rc_none = RUN(3, ["vsEnter"], prompts=False)
check(rc_wait == 2 and "! Steam is waiting for an answer before it starts the game: waiting for user response to CloudConflict" in out_wait
      and rc_none == 1 and "! The game didn't start within 3 minutes" in o.getvalue() and waits[0] == 180,
      "RUN-020 Steam waiting for an answer: says so, exit 2; no game within 3 minutes: exit 1")
state["no_start"] = False
state.pop("started", None)

open(os.path.join(DOCS, "log.txt"), "w").write("[VideoStudio] the game's log\n")
state["autosave"] = True
state["autorun_fed"] = state["done_fed"] = False
waits.clear()
with redirect_stdout(io.StringIO()) as o:
    rc = RUN(3, ["vsEnter", "vsShot static dur=1"], plan="smoke", window=(2240, 1260), prompts=False, make=True,
             make_args={"style": "clean"})
rec_dir = os.path.join(VIDEOS, "20261120_183000_smoke")
check(rc == 0 and state["started"] == 3 and seen["rec_folder"] == rec_dir, "RUN-050 the run's folder <time>_<plan>")
check(seen["rec_started_after_autorun"] and seen["rec_stopped_after_done"] and 20 in waits and state.get("ended") is True
      and open(os.path.join(rec_dir, "log.txt")).read() == "[VideoStudio] the game's log\n",
      "RUN-022 recording from the autorun's start to its end; the game closed by force after 20 s; the log copied")
check(seen["display_during"] == {"width": "2240", "height": "1260", "fullscreenMode": "windowed"}
      and vs_game.read_display(game_xml) == {"width": "2560", "height": "1440", "fullscreenMode": "fullscreen"},
      "RUN-013 the window set for the run, put back after")
check('modName="FS25_VideoStudio"' in seen["career_during"] and 'modName="FS25_VideoStudio"' not in open(os.path.join(sg, "careerSavegame.xml")).read()
      and "doesn't have FS25_VideoStudio on: it is switched on for this run only" in o.getvalue(),
      "RUN-011 a savegame without the mod gets it for the run only")
auto = ET.fromstring(seen["autorun_during"])
check([e.text for e in auto.findall("step")] == ["vsFarmName 1 Green Valley Farm", "vsFarmName 2 Riverside Acres", "vsEnter",
                                                  "vsShot static dur=1", "quit"]
      and auto.get("savegame") == "3" and not os.path.exists(os.path.join(vs_common.STUDIO, "autorun.xml")),
      "RUN-012 RUN-015 the farm names first, quit added; the file removed after the run")
check("autosave" not in open(os.path.join(sg, "farms.xml")).read() and "The game wrote to savegame3 (autosave): put back as it was" in o.getvalue()
      and not [d for d in os.listdir(os.path.join(vs_common.STUDIO, "autorun")) if "_changed_" in d and d.endswith("183000")],
      "RUN-014 the game's autosave undone, the changed copy deleted")
check(seen["cut"] == rec_dir and seen["sheet"] == os.path.join(rec_dir, "clips") and made == {"dir": os.path.join(rec_dir, "clips"), "style": "clean"},
      "RUN-023 after the run: the clips cut, the contact sheet, the video with --make")
seen.clear()
state["autosave"] = False
with redirect_stdout(io.StringIO()) as o:
    RUN(3, ["vsEnter", "quit"], keep_open=True, prompts=False)
auto = ET.fromstring(seen["autorun_during"])
check([e.text for e in auto.findall("step")][-1] == "quit" and state["running"] is True, "RUN-015 --keep-open: the game stays open")
state["running"] = False
with redirect_stdout(io.StringIO()) as o:
    RUN(3, ["vsEnter"], keep_open=True, prompts=False)
check([e.text for e in ET.fromstring(seen["autorun_during"]).findall("step")][-1] == "vsEnter", "RUN-015 --keep-open: no quit added")
state["running"] = False

# ---------------------------------------------------------------- the game's screens and the log
w = vs_game.LogWatch()
p = vs_game.StartPresser(press=lambda: True, echo=lambda *a: None)
w.feed("Auto start local savegame\n", now=100)
for s in (5, 11.9):
    p.tick(w, now=100 + s)
early = p.presses
p.tick(w, now=112)
first = p.presses
p.tick(w, now=118)
p.tick(w, now=122)
second = p.presses
for s in range(130, 400, 10):
    p.tick(w, now=s)
check(early == 0 and first == 1 and second == 2 and p.presses == 8, f"RUN-021 Enter after 12 s quiet, at most every 10 s, at most 8 times ({first}, {second}, {p.presses})")
w2, p2 = vs_game.LogWatch(), vs_game.StartPresser(press=lambda: True, echo=lambda *a: None)
w2.feed("[VideoStudio] Loaded 1\nEntered Gameplay\n", now=0)
p2.tick(w2, now=50)
w3, p3 = vs_game.LogWatch(), vs_game.StartPresser(press=lambda: True, echo=lambda *a: None)
w3.feed("loading\n", now=0)
p3.tick(w3, now=50)
check(p2.presses == 0 and p3.presses == 0 and w2.entered, "RUN-021 never once in play, nor before the savegame loads")
w = vs_game.LogWatch()
shown = w.feed("[VideoStudio] Clip 3 orbit (orbit dur=6): 6 s\nOther mod: Clip 4 nope (x)\nsome line\nError: in another mod\n"
               "  stack 1\nunrelated\n[VideoStudio] autorun: quitting\n[VideoStudio] autorun: autorun.xml is old (x), not run\nLUA call stack:\n")
check(w.clips == [(3, "orbit")] and w.errors == 2 and w.quitting and w.refused
      and shown == ["[VideoStudio] Clip 3 orbit (orbit dur=6): 6 s", "Error: in another mod", "  stack 1",
                    "[VideoStudio] autorun: quitting", "[VideoStudio] autorun: autorun.xml is old (x), not run", "LUA call stack:"],
      f"RUN-040 clips from the mod's lines only, errors counted, lines near the mod's shown, quitting, refused ({shown})")
w = vs_game.LogWatch()
w.feed("[VideoStudio] autorun: step 4/9 vsKeys ctrl+f tractor enter -> Keys for the runner\n[VideoStudio] keys: lalt+i pause\n")
typed = []
t = vs_game.KeyTyper(send=lambda spec: typed.append(spec) or True, echo=lambda *a: None)
t.tick(w)
t.tick(w)
check(typed == ["ctrl+f tractor enter", "lalt+i pause"] and w.step == "4/9 vsKeys ctrl+f tractor enter", "RUN-041 each key spec typed once, in order")
pk = vs_game.parse_keys("click@960,540 rclick@10x20 wheel@5,5 move@1,2 mclick@3,4 hold@q:8 down*20 ctrl+shift+s pause Enter f12 num7 rshift Hello")
check(pk == [("mouse", ("click", 960, 540)), ("mouse", ("rclick", 10, 20)), ("mouse", ("wheel", 5, 5)), ("mouse", ("move", 1, 2)),
             ("mouse", ("mclick", 3, 4)), ("hold", (["q"], 8.0)), ("repeat", (["down"], 20)), ("chord", ["ctrl", "shift", "s"]),
             ("pause", 1.0), ("chord", ["enter"]), ("chord", ["f12"]), ("chord", ["num7"]), ("chord", ["rshift"]), ("text", "Hello")],
      f"RUN-042 key words ({pk})")
check(vs_game.KEY_NAMES["f1"] == 0x70 and vs_game.KEY_NAMES["num0"] == 0x60 and vs_game.KEY_NAMES["esc"] == 0x1B, "RUN-042 key names")

# typing into the game window, Windows' user32 stubbed (it records what would be sent)
import ctypes  # noqa: E402
try:
    from ctypes import wintypes  # noqa: F401
except (ImportError, ValueError):     # not on Windows (older Pythons): just the two structures send_keys uses
    class _RECT(ctypes.Structure):
        _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

    class _POINT(ctypes.Structure):
        _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
    sys.modules["ctypes.wintypes"] = ctypes.wintypes = types.SimpleNamespace(RECT=_RECT, POINT=_POINT)


class User32:
    def __init__(self, front=True):
        self.calls, self.front = [], front

    def __getattr__(self, name):
        return lambda *a: self.calls.append((name,) + a)

    def GetForegroundWindow(self):
        return 7 if self.front else 99

    def GetClientRect(self, hwnd, ref):
        ref._obj.right, ref._obj.bottom = 1600, 900

    def ClientToScreen(self, hwnd, ref):
        ref._obj.x, ref._obj.y = 100, 50

    def MapVirtualKeyW(self, vk, kind):
        return 0

    def VkKeyScanW(self, c):
        return ord(chr(c).upper())


saved = (vs_game.user32, vs_game.game_window, vs_game.time)
vs_game.time = types.SimpleNamespace(sleep=lambda s: None, time=time.time)
vs_game.game_window = lambda: (7, (1600, 900))
u = User32()
vs_game.user32 = lambda: u
ok = vs_game.send_keys([("mouse", ("click", 960, 540)), ("chord", ["enter"])])
names = [c[0] for c in u.calls]
cursor = [c[1:] for c in u.calls if c[0] == "SetCursorPos"]
buttons = [c[1] for c in u.calls if c[0] == "mouse_event"]
keys = [c[1:4:2] for c in u.calls if c[0] == "keybd_event"]
check(ok and names[:4] == ["ShowWindow", "keybd_event", "keybd_event", "SetForegroundWindow"] and u.calls[0] == ("ShowWindow", 7, 9)
      and cursor[-1] == (100 + 800, 50 + 450) and buttons == [0x0002, 0x0004] and keys[-2:] == [(0x0D, 0), (0x0D, 2)],
      f"RUN-043 the window restored and brought to the front first; 960,540 is the middle of a 1600x900 inside; a click; Enter ({cursor[-1]}, {buttons})")
u2 = User32(front=False)
vs_game.user32 = lambda: u2
not_front = vs_game.send_keys([("chord", ["enter"])])
vs_game.game_window = lambda: (None, None)
u3 = User32()
vs_game.user32 = lambda: u3
no_window = vs_game.send_keys([("chord", ["enter"])])
check(not_front is False and not any(c[0] == "keybd_event" and c[1] == 0x0D for c in u2.calls)
      and no_window is False and u3.calls == [], "RUN-043 nothing typed when the game isn't in front, or has no window")
vs_game.user32, vs_game.game_window, vs_game.time = saved

# ---------------------------------------------------------------- ffmpeg
ran = []


class R:
    returncode, stderr = 0, ""


vs_common.subprocess = types.SimpleNamespace(run=lambda cmd, **kw: ran.append((cmd, kw)) or R(), TimeoutExpired=Exception)
vs_common.game_is_running = lambda: True
real_ffmpeg_exe = vs_common.ffmpeg_exe
vs_common.ffmpeg_exe = lambda name="ffmpeg": name        # no ffmpeg needed (CI has none)
vs_common.ffmpeg(["-i", "x"])
cmd, kw = ran[-1]
threads = cmd[cmd.index("-threads") + 1]
check(threads == str(max(2, (os.cpu_count() or 4) // 2)) and (kw.get("creationflags") == 0x4000 if os.name == "nt" else True),
      f"RUN-051 ffmpeg at low priority, half the threads while the game runs ({threads})")
vs_common.game_is_running = lambda: False
vs_common.ffmpeg(["-i", "x"])
check("-threads" not in ran[-1][0], "RUN-051 all threads when the game isn't running")
vs_common.ffmpeg_exe = real_ffmpeg_exe
pk_dir = os.path.join(TMP, "lad", "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg", "bin")
os.makedirs(pk_dir)
open(os.path.join(pk_dir, "ffprobe.exe"), "w").close()
old_which, old_lad = vs_common.shutil.which, os.environ.get("LOCALAPPDATA")
vs_common.shutil.which = lambda n: None
os.environ["LOCALAPPDATA"] = os.path.join(TMP, "lad")
found = vs_common.ffmpeg_exe("ffprobe")
try:
    vs_common.ffmpeg_exe("ffmpeg")
    msg = ""
except SystemExit as e:
    msg = str(e)
vs_common.shutil.which = old_which
if old_lad is not None:
    os.environ["LOCALAPPDATA"] = old_lad
check(found == os.path.join(pk_dir, "ffprobe.exe") and msg == "ffmpeg not found: install it (winget install Gyan.FFmpeg) and open a new terminal",
      "RUN-051 ffmpeg from winget's packages, else a clear stop")

# ---------------------------------------------------------------- list
d = os.path.join(VIDEOS, "20261120_120000_showcase")
os.makedirs(os.path.join(d, "clips"))
os.makedirs(os.path.join(d, "video"))
json.dump({"clips": [{}, {}, {}]}, open(os.path.join(d, "clips", "clips.json"), "w"))
open(os.path.join(d, "video", "tiger_1600x900.mp4"), "w").close()
with redirect_stdout(io.StringIO()) as o:
    fs25_video.main(["list"])
check(any(l.startswith("20261120_120000_showcase") and "  3 clip(s)  tiger_1600x900.mp4" in l for l in o.getvalue().splitlines()),
      "RUN-052 list: each recording folder, its clips and videos")

shutil.rmtree(TMP, ignore_errors=True)
done()
