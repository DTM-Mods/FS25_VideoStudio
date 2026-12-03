"""The subject, its box, the distance, things in the way, the sun (FRAME); moving machines and the time-lapse (WORK).

    python tests/test_mod_framing.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

VEH = """
function T.vehicle(name, x, z, mod, w, l, h)
    local node = T.newNode(x, 100, z)
    local v = { rootNode = node, components = { { node = node } }, size = { width = w or 3, length = l or 6, height = h or 3 },
                customEnvironment = mod, configFileName = name .. ".xml" }
    function v:getName() return name end
    function v:getRootVehicle() return self.root or self end
    function v:getChildVehicles() return self.children or { self } end
    return v
end
"""


def corners_span(s):
    w = lua_list(s.worldCorners)
    xs, ys, zs = [lua_list(c)[0] for c in w], [lua_list(c)[1] for c in w], [lua_list(c)[2] for c in w]
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


# ---------------------------------------------------------------- the subject
m = Mod(extra=VEH)
m.L("""
g_localPlayer.vehicle = nil
T.near = T.vehicle("Near tractor", 95, 45, nil)          -- the game's, 7 m away
T.far = T.vehicle("Mod harvester", 120, 40, "FS25_X")     -- a mod's, 32 m away
T.pallet = T.vehicle("Pallet", 91, 40, "FS25_P"); T.pallet.isPallet = true
T.noCfg = T.vehicle("No config", 90, 41, "FS25_Q"); T.noCfg.configFileName = nil
g_currentMission.vehicleSystem.vehicles = { T.near, T.far, T.pallet, T.noCfg }
""")
check(m.VS.getSubject(m.VS).what == "Mod harvester", "FRAME-001 on foot: a mod's vehicle wins over a game's up to 50 m further")
m.L("T.far.customEnvironment = nil")
check(m.VS.getSubject(m.VS).what == "Near tractor", "FRAME-001 on foot: the nearest vehicle (pallets and no config left out)")
m.L("""T.near.isPallet = true; T.far.isPallet = true
g_currentMission.placeableSystem.placeables = { { rootNode = T.newNode(150, 100, 100), getName = function() return "Shed" end },
    { rootNode = T.newNode(250, 100, 300), getName = function() return "Far silo" end } }""")
check(m.VS.getSubject(m.VS).what == "Shed" and m.VS.getSubject(m.VS).kind == "building",
      "FRAME-001 no vehicle within 40 m: the nearest building within 150 m")
m.L("T.v45 = T.vehicle('Mod at 45 m', 135, 40, 'FS25_Y'); table.insert(g_currentMission.vehicleSystem.vehicles, T.v45)")
at45 = m.VS.getSubject(m.VS).what
m.L("T.v39 = T.vehicle('Mod at 39 m', 129, 40, 'FS25_Y'); table.insert(g_currentMission.vehicleSystem.vehicles, T.v39)")
at39 = m.VS.getSubject(m.VS).what
m.L("T.v45.isPallet = true; T.v39.isPallet = true")
check(at45 == "Shed" and at39 == "Mod at 39 m", f"FRAME-001 a vehicle 45 m away is past 40 m (the building); one 39 m away is filmed ({at45}, {at39})")
m.L("g_currentMission.placeableSystem.placeables[1].rootNode = T.newNode(300, 100, 300)")
check(m.VS.getSubject(m.VS) is None, "FRAME-001 nothing within 40 m / 150 m: no subject")
m.L("g_localPlayer.vehicle = T.tiger")
check(m.VS.getSubject(m.VS).what == "Tiger 6S", "FRAME-001 sitting in a vehicle: that one")
m.console("vsTarget", "Far silo")
check(m.VS.getSubject(m.VS).what == "Far silo", "FRAME-001 the target wins over what you sit in")

m = Mod(extra=VEH)
m.L("""
T.tractor = T.vehicle("Tractor", 100, 50, nil, 3, 5, 3)
T.header = T.vehicle("Header", 100, 56, "FS25_Header", 9, 2, 2); T.header.root = T.tractor
T.wagon = T.vehicle("Wagon", 100, 40, nil, 3, 6, 3); T.wagon.root = T.tractor
T.tractor.children = { T.tractor, T.header, T.wagon }
g_localPlayer.vehicle = T.tractor
g_currentMission.vehicleSystem.vehicles = { T.tractor, T.header, T.wagon }
""")
s = m.VS.getSubject(m.VS)
(x0, x1), _, (z0, z1) = corners_span(s)
check(len(lua_list(s.group.list)) == 3 and x0 <= 95.5 and x1 >= 104.5 and z0 <= 37 and z1 >= 57,
      f"FRAME-002 the tractor with everything hitched is framed together (x {x0}..{x1}, z {z0}..{z1})")
check(s.what == "Header" and s.mod == "FS25_Header", "FRAME-003 sitting in it: named after the hitched machine from a mod")
m.L("T.tractor.customEnvironment = 'FS25_T'")
check(m.VS.getSubject(m.VS).what == "Header", "FRAME-003 a modded implement still wins over a modded root")
m.L("T.header.customEnvironment = nil; T.wagon.customEnvironment = nil")
check(m.VS.getSubject(m.VS).what == "Tractor" and m.VS.getSubject(m.VS).mod == "FS25_T", "FRAME-003 no modded implement: the root")
m.L("T.tractor.customEnvironment = nil")
check(m.VS.getSubject(m.VS).mod == "basegame", "FRAME-003 a game machine's mod is basegame")
m.L("T.header.customEnvironment = 'FS25_Header'")
m.console("vsTarget", "Wagon")
check(m.VS.getSubject(m.VS).what == "Wagon", "FRAME-003 a target vehicle is named after itself")

# ---------------------------------------------------------------- how far back
m = Mod(extra=VEH)
s = m.lua.table(corners=m.lua.table(*[m.lua.table(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]))
d = m.VS.fitDistance(m.VS, s, 0, 0, 40)
want = 1 + 1 / (math.tan(math.radians(20)) * 0.74)
tiny = m.lua.table(corners=m.lua.table(m.lua.table(0.05, 0.05, 0.05)))
check(abs(d - want) < 1e-9 and m.VS.fitDistance(m.VS, tiny, 30, 10, 40) == 3,
      f"FRAME-010 a 2 m cube head-on fills 74% of the picture height ({d:.3f} m); never closer than 3 m")
m.L("""
T.bare = T.vehicle("Bare", 0, 0, nil); T.bare.size = nil
T.box = T.vehicle("Box", 0, 0, nil, 2, 4, 3); T.box.size.widthOffset, T.box.size.lengthOffset, T.box.size.heightOffset = 1, 2, 0.5
""")
bare = [lua_list(c) for c in lua_list(m.VS.boxCorners(m.VS, m.T.bare))]
box = [lua_list(c) for c in lua_list(m.VS.boxCorners(m.VS, m.T.box))]
span = lambda pts, i: (min(p[i] for p in pts), max(p[i] for p in pts))
check(span(bare, 0) == (-1.5, 1.5) and span(bare, 2) == (-2, 2) and span(bare, 1) == (100, 103)
      and span(box, 0) == (0, 2) and span(box, 2) == (0, 4) and span(box, 1) == (100.5, 103.5),
      "FRAME-011 the size box with its offsets; 3 x 4 x 3 m without one")
m.L("""
T.wide = T.vehicle("Wide", 0, 0, nil, 3, 4, 2)
local a, b = T.newNode(-6, 100, 0), T.newNode(6, 100, 0)
T.wide.spec_workArea = { workAreas = { { start = a, width = b, height = T.newNode(-6, 100, 1) } } }
T.wide.components = { { node = T.wide.rootNode }, { node = T.newNode(0, 100, -5) } }
T.unfolded = true
function T.wide:getIsUnfolded() return T.unfolded end
""")
pts = [lua_list(p) for p in lua_list(m.VS.reachPoints(m.VS, m.T.wide))]
m.L("T.unfolded = false")
folded = [lua_list(p) for p in lua_list(m.VS.reachPoints(m.VS, m.T.wide))]
check(span(pts, 0) == (-6, 6) and span(pts, 1) == (100, 102) and [-6, 100, 1] in pts and [0, 100, -5] in pts
      and span(folded, 0) == (0, 0) and len(folded) == 4,
      "FRAME-011 unfolded work areas (and 2 m above them, the machine's height) and every component; folded only the components")
m = Mod()
m.console("vsShot", "drone", "dur=2")
c = m.VS.clip
ds = [m.VS.fitDistance(m.VS, c.subject, q.a or 0, q.e or 0, q.fov or c.fov) for q in
      (m.VS.poseAt(m.VS, c, i / 8) for i in range(9))]
check(abs(c.D - max(ds)) < 1e-9 and max(ds) - min(ds) > 0.5, f"FRAME-012 one distance: the widest of 9 poses ({c.D:.2f}, {min(ds):.2f}..)")
m.run(6, record=False)
m.console("vsShot", "crane", "e0=-25", "dur=1")
m.run(3.5)
low = min(f[2][1] for f in m.frames if f[2] is not None)
check(abs(low - 100.7) < 1e-6, f"FRAME-013 the camera stays 0.7 m above the ground ({low:.2f})")
m.run(3, record=False)
m.frames.clear()
m.console("vsShot", "static", "dur=2")


def nudge():
    n = m.T.nodes[m.T.tiger.rootNode]
    n.z = n.z + 0.05


m.run(5.4, each=nudge)
roll = [f[2] for f in m.frames if f[2] is not None and f[0] is None]
off = [p[2] - z for p, z in zip(roll, [m.T.nodes[m.T.tiger.rootNode].z] * len(roll))]
check(len(roll) > 100 and abs((roll[-1][2] - roll[0][2]) - 0.05 * (len(roll) - 1)) < 1e-6,
      "FRAME-014 the box goes with the machine: the camera moves as the machine drives")
m.run(3, record=False)

# ---------------------------------------------------------------- buildings
B = """
T.children, T.spheres = {}, {}
function getNumOfChildren(n) return #(T.children[n] or {}) end
function getChildAt(n, i) return T.children[n][i + 1] end
function getShapeWorldBoundingSphere(n) local s = T.spheres[n]; if s then return s[1], s[2], s[3], s[4] end return 0, 0, 0, 0 end
function T.building(name, x, z)
    local b = { rootNode = T.newNode(x, 100, z), spec_placement = { testAreas = {} } }
    function b:getName() return name end
    return b
end
function T.area(b, x0, z0, x1, z1, y1)
    table.insert(b.spec_placement.testAreas, { startNode = T.newNode(x0, 100, z0), endNode = T.newNode(x1, y1 or 100, z1) })
end
"""
m = Mod(extra=B)
m.L("T.flat = T.building('Flat', 500, 500); T.area(T.flat, 488, 485, 512, 515)")
_, (y0, y1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.flat))
m.L("T.tall = T.building('Tall', 0, 0); T.area(T.tall, -5, -5, 5, 5); local k = T.newNode(); T.children[T.tall.rootNode] = { k }; T.spheres[k] = { 0, 150, 0, 60 }")
_, (t0, t1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.tall))
m.L("T.small = T.building('Small', 0, 0); T.area(T.small, -2, -2, 3, 3)")
_, (sy0, sy1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.small))
check(abs(y1 - y0 - 13.5) < 1e-9 and t1 - t0 == 60 and abs(sy1 - sy0 - 4) < 1e-9,
      f"FRAME-020 a flat area: 0.45 of its longer side, 4 to 18 m ({y1 - y0}, {sy1 - sy0}); meshes at most 60 m up ({t1 - t0})")
m.L("""
T.mesh = T.building('Mesh', 0, 0)
local kids = {}
for i, s in ipairs({ { 0, 105, 0, 10 }, { 12, 104, 0, 4 }, { 40, 101, 0, 3 }, { 0, 100, 5, 0.2 }, { 0, 100, 0, 130 } }) do
    local k = T.newNode(); kids[i] = k; T.spheres[k] = s
end
T.children[T.mesh.rootNode] = kids
""")
(mx0, mx1), (my0, my1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.mesh))
check(mx0 == -7.5 and mx1 == 15 and my0 == 100 and my1 == 112.5,
      f"FRAME-021 meshes: the biggest (0.3..120 m) and those within 1.5 of its radius, 0.75 margins, not below ground ({mx0}..{mx1}, {my0}..{my1})")
m.L("""
T.deep = T.building('Deep', 0, 0)
local n = T.deep.rootNode
for i = 1, 6100 do local k = T.newNode(); T.children[n] = { k }; n = k end
T.spheres[n] = { 0, 110, 0, 10 }
""")
shapes = lua_list(m.VS.placeableShapeCorners(m.VS, m.T.deep)[0])
check(m.VS.SHAPE_NODES_MAX == 6000 and shapes == [], "FRAME-021 at most 6000 nodes are looked at")
m.L("T.none = T.building('None', 300, 300)")
(nx0, nx1), (ny0, ny1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.none))
m.console("vsRadius", "10")
(rx0, rx1), (ry0, ry1), _ = corners_span(m.VS.placeableSubject(m.VS, m.T.flat))
check((nx0, nx1) == (282, 318) and abs(ny1 - ny0 - 14.4) < 1e-9 and (rx0, rx1) == (490, 510) and ry1 - ry0 == 8,
      "FRAME-022 no area, no mesh: an 18 m radius box (0.8 high); vsRadius 10: every building 10 m")
m.console("vsRadius")
lines = [l for l in m.logs() if "framed as" in l]
check("[VideoStudio] Flat: framed as 24x30x14 m by its placement area (meshes alone: none)" in lines
      and sum("Flat: framed" in l for l in lines) == 1 and any(l.startswith("[VideoStudio] Mesh: framed as") and "by its meshes" in l for l in lines),
      f"FRAME-023 the size logged once per building ({lines[:2]})")

# ---------------------------------------------------------------- something in the way
RAY = """
T.rays = 0
local cast = raycastClosest
function raycastClosest(...) T.rays = T.rays + 1; return cast(...) end
"""
m = Mod(extra=RAY)
m.console("vsShot", "static", "dur=1", "angle=35")
c = m.VS.clip
pos = m.VS.poseWorld(m.VS, c, 0, m.VS.frameOf(m.VS, c.subject))[0]
m.T.rays = 0
clear = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
check(clear is True and m.T.rays == 27, f"FRAME-030 27 rays to the box; nothing there: clear ({m.T.rays})")
p = lua_list(pos)
mid = (100, 102, 50)
m.L(f"T.obstacles = {{ {{ id = 77, x = {(p[0] + mid[0]) / 2}, y = {(p[1] + mid[1]) / 2}, z = {(p[2] + mid[2]) / 2}, r = 1.2 }} }}")
ok, what = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
m.L("T.nodeObjects[77] = { getName = function() return 'Shed' end }")
ok2, what2 = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
m.L("T.nodeObjects[77] = T.tiger")
ok3 = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
m.L("T.nodeObjects[77] = nil; T.obstacles[1].id = 5")
ok4 = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
check(ok is False and what == "'node77'" and ok2 is False and what2 == "Shed" and ok3 is True and ok4 is True,
      f"FRAME-030 something in the way is named ({what}, {what2}); the subject's own parts and the ground don't count")
m.L("""T.obstacles = {}
function overlapBox(x, y, z, rx, ry, rz, ex, ey, ez, cb, target, mask)
    if mask == CollisionFlag.TREE and math.abs(x - T.treeX) < ex and math.abs(z - T.treeZ) < ez then target[cb](target, 999) end
end""")
m.L(f"T.treeX, T.treeZ = {p[0] + (mid[0] - p[0]) * 0.3}, {p[2] + (mid[2] - p[2]) * 0.3}")
ok5, what5 = m.VS.isClear(m.VS, pos, c.subject.worldCorners, c.subject.subjects)
check(ok5 is False and what5.startswith("trees (") and what5.endswith(" m from the camera)"),
      f"FRAME-030 a tree crown in the way, found by overlap boxes ({what5})")
m.L("overlapBox = nil")
m.run(5, record=False)

DODGE = """
VideoStudio.blockedCount = function(self, clip, samples)
    local a, e = clip.from.a or 0, clip.from.e or 0
    table.insert(T.tried, string.format("%g/%g", a, e))
    local n = T.blockedAt[string.format("%g/%g", a, e)]
    if n == nil then n = T.blockedElse end
    return n, n > 0 and "Shed" or nil
end
T.tried = {}
"""
m = Mod()
m.L(DODGE)
m.L("T.blockedAt = { ['95/14'] = 0 }; T.blockedElse = 5")
m.console("vsShot", "orbit", "dur=1")
tried = lua_list(m.T.tried)
check(tried == ["35/14", "-35/14", "35/26", "-35/26", "95/14"] and m.VS.clip["from"].a == 95 and m.VS.clip.blocked == 0
      and any("Clip 1 orbit: Shed in the way of 5/7 views, taken +60 degrees round (0 blocked now)" in l for l in m.logs()),
      f"FRAME-031 the ways round in order, the first clear one taken ({tried})")
m.run(25, record=False)
m.L("T.tried = {}; T.blockedAt = { ['35/14'] = 6, ['-35/26'] = 2 }; T.blockedElse = 4")
m.console("vsShot", "orbit", "dur=1")
tried = lua_list(m.T.tried)
check(tried == ["35/14", "-35/14", "35/26", "-35/26", "95/14", "-25/14", "155/14", "-85/14", "35/38"]
      and m.VS.clip["from"].a == -35 and m.VS.clip["from"].e == 26 and m.VS.clip.blocked == 2
      and any("taken mirrored 12 degrees higher (2 blocked now)" in l for l in m.logs()),
      f"FRAME-031 none clear: the fewest blocked ({tried})")
m.run(25, record=False)
m.L("T.tried = {}; T.blockedAt = {}; T.blockedElse = 3")
m.console("vsShot", "topdown", "dur=1")
check(m.VS.clip["from"].a == 0 and m.VS.clip["from"].e == 84 and m.VS.clip.blocked == 3 and "0/80" in lua_list(m.T.tried)
      and any("Clip 3 topdown: Shed in the way of 3/7 views from every side; taken anyway" in l for l in m.logs()),
      "FRAME-031 no better way: taken as it was; never above 80 degrees")
m.run(25, record=False)
m.L("T.tried = {}")
for shot in (("orbit", "a0=10"), ("pov",), ("flypast",)):
    m.console("vsShot", *shot, "dur=1")
    m.run(6, record=False)
check(lua_list(m.T.tried) == [], "FRAME-032 a fixed angle, pov and a tripod are never turned round")
m.console("vsClear", "off")
m.L("T.rays = 0; T.obstacles = { { id = 77, x = 0, y = 0, z = 0, r = 1000 } }")
check(m.VS.isClear(m.VS, m.lua.table(0, 0, 0), m.lua.table(m.lua.table(1, 1, 1)), m.lua.table()) is True,
      "FRAME-032 vsClear off: nothing is checked")

# ---------------------------------------------------------------- the sun
m = Mod(extra=B)
m.L("""
g_localPlayer.vehicle = nil
g_currentMission.vehicleSystem.vehicles = {}
T.barn = T.building('Barn', 95, 45)
g_currentMission.placeableSystem.placeables = { T.barn }
T.sun = T.newNode(0, 0, 0); T.nodes[T.sun].dir = { -0.8660254037844386, -0.5, 0 }
g_currentMission.environment.sunNode = T.sun
""")
r = m.console("vsSun", "on")
m.console("vsShot", "orbit", "dur=1")
a_sun = m.VS.clip["from"].a
m.run(8, record=False)
m.console("vsShot", "orbit", "dur=1", "angle=10")
a_fixed = m.VS.clip["from"].a
m.run(8, record=False)
r_off = m.console("vsSun")
m.console("vsShot", "orbit", "dur=1")
a_off = m.VS.clip["from"].a
m.run(8, record=False)
check(abs(a_sun - 90) < 1e-6 and a_fixed == 10 and a_off == 35,
      f"FRAME-040 a building's move starts 35 degrees round from the sun's side ({a_sun}); not a fixed angle; not when off")
up = 30
check(r == f"Moves start on the sun side: on (sun {up} degrees up)" and r_off.startswith("Moves start on the sun side: off"),
      f"FRAME-041 vsSun on, toggled off ({r})")
m.L("g_currentMission.environment.sunNode = nil")
check(m.console("vsSun", "on") == "Moves start on the sun side: on (no sun found)", "FRAME-041 no sun found")

# ---------------------------------------------------------------- moving machines
m = Mod()
m.console("vsShot", "follow", "dur=4")
m.run(4)
f = m.frames[-1][2]
n = m.T.nodes[m.T.tiger.rootNode]
n.z = n.z + 10
m.run(1 / 60)
g = m.frames[-1][2]
k = 1 - math.exp(-(1 / 60) / 0.45)
c = m.VS.clip
m.VS.applyPose(m.VS, c, 1, 0)
again = m.T.nodes[m.VS.camera]
check(abs((g[2] - f[2]) - 10 * k) < 0.02 and abs(again.z - g[2]) < 1e-9,
      f"WORK-001 the camera eases after the machine: {g[2] - f[2]:.3f} m of 10 in a frame (k {k:.3f}); a second update moves nothing")
m.run(5, record=False)
n.z = 50
m = Mod()
m.console("vsShot", "flypast", "dur=2")
m.run(0.1)
p0 = m.frames[-1][2]
m.run(6, record=False)
m.console("vsShot", "flypast", "dur=2", "ahead=20", "sidem=8", "side=right")
m.run(0.1)
p1 = m.frames[-1][2]
check(abs(p0[0] - 105) < 0.01 and abs(p0[2] - 62.5) < 0.01 and abs(p0[1] - 101.4) < 0.01
      and abs(p1[0] - 92) < 0.01 and abs(p1[2] - 70) < 0.01,
      f"WORK-002 the tripod 12.5 m ahead (2.5 half-lengths), 5 m to the left, 1.4 m up; ahead=, sidem=, side=right ({p0[:3]}, {p1[:3]})")

m = Mod()
m.T.env.timeLog = m.lua.table()
m.L("T.env.currentDay, T.env.currentMonotonicDay = 7, 70")
m.console("vsShot", "timelapse", "dur=2")
m.run(3.0, record=False)
m.T.env.timeLog = m.lua.table()
m.run(1.0, record=False)
calls = len(lua_list(m.T.env.timeLog))
m.run(5, record=False)
check(15 <= calls <= 26 and m.T.env.currentDay == 7 and m.T.env.currentMonotonicDay == 70,
      f"WORK-010 the clock set at most every 40 ms ({calls} times in 1 s at 60 fps), on the same day")
check(m.T.env.dayTime == 8 * 3600000 and m.T.env.currentDay == 7, "WORK-011 the day and time back after the time-lapse")

done()
