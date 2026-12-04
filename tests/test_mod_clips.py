"""The run of clips, the START/END cards, timing, camera, HUD, stopping (CLIP); the clip list (LIST); other mods'
drawing muted during clips (QUIET).

    python tests/test_mod_clips.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402


def counts(m):
    """frames of each card kind and of the roll, per clip number, in order"""
    return [(k, c, b - a + 1) for k, c, a, b in m.segments()]


# ---------------------------------------------------------------- queue and run
m = Mod()
m.G.g_currentMission.missionDynamicInfo.isMultiplayer = True
r = m.console("vsShot", "orbit")
r2 = m.console("vsShowcase", "quick")
m.VS.onKeyOrbit()
check(r == "Single player only" and r2 == "Single player only" and m.VS.run is None and m.VS.clip is None,
      "CLIP-001 multiplayer: Single player only, nothing filmed (keys too)")
n = Mod()
n.L("g_currentMission = nil")
check(n.console("vsShot", "orbit") == "No game" and n.VS.run is None, "CLIP-001 no mission: No game")

m = Mod()
r = m.console("vsShot", "static", "dur=1")
m.run(1, record=False)
m.console("vsShot", "orbit", "dur=1")
m.run(10)
lst, root = m.manifest()
saved = [p for p in m.T.xmlSaved.keys() if "_clips_" in p]
check(r == "1 clip(s) queued" and [c["shot"] for c in lst] == ["static", "orbit"] and len(saved) == 1,
      f"CLIP-002 one clip queued; one queued while the run goes plays after it, in the same run ({[c['shot'] for c in lst]})")

m = Mod()
m.console("vsShot", "static", "dur=1")
m.run(0.5)
own_cam = m.VS.camera
during = (m.T.hud.visible, m.G.g_cameraManager.active == own_cam and own_cam is not None)
m.run(5)
check(during == (False, True) and m.T.hud.visible is True and m.G.g_cameraManager.active == 999,
      "CLIP-003 HUD hidden and the mod's camera active while filming; both back afterwards")
m.T.hud.visible = False
m.console("vsShot", "static", "dur=1")
m.run(5, record=False)
check(m.T.hud.visible is False, "CLIP-003 a HUD that was hidden before the run stays hidden")
m.T.hud.visible = True
m.console("vsShot", "ui", "dur=1")
m.run(0.5, record=False)
check(m.T.hud.visible is True, "CLIP-003 a clip that keeps the HUD (ui) has it")
m.run(5, record=False)
notes = lua_list(m.T.notes)
check(notes[-1] == "Video Studio: 1 clip(s) filmed", f"CLIP-004 the notification at the end of a run ({notes[-1:]})")
m.VS.autorun = m.lua.table(clips=0, steps=m.lua.table(), index=0, nextAt=1e12)
before = len(lua_list(m.T.notes))
m.console("vsShot", "static", "dur=1")
m.run(5, record=False)
check(len(lua_list(m.T.notes)) == before and m.VS.autorun.clips == 1, "CLIP-004 no notification while the autorun films")

e = Mod()
e.L("g_localPlayer.vehicle = nil; g_currentMission.vehicleSystem.vehicles = {}; g_currentMission.placeableSystem.placeables = {}")
e.console("vsShot", "orbit", "dur=1")
skipped = e.VS.run is None and "Video Studio: nothing to film nearby" in lua_list(e.T.notes)
e.console("vsShot", "pov", "dur=1")
e.run(5)
lst, _ = e.manifest()
check(skipped and [c["shot"] for c in lst] == ["pov"] and lst[0]["what"] == "own camera",
      "CLIP-005 nothing to film: skipped with a notification; pov needs no subject")

# ---------------------------------------------------------------- the cards
m = Mod()
m.VS.clipNumber = 0b10110010 - 1          # the next clip is 178
m.console("vsShot", "static", "dur=1")
m.T.rects = m.lua.table()
m.VS.draw(m.VS)
rects = [lua_list(r) for r in lua_list(m.T.rects)]
bits = [int(x) for x in format(178, "08b")]
cells_ok = all(rects[1 + i][:4] == [i / 8, 0, 1 / 8, 0.25] and rects[1 + i][4:7] == [bits[i]] * 3 for i in range(8))
check(rects[0][:7] == [0, 0, 1, 1, 1, 0, 1] and len(rects) == 9, "CLIP-010 START card: the whole screen magenta, right away")
check(cells_ok, "CLIP-011 8 cells along the bottom quarter: 178 as 10110010, most significant bit left")
m.run(5)
ends = [s for s in m.segments() if s[0] == "end"]
check(ends and ends[0][1] == 178, "CLIP-010 END card: cyan, same number")
m.T.rects = m.lua.table()
m.VS.marker = m.lua.table(kind="end", code=178)
m.VS.draw(m.VS)
check([lua_list(r) for r in lua_list(m.T.rects)][0][:7] == [0, 0, 1, 1, 0, 1, 1], "CLIP-010 the END card is the whole screen cyan")
m.VS.marker = None
m.VS.clipNumber = 254
codes = []
for _ in range(3):
    m.console("vsShot", "static", "dur=0.5")
    codes.append(m.VS.marker.code)
    m.run(4, record=False)
lst, _ = m.manifest()
check(codes == [255, 1, 2] and [c["n"] for c in lst][-1] == "257" and lst[-1]["code"] == "2",
      f"CLIP-012 numbers count on over runs; the card's number wraps 255 -> 1, never 0 ({codes})")

ov = Mod(extra="""
T.overlays, T.ovDraws = {}, {}
function createImageOverlay(path) table.insert(T.overlays, path); return 77 end
function setOverlayColor(id, r, g, b, a) T.ovColor = { r, g, b } end
function renderOverlay(id, x, y, w, h) table.insert(T.ovDraws, { id, x, y, w, h, T.ovColor[1], T.ovColor[2], T.ovColor[3] }) end
""")
ov.console("vsShot", "static", "dur=1")
ov.VS.draw(ov.VS)
draws = [lua_list(d) for d in lua_list(ov.T.ovDraws)]
check(lua_list(ov.T.overlays) == ["C:/mods/FS25_VideoStudio/textures/white.png"] and len(draws) == 9
      and draws[0] == [77, 0, 0, 1, 1, 1, 0, 1] and "[VideoStudio] Cards: image overlay" in ov.logs(),
      "CLIP-013 cards drawn with an overlay of textures/white.png, colored per cell")
check("[VideoStudio] Cards: drawFilledRect" in Mod().logs(), "CLIP-013 no image overlay: drawFilledRect")
ov.G.renderOverlay(0, 0, 0, 1, 1)
check(len(lua_list(ov.T.ovDraws)) == 9, "CLIP-013 other mods' renderOverlay is muted while the card still draws")

m = Mod(extra="""
T.order = {}
local base = getmetatable(_G).__index.drawFilledRect
getmetatable(_G).__index.drawFilledRect = function(...) table.insert(T.order, 'card'); base(...) end
""")
m.console("vsShot", "static", "dur=1")
m.T.rects = m.lua.table()
m.G.Gui.draw()
check(len(lua_list(m.T.rects)) == 9, "CLIP-014 the cards are also drawn over the GUI (menus)")
m.L("""local mine = FSBaseMission.draw
FSBaseMission.draw = function(...) mine(...) table.insert(T.order, 'later mod') end""")
m.run(5, record=False)
m.console("vsShot", "static", "dur=1")
m.L("T.order = {}; FSBaseMission.draw(g_currentMission)")
order = lua_list(m.T.order)
check("later mod" in order and order[-9:] == ["card"] * 9 and order.index("later mod") < len(order) - 9,
      f"CLIP-014 a mod that wraps the mission's draw later: the next clip's cards still come after it ({order})")
m.run(5, record=False)

# ---------------------------------------------------------------- timing
m = Mod()
m.console("vsShot", "static", "dur=1")
m.run(3.2)
m.console("vsShot", "static", "dur=1")
m.run(3.2)
m.console("vsShot", "flyby", "dur=2")
m.console("vsShot", "pov", "dur=1")
m.run(8)
segs = counts(m)
starts = [n for k, c, n in segs if k == "start"]
endn = [n for k, c, n in segs if k == "end"]
check(abs(starts[0] - 180) <= 1 and abs(starts[2] - 96) <= 1 and abs(starts[3] - 48) <= 1,
      f"CLIP-020 START card 3.0 s first in a run, 1.6 s later, 0.8 s before pov ({starts})")
check(all(abs(n - 27) <= 1 for n in endn), f"CLIP-021 END card 0.45 s ({endn})")
cl = m.clips()
fly = [m.frames[i][2] for i in range(cl[2][1], cl[2][2] + 1)]
steps = [math.dist(fly[i][:3], fly[i + 1][:3]) for i in range(len(fly) - 1)]
check(abs(len(fly) / 60 - 2) < 0.05 and max(steps) - min(steps) < 1e-6 and steps[0] > 0,
      f"CLIP-021 the roll lasts dur, the camera moving with the easing (linear: even steps) ({len(fly)} frames)")
seg_after = m.segments()
check(seg_after[-1][0] == "end" and m.VS.run is None, "CLIP-021 after the END card the next clip, then the run is over")

m = Mod()
m.console("vsShot", "follow", "dur=0")
m.run(40, record=False)
rolling = m.VS.clip is not None and m.VS.clip.state == "roll"
m.console("vsStop")
m.run(1, record=False)
m.console("vsShot", "follow", "dur=0", "max=2")
m.run(7, record=False)
lst, _ = m.manifest()
check(rolling and m.VS.run is None and abs(float(lst[-1]["duration"]) - 2) < 0.05,
      f"CLIP-022 until stopped: still rolling after 40 s, ends with vsStop; max=2 ends it at 2 s ({lst[-1]['duration']})")

m = Mod()
m.console("vsShot", "static", "dur=1")
for _ in range(60 * 5):
    m.T.now = m.T.now + 1 / 60
    m.G.Gui.update()
check(m.VS.run is None and len(m.manifest()[0]) == 1, "CLIP-023 the clip goes on from the GUI's update alone (a menu open)")

# ---------------------------------------------------------------- camera, HUD and player
m = Mod()
m.console("vsShot", "static", "dur=1", "fov=30")
cam = m.VS.camera
node = m.T.nodes[cam]
pos, fov = m.VS.poseWorld(m.VS, m.VS.clip, 0, m.VS.frameOf(m.VS, m.VS.clip.subject))
pos = lua_list(pos)
look = [pos[0] - pos[3], pos[1] - pos[4], pos[2] - pos[5]]
check(m.G.g_cameraManager.cams[cam] is True and (node.x, node.y, node.z) == tuple(pos[:3])
      and lua_list(node.dir) == look and abs(node.fov - math.radians(30)) < 1e-9,
      "CLIP-030 the camera at the pose, looking at the look point, with the clip's field of view")
m.run(5, record=False)
m.console("vsShot", "static", "dur=1")
check(m.VS.camera == cam and abs(m.T.nodes[cam].fov - math.radians(40)) < 1e-9,
      "CLIP-030 one camera, made once; 40 degrees by default")
m.run(5, record=False)
m = Mod()
m.console("vsShot", "ui", "dur=1")
m.run(0.3)
hud_ui = m.T.hud.visible
m.run(3)
m.console("vsShot", "pov", "dur=1")
m.run(0.3)
hud_pov = m.T.hud.visible
m.run(3)
check(hud_ui is True and hud_pov is False and all(f[2] is None for f in m.frames),
      "CLIP-031 ui keeps the HUD, pov hides it; the mod's camera never takes over")

m = Mod()
m.console("vsShot", "static", "dur=2", "keys=lalt+i,pause", "at=1", "keys2=esc", "at2=1.5", "run=vsFov:30", "at3=0.2")
m.run(3 + 0.9, record=False)
early = [l for l in m.logs() if "keys:" in l]
m.run(0.3, record=False)
mid = [l for l in m.logs() if "keys:" in l]
m.run(5, record=False)
keys = [l for l in m.logs() if "keys:" in l]
check(early == [] and mid == ["[VideoStudio] keys: lalt+i pause"] and keys == mid + ["[VideoStudio] keys: esc"],
      f"CLIP-034 keys= logged once at its time, keys2= at at2= ({keys})")
check(m.VS.fov == 30 and any("vsFov:30 -> Field of view: 30 degrees" in l for l in m.logs()),
      "CLIP-034 run= runs a console command during the clip and logs its answer")

# ---------------------------------------------------------------- stopping
m = Mod()
check(m.console("vsStop") == "Nothing running", "CLIP-040 nothing going: Nothing running")
m.console("vsShot", "static", "dur=5")
m.console("vsShot", "orbit", "dur=5")
m.run(1, record=False)
r = m.console("vsStop")
check(r == "Stopped" and m.VS.run is None and len(lua_list(m.VS.queue)) == 0 and not m.manifest()[0],
      "CLIP-040 before it rolls: Stopped, the clip dropped, the queue cleared, the run over")
m.console("vsShot", "static", "dur=5")
m.console("vsShot", "orbit", "dur=5")
m.run(4, record=False)
r = m.console("vsStop")
m.run(1)
lst, _ = m.manifest()
check(r == "Stopping: the clip ends now" and m.frames[0][0] == "end" and m.VS.run is None
      and [c["shot"] for c in lst] == ["static"], "CLIP-040 while rolling: the END card at once, the queued orbit never plays")
m = Mod()
m.console("vsShot", "static", "dur=1")
m.run(4.2, record=False)
state = m.VS.clip.state if m.VS.clip is not None else None
r = m.console("vsStop")
m.run(1, record=False)
lst, _ = m.manifest()
check(state == "end" and r == "Stopping: the clip ends now" and m.VS.run is None and [c["shot"] for c in lst] == ["static"],
      f"CLIP-040 while its END card shows: the clip ends the usual way and is kept in the clip list ({state}, {r})")

# ---------------------------------------------------------------- the clip list
m = Mod()
m.console("vsShot", "orbit", "dur=2")
m.run(7)
lst, root = m.manifest()
path = [p for p in m.T.xmlSaved.keys() if "_clips_" in p][0]
check(path == "C:/profile/modSettings/FS25_VideoStudio/FS25_RopaTiger6S_ProEdition/_clips_20261120_120000.xml"
      and m.T.folders["C:/profile/modSettings/FS25_VideoStudio/FS25_RopaTiger6S_ProEdition/"],
      f"LIST-001 the clip list's path, its folder made ({path})")
c = lst[0]
check(c["n"] == "1" and c["code"] == "1" and c["shot"] == "orbit" and c["args"] == "orbit dur=2"
      and abs(float(c["duration"]) - 2) < 0.03 and len(c["duration"].split(".")[1]) == 3
      and c["what"] == "Tiger 6S" and c["mod"] == "FS25_RopaTiger6S_ProEdition" and c["light"] == "game"
      and c["hour"] == "8.00" and c["fov"] == "40.0" and c["blocked"] == "0" and c["hud"] == "false"
      and c["description"] == "360 degree orbit" and "color" not in c, f"LIST-011 every attribute of a clip ({c})")
check(root == {"mod": "FS25_RopaTiger6S_ProEdition", "what": "Tiger 6S", "stamp": "20261120_120000",
               "version": "0.1.0.0", "map": "Riverbend Springs"}, f"LIST-010 the list's root ({root})")
m.T.date = "20261120_130000"
m.console("vsLight", "golden")
m.console("vsShot", "ui", "dur=1", "hud=1")
m.run(4)
c = m.manifest()[0][0]
check(c["light"] == "golden" and c["hour"] == "18.50" and c["hud"] == "true", "LIST-011 light preset, hour and hud")
m.console("vsFolder", "My Mod!")
m.T.date = "20261120_140000"
m.console("vsShot", "static", "dur=1")
m.run(6)
check(any(p.endswith("/FS25_VideoStudio/My_Mod_/_clips_20261120_140000.xml") for p in m.T.xmlSaved.keys()),
      "LIST-002 vsFolder's folder, other characters as _")
b = Mod()
b.L("T.tiger.customEnvironment = nil")
b.console("vsShot", "static", "dur=1")
b.run(5)
check(any("/FS25_VideoStudio/basegame/_clips_" in p for p in b.T.xmlSaved.keys()), "LIST-002 a game machine: basegame")
e = Mod()
e.L("g_localPlayer.vehicle = nil; g_currentMission.vehicleSystem.vehicles = {}")
e.console("vsShot", "pov", "dur=1")
e.run(4)
check(any("/FS25_VideoStudio/misc/_clips_" in p for p in e.T.xmlSaved.keys()), "LIST-002 nothing framed: misc")
e = Mod()
e.L("g_localPlayer.vehicle = nil; g_currentMission.vehicleSystem.vehicles = {}")
e.console("vsFolder", "FS25_Filmed")
e.console("vsShot", "pov", "dur=1")
e.run(4)
lst, root = e.manifest()
check(lst and lst[0]["what"] == "own camera" and lst[0]["mod"] == "FS25_Filmed" and root["mod"] == "FS25_Filmed",
      f"LIST-011 a pov clip with no subject: what is own camera, mod the run's ({lst[:1]})")
s = Mod()
s.console("vsShot", "static", "dur=5")
s.run(1, record=False)
s.console("vsStop")
check(not [p for p in s.T.xmlSaved.keys() if "_clips_" in p], "LIST-003 a run that finished no clip writes no list")

# ---------------------------------------------------------------- quiet
QSTUB = """
T.calls = {}
local names = { "renderText", "renderOverlay", "drawFilledRect", "drawDebugLine", "drawDebugPoint", "drawDebugTriangle",
    "drawDebugArrow", "drawDebugAreaRectangle", "renderText3D", "renderTextAtWorldPosition" }
T.qnames = names
for _, n in ipairs(names) do
    local f = function() T.calls[n] = (T.calls[n] or 0) + 1 end
    if n == "drawFilledRect" then
        local base = getmetatable(_G).__index.drawFilledRect
        f = function(...) T.calls[n] = (T.calls[n] or 0) + 1; base(...) end
        getmetatable(_G).__index.drawFilledRect = f
    else
        _G[n] = f
    end
end
FS25_Other = { renderText = function() T.calls.other = (T.calls.other or 0) + 1 end }
T.otherOwn = FS25_Other.renderText
FS25_Meta = setmetatable({}, { __index = { drawDebugLine = function() T.calls.deep = (T.calls.deep or 0) + 1 end } })
FS25_AutoDrive = { ADDrawingManager = {} }
for _, n in ipairs({ "addLineTask", "addArrowTask", "addSmallSphereTask", "addMarkerTask", "addCrossTask", "addSphereTask" }) do
    FS25_AutoDrive.ADDrawingManager[n] = function() T.calls[n] = (T.calls[n] or 0) + 1 end
end
g_modManager.getActiveMods = function() return { { modName = "FS25_VideoStudio" }, { modName = "FS25_Other" },
    { modName = "FS25_Meta" }, { modName = "FS25_AutoDrive" }, { modName = "FS25_Filmed" } } end
FS25_Filmed = setmetatable({}, { __index = _G })
"""
CALL_ALL = """
T.calls = {}
for _, n in ipairs(T.qnames) do _G[n](0, 0, 1, 1, 1, 1, 1, 1) end
FS25_Other.renderText(); FS25_Meta.drawDebugLine()
for n, f in pairs(FS25_AutoDrive.ADDrawingManager) do f() end
FS25_Filmed.renderText()
"""
q = Mod(extra=QSTUB)
q.console("vsShot", "static", "dur=1")
q.run(0.5, record=False)
q.L(CALL_ALL)
calls = dict(q.T.calls)
check(calls == {}, f"QUIET-001 QUIET-002 every drawing function muted: global, mod environments, behind metatables, AutoDrive ({calls})")
q.run(5, record=False)
q.L(CALL_ALL)
calls = dict(q.T.calls)
check(len(calls) == 10 + 2 + 6 - 1 + 1 and calls.get("renderText") == 2 and calls.get("other") == 1 and calls.get("deep") == 1
      and q.E("FS25_Other.renderText == T.otherOwn"), f"QUIET-003 everything back after the run ({calls})")
q.VS.setQuiet(q.VS, True)
q.VS.update(q.VS, 16)
q.L(CALL_ALL)
check(q.VS.muted is None and q.T.calls.renderText == 2, "QUIET-003 a frame without a run never leaves anything muted")

q = Mod(extra=QSTUB)
q.console("vsFolder", "FS25_Filmed")
q.console("vsShot", "ui", "dur=1", "keep=FS25_Meta")
q.run(0.5, record=False)
q.L(CALL_ALL)
calls = dict(q.T.calls)
check(calls.get("renderText") == 2 and calls.get("drawDebugLine") == 1 and calls.get("deep") == 1 and "other" not in calls
      and not any(k.startswith("add") for k in calls),
      f"QUIET-010 HUD clip with vsFolder: the game, the filmed and the kept mod draw; the others and AutoDrive don't ({calls})")
q.run(5, record=False)
q.console("vsShot", "ui", "dur=1", "keep=FS25_AutoDrive")
q.run(0.5, record=False)
q.L(CALL_ALL)
check(q.T.calls.addLineTask == 1 and q.T.calls.other is None, "QUIET-010 keep=FS25_AutoDrive keeps AutoDrive's drawing")
q.run(5, record=False)
q.console("vsFolder")
q.console("vsShot", "ui", "dur=1")
q.run(0.5, record=False)
q.L(CALL_ALL)
check(q.VS.muted is None and q.T.calls.other == 1 and q.T.calls.addLineTask == 1, "QUIET-011 a HUD clip without vsFolder mutes nothing")
q.run(5, record=False)

q = Mod(extra=QSTUB)
r_off = q.console("vsQuiet", "off")
q.console("vsShot", "static", "dur=1")
q.run(0.5, record=False)
q.L(CALL_ALL)
off_calls = q.T.calls.renderText
q.run(5, record=False)
r_tog = q.console("vsQuiet")
check(r_off == "Other mods' drawing during clips: shown" and off_calls == 2 and q.VS.muted is None
      and r_tog == "Other mods' drawing during clips: hidden" and q.console("vsQuiet", "on").endswith("hidden"),
      "QUIET-020 vsQuiet off: nothing muted; empty toggles")
g = Mod(extra="""T.adCalls = 0
ADDrawingManager = { addLineTask = function() T.adCalls = T.adCalls + 1 end }""")
g.console("vsShot", "static", "dur=1")
g.run(0.5, record=False)
g.L("ADDrawingManager.addLineTask()")
during = g.T.adCalls
g.run(5, record=False)
g.L("ADDrawingManager.addLineTask()")
check(during == 0 and g.T.adCalls == 1, "QUIET-002 AutoDrive's drawing manager as a global is muted too, and back after")

done()
