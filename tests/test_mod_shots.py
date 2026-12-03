"""The 20 shots, their options and the showcase sets (SHOT).

    python tests/test_mod_shots.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

m = Mod()
VS = m.VS
SHOTS = VS.SHOTS


def opts(*words):
    return VS.parseOptions(VS, m.lua.table(*words))


def clip(shot, *words):
    return VS.makeClip(VS, shot, opts(*words))


def pose(t):
    return {k: t[k] for k in t.keys()} if t is not None else {}


# ---------------------------------------------------------------- the shots
order = ["orbit", "arc", "pushin", "pullback", "crane", "drone", "topdown", "front", "rear", "flyby", "pass", "static",
         "timelapse", "follow", "side", "lead", "flypast", "pov", "ui", "colors"]
check(lua_list(VS.SHOT_ORDER) == order and sorted(SHOTS.keys()) == sorted(order), "SHOT-001 20 shots in this order")
lengths = {"orbit": (16, "sine"), "arc": (9, "sine"), "pushin": (8, "out"), "pullback": (9, "inout"), "crane": (9, "sine"),
           "drone": (12, "sine"), "topdown": (9, "sine"), "front": (7, "out"), "rear": (8, "sine"), "flyby": (8, "linear"),
           "pass": (9, "linear"), "static": (8, "linear"), "timelapse": (12, "linear"), "follow": (12, "linear"),
           "side": (10, "linear"), "lead": (10, "linear"), "flypast": (10, "linear"), "pov": (10, None), "ui": (8, None),
           "colors": (3, "linear")}
got = {s: (SHOTS[s].dur, SHOTS[s].ease) for s in order}
check(got == lengths, f"SHOT-002 each shot's default length and easing ({ {k: v for k, v in got.items() if lengths[k] != v} })")
check(clip("pov").ease == "sine" and clip("orbit").dur == 16 and clip("orbit").ease == "sine",
      "SHOT-002 a clip takes its shot's length and easing (sine when the shot has none)")
moves = {
    "orbit": ({"a": 35, "e": 14, "d": 1.0}, {"a": 395}),
    "arc": ({"a": 15, "e": 4, "d": 0.95}, {"a": 70}),
    "pushin": ({"a": 35, "e": 9, "d": 1.75}, {"d": 1.0}),
    "pullback": ({"a": 28, "e": 6, "d": 0.42, "lz": 0.7, "ly": 0.15}, {"a": 40, "e": 12, "d": 1.1, "lz": 0, "ly": 0}),
    "crane": ({"a": 30, "e": 2, "d": 1.0}, {"e": 40, "d": 1.25}),
    "drone": ({"a": -25, "e": 52, "d": 2.5}, {"a": 65, "e": 36, "d": 1.45}),
    "topdown": ({"a": 0, "e": 84, "d": 1.45}, {"a": 40, "d": 1.05}),
    "front": ({"a": 0, "e": 3, "d": 1.6}, {"d": 0.95}),
    "rear": ({"a": 150, "e": 10, "d": 1.0}, {"a": 210}),
    "static": ({"a": 35, "e": 12, "d": 1.0}, {}),
    "timelapse": ({"a": 35, "e": 14, "d": 1.15}, {"d": 1.05}),
}
bad = [s for s, (f, t) in moves.items() if pose(SHOTS[s]["from"]) != f or pose(SHOTS[s].to) != t]
check(not bad and moves["orbit"][1]["a"] - moves["orbit"][0]["a"] == 360, f"SHOT-003 the moves' start and end poses ({bad})")
check(pose(SHOTS.flyby["from"]) == {"a": 90, "e": 8, "d": 1.0, "sz": 0.9} and pose(SHOTS.flyby.to) == {"sz": -0.9}
      and pose(SHOTS["pass"]["from"]) == {"a": 90, "e": 10, "d": 0.5, "sz": 0.55, "st": 1} and pose(SHOTS["pass"].to) == {"sz": -0.55},
      "SHOT-004 flyby slides along the left side, pass closer with the look point")
# flyby looks at the middle, pass's look point slides along
c = clip("flyby")
c.subject, c.D = m.lua.table(half=m.lua.table(2, 2, 5)), 10
q0 = VS.poseAt(VS, c, 0)
cx, cy, cz, tx, ty, tz = VS.poseLocal(VS, c, q0)
c2 = clip("pass")
c2.subject, c2.D = c.subject, 10
cx2, _, cz2, tx2, _, tz2 = VS.poseLocal(VS, c2, VS.poseAt(VS, c2, 0))
check(abs(cz - 9) < 1e-9 and tz == 0 and abs(tz2 - 5.5) < 1e-9 and abs(cz2 - tz2) < 1e-9 and cx > 0,
      f"SHOT-004 flyby looks at the middle ({tz}), pass's look point slides with it ({tz2})")
check(pose(SHOTS.follow["from"]) == {"a": 180, "e": 15, "d": 1.2} and SHOTS.follow.smooth == 0.45
      and pose(SHOTS.side["from"]) == {"a": 90, "e": 6, "d": 1.05} and SHOTS.side.smooth == 0.35
      and pose(SHOTS.lead["from"]) == {"a": 22, "e": 8, "d": 1.25} and SHOTS.lead.smooth == 0.45
      and SHOTS.flypast.tripod is True and clip("follow").smooth == 0.45,
      "SHOT-005 follow, side, lead with their camera lag; flypast on a tripod")
check(clip("pov").own is True and clip("ui").own is True and clip("ui").hud is True and not clip("pov").hud
      and not clip("orbit").own, "SHOT-006 pov and ui film the player's own camera; ui keeps the HUD")
E = VS.EASES
vals = {n: [E[n](t) for t in (0, 0.25, 0.5, 1)] for n in ("linear", "sine", "inout", "out", "in", "smooth")}
expect = {"linear": [0, 0.25, 0.5, 1], "sine": [0, 0.5 - 0.5 * math.cos(math.pi / 4), 0.5, 1],
          "inout": [0, 4 * 0.25 ** 3, 0.5, 1], "out": [0, 1 - 0.75 ** 3, 0.875, 1], "in": [0, 0.25 ** 3, 0.125, 1],
          "smooth": [0, 0.25 ** 3 * (0.25 * (0.25 * 6 - 15) + 10), 0.5, 1]}
check(all(all(abs(a - b) < 1e-9 for a, b in zip(vals[n], expect[n])) for n in expect),
      f"SHOT-007 the six easings ({vals})")
check(clip("orbit", "ease=wobble").ease == "sine", "SHOT-007 an unknown easing is sine")

# ---------------------------------------------------------------- options
o = opts("DUR=5", "side=right", "nokey", "a0=10", "keys2=lalt+i", "ab12=3", "x=1.5", "help=0")
check(o.dur == 5 and o.side == "right" and o.a0 == 10 and o.keys2 == "lalt+i" and o.x == 1.5 and o.help == 0
      and o.nokey is None and o.ab12 is None and len(list(o.keys())) == 6,
      f"SHOT-010 key=value words, keys in lower case, numbers as numbers ({dict(o)})")
c = clip("follow", "dur=until")
c2 = clip("follow", "dur=0", "max=5000")
check(c.untilStopped and c.dur == 300 and c2.dur == 1800 and clip("orbit", "dur=7").dur == 7,
      "SHOT-011 dur=until like dur=0 (300 s), never more than 1800 s")
c = clip("orbit", "angle=100")
check(c["from"].a == 100 and c.to.a == 460 and c.fixedAngle, "SHOT-012 angle= moves start and end, fixes the angle")
c = clip("arc", "deg=200")
c2 = clip("arc", "deg=200", "dir=-1")
check(c.to.a == 215 and c2.to.a == -185, "SHOT-012 deg= the turn from the start, dir=-1 the other way")
check(clip("arc", "side=left")["from"].a == 15 and clip("arc", "side=right")["from"].a == -15
      and clip("drone", "side=left")["from"].a == 25 and clip("drone", "side=left").to.a == -65
      and clip("drone", "side=right")["from"].a == -25, "SHOT-013 side= mirrors the move onto that side only when needed")
c = clip("crane", "elev=10", "dist=2", "height=3", "fov=25")
check(c["from"].e == 10 and c.to.e == 48 and c["from"].d == 2.0 and c.to.d == 2.5 and c["from"].h == 3 and c.fov == 25,
      "SHOT-014 elev= moves both elevations, dist= multiplies both distances, height=, fov=")
c = clip("static", "height=3")
c.subject, c.D = m.lua.table(half=m.lua.table(1, 1, 1)), 10
c0 = clip("static")
c0.subject, c0.D = c.subject, 10
y_up = VS.poseLocal(VS, c, VS.poseAt(VS, c, 0))[1] - VS.poseLocal(VS, c0, VS.poseAt(VS, c0, 0))[1]
check(abs(y_up - 3) < 1e-9, f"SHOT-014 height= lifts the camera by that many meters ({y_up})")
m.console("vsFov", "30")
f_vs = clip("orbit").fov
m.console("vsFov")
check(f_vs == 30 and clip("orbit").fov == 40 and clip("orbit", "fov=22").fov == 22, "SHOT-014 fov: the clip's, else vsFov's, else 40")
c = clip("pushin", "e0=5", "e1=50", "fov1=20", "lz0=0.3", "d1=0.7")
check(c["from"].e == 5 and c.to.e == 50 and c.to.fov == 20 and c["from"].lz == 0.3 and c.to.d == 0.7 and not c.fixedAngle,
      "SHOT-015 raw pose keys set the start (0) or end (1) value")
check(clip("orbit", "a0=10").fixedAngle and clip("orbit", "a1=10").fixedAngle and clip("orbit", "angle=5").fixedAngle
      and clip("orbit", "side=left").fixedAngle and not clip("orbit", "deg=90").fixedAngle and not clip("orbit").fixedAngle,
      "SHOT-016 angle=, side=, a0= and a1= fix the angle; nothing else does")
c = clip("orbit", "ease=in", "smooth=1.5", "hud=1")
check(c.ease == "in" and c.smooth == 1.5 and c.hud is True and not clip("orbit").hud, "SHOT-017 ease=, smooth=, hud=1")
t = clip("timelapse")
t2 = clip("timelapse", "from=8", "to=10")
col = clip("colors")
col2 = clip("colors", "max=4", "config=rimColor")
check(lua_list(t.hours) == [6, 21] and lua_list(t2.hours) == [8, 10] and col.maxColors == 12 and col.config is None
      and col2.maxColors == 4 and col2.config == "rimColor", "SHOT-018 timelapse from/to (6..21), colors max (12) and config")
r = m.console("vsShot", "nosuch", "dur=3")
r2 = m.console("vsShot")
check(r == "No shot called nosuch: vsShots lists them" and VS.run is None and len(lua_list(VS.queue)) == 0
      and r2 == "vsShot <shot> [options]: vsShots lists the shots", f"SHOT-019 unknown shot and no shot ({r}; {r2})")
before = len(m.logs())
r = m.console("vsShots")
lines = m.logs()[before:]
check(r == "20 shots listed in the log" and len(lines) == 21 and lines[0] == "[VideoStudio] orbit       16 s  360 degree orbit"
      and lines[19].startswith("[VideoStudio] colors       3 s") and "dur=0: until vsStop" in lines[20],
      f"SHOT-020 vsShots logs every shot and the options ({lines[:1]})")

# ---------------------------------------------------------------- showcases
def queued(mm):
    return [mm.VS.clip.text] + [q.text for q in lua_list(mm.VS.queue)]


sets = {"vehicle": ["pushin", "orbit", "pullback", "arc", "crane", "flyby", "rear", "drone"],
        "quick": ["pushin", "orbit", "arc", "drone"],
        "building": ["pushin e0=8 d0=1.5 d1=0.9", "orbit e0=12 dist=0.95 dur=20", "arc dist=0.9", "crane e1=30",
                     "flyby e0=8 dist=0.9", "drone d0=1.6 d1=1.15 e0=38 e1=28"],
        "work": ["follow", "side", "lead", "flypast", "side angle=-90", "drone"]}
for name, want in sets.items():
    s = Mod()
    r = s.console("vsShowcase", name)
    check(r == f"Showcase {name}: {len(want)} clips" and queued(s) == want, f"SHOT-030 vsShowcase {name}: {queued(s)}")
s = Mod()
s.console("vsShowcase")
veh = queued(s)
b = Mod()
b.L("""
g_localPlayer.vehicle = nil
g_currentMission.vehicleSystem.vehicles = {}
local bnode = T.newNode(95, 100, 45)
g_currentMission.placeableSystem.placeables = { { rootNode = bnode, getName = function() return "Barn" end } }
""")
b.console("vsShowcase")
check(veh == sets["vehicle"] and queued(b) == sets["building"], "SHOT-031 no set: building for a building, else vehicle")
r = s.console("vsShowcase", "nope")
check(r == "Showcases: building, quick, vehicle, work", f"SHOT-032 unknown set ({r})")

# anchor=world: the moves stay where the machine stood; without it they go with the machine
def drive(anchor):
    a = Mod()
    a.console("vsShot", "static", "dur=2", *(["anchor=world"] if anchor else []))
    a.run(3.2, record=False)
    cam0 = a.T.nodes[a.VS.camera]
    before = (cam0.x, cam0.y, cam0.z, cam0.dir[1], cam0.dir[2], cam0.dir[3])
    a.T.nodes[a.T.tiger.rootNode].z = a.T.nodes[a.T.tiger.rootNode].z + 20
    a.run(0.5, record=False)
    cam = a.T.nodes[a.VS.camera]
    return before, (cam.x, cam.y, cam.z, cam.dir[1], cam.dir[2], cam.dir[3])


b0, b1 = drive(True)
f0, f1 = drive(False)
check(math.dist(b0, b1) < 1e-6 and abs((f1[2] - f0[2]) - 20) < 1e-6,
      f"SHOT-021 anchor=world: the camera and its look point stay where the machine stood when it drives on 20 m (without it the camera goes along) ({b0} -> {b1})")

done()
