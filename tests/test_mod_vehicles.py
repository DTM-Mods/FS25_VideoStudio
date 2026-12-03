"""Targets and vehicles (VEH); vsMove, vsMove back, vsMove tree and vsSpot (PLACE).

    python tests/test_mod_vehicles.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

VEH = """
function T.vehicle(name, x, z, mod, file)
    local node = T.newNode(x, 100, z)
    local v = { rootNode = node, components = { { node = node } }, size = { width = 3, length = 6, height = 3 },
                customEnvironment = mod, configFileName = file or (name .. ".xml") }
    function v:getName() return name end
    function v:getRootVehicle() return self.root or self end
    function v:getChildVehicles() return self.children or { self } end
    return v
end
"""

# ---------------------------------------------------------------- target and list
m = Mod(extra=VEH)
m.L("""
T.header = T.vehicle("Cutter Header", 130, 70, "FS25_Header"); T.header.root = T.tiger
T.other = T.vehicle("Cutter Wagon", 92, 42, "FS25_Wagon")
T.pallet = T.vehicle("Cutter Pallet", 90, 40, "FS25_Pallet"); T.pallet.isPallet = true
g_currentMission.vehicleSystem.vehicles = { T.tiger, T.header, T.other, T.pallet }
g_currentMission.placeableSystem.placeables = { { rootNode = T.newNode(60, 100, 10), customEnvironment = "FS25_Barns",
    getName = function() return "Cow Barn" end } }
""")
r = m.console("vsTarget", "CUTTER")
check(r == "Target: vehicle Cutter Header (FS25_Header, 50 m, on Tiger 6S) (1 more match; the nearest wins)"
      and m.VS.target.name == "Cutter Header", f"VEH-001 a hitched match wins over a nearer one; pallets left out ({r})")
r1 = m.console("vsTarget", "ropatiger")
r2 = m.console("vsTarget", "TIGER.XML")
r3 = m.console("vsTarget", "barns")
check(r1 == "Target: vehicle Tiger 6S (FS25_RopaTiger6S_ProEdition, 14 m)" and r2 == r1
      and r3 == "Target: building Cow Barn (FS25_Barns, 42 m)", f"VEH-001 by mod and by file name, any case; buildings ({r3})")
before = len(m.logs())
r = m.console("vsTarget", "nothing", "like", "this")
log = m.logs()[before:]
check(r == "Nothing called 'nothing like this'. vsList shows the names near you." and m.VS.target.name == "Cow Barn"
      and len(log) == 1 and "Nearest: Cutter Wagon (FS25_Wagon, 3 m); Tiger 6S" in log[0],
      f"VEH-002 no match: says so, logs the nearest, keeps the target ({log})")
r = m.console("vsTarget")
check(r == "Target: what you sit in, or the nearest vehicle/building" and m.VS.target is None, "VEH-003 vsTarget alone forgets it")
m.console("vsTarget", "Wagon")
m.L("T.other.isDeleted = true")
s = m.VS.getSubject(m.VS)
check(m.VS.target is None and s.what == "Tiger 6S" and any("Target Cutter Wagon is gone" in l for l in m.logs()),
      "VEH-004 a deleted target is forgotten (logged); back to what you sit in")
m.L("T.other.isDeleted = nil")
before = len(m.logs())
r = m.console("vsList")
lines = m.logs()[before:]
check(r == "4 found; vsTarget <part of a name> picks one" and len(lines) == 4
      and lines[0] == "[VideoStudio]     3 m  vehicle  Cutter Wagon (FS25_Wagon)"
      and lines[3] == "[VideoStudio]    50 m  vehicle  Cutter Header (FS25_Header)  on Tiger 6S",
      f"VEH-005 vsList: nearest first, kind, name, mod, what it is on ({lines})")
r = m.console("vsList", "barn")
r2 = m.console("vsList", "zebra")
m.L("g_localPlayer.getPosition = function() return 900, 100, 900 end")
r3 = m.console("vsList")
r4 = m.console("vsList", "cutter")
check(r == "1 found; vsTarget <part of a name> picks one" and r2 == "Nothing called 'zebra'" and r3 == "Nothing within 150 m"
      and r4 == "2 found; vsTarget <part of a name> picks one", f"VEH-005 with text every match; nothing within 150 m ({r3}, {r4})")
m.L("""g_localPlayer.getPosition = function() return 90, 100, 40 end
for i = 1, 45 do table.insert(g_currentMission.vehicleSystem.vehicles, T.vehicle("Bale " .. i, 90 + i, 40, nil)) end""")
before = len(m.logs())
r = m.console("vsList")
check(r == "49 found; vsTarget <part of a name> picks one" and len(m.logs()) - before == 40, "VEH-005 at most 40 lines")

# ---------------------------------------------------------------- getting in
m = Mod(extra=VEH)
m.L("""
T.trac = T.vehicle("Fendt 942", 95, 40, nil); function T.trac:getIsEnterable() return true end
T.trac.spec_enterable = { cameras = { { isInside = true }, { isInside = true }, { isInside = false } } }
function T.trac:startMotor() self.motorOn = true end
function T.trac:getIsMotorStarted() return self.motorOn == true end
function T.trac:setActiveCameraIndex(i) self.camIndex = i end
T.roller = T.vehicle("Roller", 120, 40, "FS25_Roller")
g_currentMission.vehicleSystem.vehicles = { T.tiger, T.trac, T.roller }
g_localPlayer.vehicle = nil
""")
r = m.console("vsEnter")
check(r == "Getting into Fendt 942 (5 m)" and m.E("g_localPlayer.vehicle == T.trac"), f"VEH-010 the nearest vehicle with a seat ({r})")
m.L("g_localPlayer.vehicle = nil")
r = m.console("vsEnter", "tiger")
check(r == "Getting into Tiger 6S (14 m)" and m.E("g_localPlayer.vehicle == T.tiger"), f"VEH-010 by name ({r})")
m.L("g_localPlayer.vehicle = nil")
m.console("vsTarget", "Tiger")
r = m.console("vsEnter")
r2 = m.console("vsEnter")
r3 = m.console("vsEnter", "zebra")
check(r == "Getting into Tiger 6S (14 m)" and r2 == "Already in Tiger 6S" and r3 == "No vehicle called zebra",
      f"VEH-010 the target's vehicle; already in it; no match ({r2}, {r3})")
m.L("g_currentMission.vehicleSystem.vehicles = {}; g_localPlayer.vehicle = nil")
m.console("vsTarget")
check(m.console("vsEnter") == "No vehicle", "VEH-010 nothing to get into: No vehicle")
m.L("g_currentMission.vehicleSystem.vehicles = { T.tiger, T.trac, T.roller }; g_localPlayer.vehicle = T.trac")
m.L("function g_localPlayer:leaveVehicle() self.vehicle = nil; T.left = true end; function g_localPlayer:teleportTo(x, y, z) T.tp = { x, y, z } end")
m.console("vsTarget", "Roller")
r = m.console("vsEnter")
tp = lua_list(m.T.tp)
want = (120 + math.sin(math.radians(35)) * 60, 100.2, 40 + math.cos(math.radians(35)) * 60)
check(r == "On foot 60 m from Roller (it has no seat), so its detail loads" and m.T.left is True
      and all(abs(a - b) < 0.05 for a, b in zip(tp, want)),
      f"VEH-011 no seat: on foot 60 m out, 35 degrees round from its front ({tp})")
m.L("g_localPlayer.vehicle = nil; T.trac.motorOn = false")
m.console("vsTarget")
m.console("vsEnter", "fendt")
m.run(1.9, record=False)
early = (m.T.trac.motorOn, m.T.trac.camIndex)
m.run(0.2, record=False)
check(early == (False, None) and m.T.trac.motorOn is True and m.T.trac.camIndex == 3,
      "VEH-012 2 s later: the engine started, the first outside camera chosen")

# ---------------------------------------------------------------- driving, working, power, folding
m = Mod(extra=VEH)
r = m.console("vsDrive", "12.5")
check(r == "Driving straight on at 12.5 km/h (vsDrive stop)" and m.T.tiger.cruise == 1 and m.T.tiger.cruiseSpeed == 12.5
      and m.T.tiger.motorOn, f"VEH-020 vsDrive: engine on, cruise control on at that speed ({r})")
answers = [m.console("vsDrive", w) for w in ("stop", "0")] + [m.console("vsDrive")]
check(answers == ["Cruise control off"] * 3 and m.T.tiger.cruise == 0, "VEH-020 stop, 0 or nothing: cruise control off")
check(m.console("vsDrive", "fast") == "vsDrive <km/h> or vsDrive stop", "VEH-020 anything else: usage")
m.L("T.tiger.setCruiseControlState = nil")
check(m.console("vsDrive", "8") == "This vehicle has no cruise control", "VEH-020 no cruise control")
m.L("""
T.events = {}
function T.tiger:raiseAIEvent(a, b) table.insert(T.events, a .. "/" .. b) end
T.cutter = T.vehicle("Cutter", 100, 58, "FS25_C")
function T.cutter:aiImplementStartLine() T.cutter.lowered = true end
function T.cutter:aiImplementEndLine() T.cutter.lowered = false end
function T.cutter:getCanBeTurnedOn() return true end
function T.cutter:setIsTurnedOn(on) self.on = on end
T.tiger.getChildVehicles = function() return { T.tiger, T.cutter } end
""")
r = m.console("vsWork")
on = (m.T.cutter.lowered, m.T.cutter.on)
r2 = m.console("vsWork", "off")
check(r == "Work on (lowered, switched on): 1 implement(s)" and on == (True, True)
      and r2 == "Work off (raised): 1 implement(s)" and (m.T.cutter.lowered, m.T.cutter.on) == (False, False)
      and lua_list(m.T.events) == ["onAIFieldWorkerStart/onAIImplementStart", "onAIFieldWorkerEnd/onAIImplementEnd"],
      f"VEH-021 vsWork on/off: the helper's start, lowered and switched on; raised and off again ({r}; {r2})")
m.L("T.tiger.motorOn = false; function T.tiger:stopMotor() self.motorOn = false end; function T.tiger:setIsTurnedOn(on) self.on = on end")
r = m.console("vsPower")
on = (m.T.tiger.motorOn, m.T.tiger.on, m.T.cutter.on)
r2 = m.console("vsPower", "off")
check(r == "Engine running, 2 part(s) switched on" and on == (True, True, True)
      and r2 == "Engine off, 2 part(s) switched off" and (m.T.tiger.motorOn, m.T.tiger.on, m.T.cutter.on) == (False, False, False),
      f"VEH-022 vsPower on and off ({r}; {r2})")
m.L("""
T.folds = {}
T.wing = T.vehicle("Wing", 100, 60, "FS25_W")
T.wing.spec_foldable = { turnOnFoldDirection = 0, foldingParts = { {} } }
function T.wing:setFoldDirection(d) T.folds.wing = d end
T.tiger.spec_foldable = { turnOnFoldDirection = 1, foldingParts = { {} } }
function T.tiger:setFoldDirection(d) T.folds.tiger = d end
function T.tiger:getAttachedImplements() return { { object = T.wing, jointDescIndex = 1 } } end
""")
r = m.console("vsUnfold")
f1 = dict(m.T.folds)
r2 = m.console("vsUnfold", "fold")
check(r == "Unfolding 2 part(s) of Tiger 6S" and f1 == {"tiger": 1, "wing": -1} and r2 == "Folding 2 part(s) of Tiger 6S"
      and dict(m.T.folds) == {"tiger": -1, "wing": 1},
      f"VEH-023 vsUnfold: what is hitched too, the turn-on direction (none: unfold); fold the other way ({f1})")
m.L("T.tiger.spec_foldable = nil; T.wing.spec_foldable.foldingParts = {}")
check(m.console("vsUnfold") == "Nothing foldable on Tiger 6S", "VEH-023 nothing foldable")
m.L("g_localPlayer.vehicle = nil")
check(m.console("vsUnfold") == "Nothing to unfold: sit in it or vsTarget it", "VEH-023 nothing to unfold")
check([m.console(c) for c in ("vsDrive", "vsWork", "vsPower")] == ["Sit in the vehicle first (vsEnter)"] * 3,
      "VEH-024 on foot: sit in the vehicle first")

# ---------------------------------------------------------------- for the video only
m = Mod(extra=VEH)
m.L("""
StoreSpecies = { VEHICLE = 1, PLACEABLE = 2 }
function VehicleLoadingData:setOwnerFarmId(id) self.farm = id end
g_storeManager.getItems = function() return {
    { name = "Big Tractor 9000", xmlFilename = "a/bigtractor.xml", species = 1 },
    { name = "Tractor", xmlFilename = "b/tractor.xml", species = 1 },
    { name = "Mod Tractor Deluxe", xmlFilename = "c/modtractor.xml", species = 1, customEnvironment = "FS25_MT" },
    { name = "Mod Tractor", xmlFilename = "d/modtractor2.xml", species = 1, customEnvironment = "FS25_MT2" },
    { name = "Tractor Shed", xmlFilename = "e/shed.xml", species = 2, customEnvironment = "FS25_S" } } end
T.camNode = T.newNode(0, 0, 0); T.nodes[T.camNode].dir = { 0, 0, 1 }   -- the stub gives a node's dir as where it looks
g_cameraManager.active = T.camNode
""")
r = m.console("vsSpawn", "TRACTOR")
load = lua_list(m.T.loads)[-1]
d = load.data
check(r == "Loading Mod Tractor (FS25_MT2)" and d.storeItem.name == "Mod Tractor" and lua_list(d.pos) == [90, 100.2, 65]
      and d.isSaved is False and d.farm == 1 and m.VS.target is None,
      f"VEH-030 vsSpawn: a mod's vehicle first, the shortest name; 25 m ahead, 0.2 m up, not saved ({r}, {lua_list(d.pos)})")
m.L("""T.farmOf = nil
local load = T.loads[#T.loads]
local v = T.vehicle("Mod Tractor", 90, 65, "FS25_MT2")
load.cb(load.target, { v }, VehicleLoadingState.OK, load.args)""")
check(m.VS.target.name == "Mod Tractor" and any("vsSpawn: Mod Tractor loaded next to you (not saved) and is the target" in l for l in m.logs()),
      "VEH-030 once loaded it is the target")
check(m.console("vsSpawn", "plow") == "No shop vehicle with 'plow' in its name, file or mod" and m.console("vsSpawn") == "vsSpawn <part of a shop name>",
      "VEH-030 no match; no text")
m.L("""T.farms = { [1] = { name = "Big Koch Farms" } }
g_farmManager = { getFarmById = function(self, id) return T.farms[id] end }""")
r = m.console("vsFarmName", "1", "Green", "Valley", "Farm")
check(r == "Farm 1: 'Big Koch Farms' -> 'Green Valley Farm' (this session only)" and m.T.farms[1].name == "Green Valley Farm"
      and m.console("vsFarmName", "7", "X") == "No farm 7" and m.console("vsFarmName", "1") == "vsFarmName <farm id> <name>",
      f"VEH-031 vsFarmName renames the farm for the session ({r})")
check(m.console("vsSave") == "Can't save here", "VEH-032 a game that can't save: Can't save here")

# ---------------------------------------------------------------- vsMove
MOVE = VEH + """
T.order = {}
function T.tiger:setAbsolutePosition(x, y, z, rx, ry, rz, parts)
    local n = T.nodes[self.rootNode]; n.x, n.y, n.z = x, y, z; T.lastParts = parts; T.tigerRot = { rx, ry, rz }
    table.insert(T.order, "move") end
function T.tiger:removeFromPhysics() table.insert(T.order, "out") end
function T.tiger:addToPhysics() table.insert(T.order, "in") end
T.cart = T.vehicle("Cart", 100, 42, "FS25_Cart")
function T.cart:setAbsolutePosition(x, y, z) local n = T.nodes[self.rootNode]; n.x, n.y, n.z = x, y, z end
function T.cart:getActiveInputAttacherJointDescIndex() return 2 end
function T.cart:getAttacherVehicle() return T.attachedTo end
T.attachedTo = T.tiger
T.tiger.spec_attacherJoints = { attacherJoints = { [3] = { moveDown = true } } }
function T.tiger:getAttachedImplements() return { { object = T.cart, jointDescIndex = 3 } } end
function T.tiger:detachImplementByObject(o) table.insert(T.order, "unhitch") end
function T.tiger:attachImplement(o, input, joint, now, x, lowered) table.insert(T.order, "hitch"); T.hitch = { input, joint, lowered } end
"""
m = Mod(extra=MOVE)
n, cart = m.T.nodes[m.T.tiger.rootNode], m.T.nodes[m.T.cart.rootNode]
home, cart_home = (n.x, n.z), (cart.x, cart.z)
r = m.console("vsMove")
check(math.dist((cart.x, cart.z), cart_home) > 30 and abs(math.dist((n.x, n.z), (cart.x, cart.z)) - 8) < 1e-6,
      "PLACE-001 the machine and what is hitched to it move together")
check(lua_list(m.T.order) == ["unhitch", "out", "move", "in", "hitch"] and lua_list(m.T.hitch) == [2, 3, True]
      and abs(n.y - 100.05) < 1e-9, "PLACE-004 unhitched, out of physics, moved (0.05 m over the ground), in, hitched again lowered")
check(r == "Moved Tiger 6S with 1 hitched 40 m to an open, flat place", f"PLACE-005 the answer ({r})")
cx, cz = 100, 46        # the middle of tiger and cart together
check(abs(math.dist((n.x, n.z), (cx, cz)) - 40) < 5, "PLACE-002 the nearest ring, 40 m")
m.console("vsMove", "back")
m.L("""
local plain = getTerrainHeightAtWorldPos
function getTerrainHeightAtWorldPos(t, x, y, z) if z > 70 then return 100 + (z - 70) * 0.2 end return 100 end
g_currentMission.environmentAreaSystem = { getWaterYAtWorldPosition = function(self, x, y, z) if x > 120 then return 101 end return nil end }
""")
r = m.console("vsMove")
spot = (n.x - cx, n.z - cz)
ang = math.degrees(math.atan2(spot[0], spot[1])) % 360
check(r.endswith("40 m to an open, flat place") and abs(ang - 157.5) < 5,
      f"PLACE-002 sloping ground (0 and 22.5 degrees) and water (45 to 135) skipped: the next direction, 157.5 ({ang:.0f})")
m.console("vsMove", "back")
m.L("function getTerrainHeightAtWorldPos() return 100 end; g_currentMission.environmentAreaSystem = nil")
m.L("""T.boxes = {}
function overlapBox(x, y, z, rx, ry, rz, ex, ey, ez, cb, target, mask)
    table.insert(T.boxes, { y = y, ex = ex, ey = ey })
    if math.abs(z - (T.blockZ or -1e9)) < ez then target[cb](target, 555) end
end""")
m.L(f"T.blockZ = {cz + 40}")
r = m.console("vsMove")
b = lua_list(m.T.boxes)[0]
check(n.z < cz + 40 - 1 and abs(b.y - 104) < 1e-9 and abs(b.ey - 3.6) < 1e-9 and b.ex > 16,
      f"PLACE-002 something in the box over the place: the next one ({b.y}, {b.ex:.1f})")
m.console("vsMove", "back")
m.L("overlapBox = nil; T.blockZ = nil")
m.L("VideoStudio.spotViewsClear = function() return false end")
r = m.console("vsMove")
check(r.endswith("(no place seen clear from every side: something may be in some views)"), f"PLACE-003 no place seen from all round ({r})")
m.console("vsMove", "back")
m.L("T.attachedTo = nil")
r = m.console("vsMove")
check(r.endswith("; NOT hitched again: Cart"), f"PLACE-005 what didn't hitch again is named ({r})")
m.console("vsMove", "back")
m.L("T.attachedTo = T.tiger; VideoStudio.spotViewsClear = function() return true end")
m.L("T.sun = T.newNode(0, 0, 0); T.nodes[T.sun].dir = { 0, -0.5, -0.8660254037844386 }; g_currentMission.environment.sunNode = T.sun")
r = m.console("vsMove")
yaw = lua_list(m.T.tigerRot)[1]
r_keep = (m.console("vsMove", "back"), m.console("vsMove", "keep"))[1]
yaw_keep = lua_list(m.T.tigerRot)[1]
check(r.endswith(", facing the light") and abs(yaw - (0 - math.radians(35))) < 1e-6 and abs(yaw_keep) < 1e-6
      and not r_keep.endswith("facing the light"),
      f"PLACE-006 turned so the sun is behind the camera at 35 degrees ({math.degrees(yaw):.1f}); keep: not turned")
check(m.console("vsMove") == "Already moved: vsMove back first", "PLACE-007 already moved")
m.console("vsMove", "back")
m.L("g_currentMission.environment.sunNode = nil")
check(m.console("vsMove", "back") == "Nothing moved", "PLACE-020 nothing moved")
m.L("VideoStudio.spots['Riverbend Springs'] = { x = 300, z = 400, yaw = 1.0 }")
r = m.console("vsMove")
check(r == "Moved Tiger 6S with 1 hitched to your spot" and abs(m.T.nodes[m.T.tiger.rootNode].x - 300 - (100 - 100)) < 5,
      f"PLACE-002 the map's saved spot first ({r})")
r = m.console("vsMove", "back")
check(r == "Back where it was: Tiger 6S" and (n.x, n.z) == home and (cart.x, cart.z) == cart_home,
      f"PLACE-020 back, everything where it was ({r})")
m.L("VideoStudio.spots = {}")
m.L("VideoStudio.findSpot = function() return nil end")
check(m.console("vsMove") == "No open, flat place within 400 m: stand somewhere nice and vsSpot", "PLACE-007 nothing fits")
m.L("T.barn = { rootNode = T.newNode(0, 100, 0), getName = function() return 'Barn' end }; VideoStudio.target = { placeable = T.barn, name = 'Barn' }")
check(m.console("vsMove") == "Buildings stay where they are", "PLACE-007 a building target")
m.L("VideoStudio.target = nil; g_localPlayer.vehicle = nil")
check(m.console("vsMove") == "Nothing to move: sit in it or vsTarget it" and m.console("vsMove", "tree") == "Nothing to move: sit in it or vsTarget it",
      "PLACE-007 nothing to move")

# ---------------------------------------------------------------- next to a tree
TREES = """
ClassIds = { SHAPE = 1 }
RigidBodyType = { STATIC = 1, DYNAMIC = 2 }
function getHasClassId(id, c) return T.trees[id] ~= nil end
function getSplitType(id) return 1 end
function getUserAttribute(id, name) if name == "isTreeStump" then return T.trees[id].stump end end
function getRigidBodyType(id) return T.trees[id].log and 2 or 1 end
function getIsSplitShapeSplit(id) return T.trees[id].cut == true end
function testSplitShape(id) local w = T.trees[id].w or 0.3; return 0, w, 0, w end
function overlapSphere(x, y, z, r, cb, target)
    for id in pairs(T.trees) do local p = T.nodes[id]; if (p.x - x) ^ 2 + (p.z - z) ^ 2 <= r * r then target[cb](target, id) end end
end
function T.tiger:setAbsolutePosition(x, y, z, rx, ry, rz) local p = T.nodes[self.rootNode]; p.x, p.y, p.z, T.movedYaw = x, y, z, ry end
T.trees = {}
function T.tree(x, z, t) local id = T.newNode(x, 100, z); T.trees[id] = t or {}; return id end
"""
m = Mod(extra=TREES)
m.L("""
T.stump = T.tree(105, 50, { stump = true })
T.thick = T.tree(115, 50, { w = 1.2 })
T.goodTree = T.tree(140, 50)
T.tiger.spec_woodHarvester = { cutMaxRadius = 0.4 }
""")
n = m.T.nodes[m.T.tiger.rootNode]
r = m.console("vsMove", "tree")
a = m.T.nodes[m.T.goodTree]
check(r.startswith("Moved Tiger 6S") and abs(math.dist((n.x, n.z), (a.x, a.z)) - 7) < 0.01,
      f"PLACE-010 not a stump, not a trunk too thick for the head (0.9 of its cut diameter): the next tree ({r})")
check(r.endswith("next to a tree 7.0 m ahead of its crane (trunk 0.30 m)"), f"PLACE-013 the answer with the trunk ({r})")
m.console("vsMove", "back")
m.L("""
T.trees = {}
T.goodTree = T.tree(140, 50)
T.aimNode = T.newNode(101, 100, 52)
T.tiger.spec_automaticArmControlHarvester = { treeDetectionNode = T.aimNode, treeDetectionNodeMinRadius = 4, treeDetectionNodeMaxRadius = 12 }
""")
r = m.console("vsMove", "tree")
a = m.T.nodes[m.T.goodTree]
yaw = m.T.movedYaw
aim = (n.x + math.cos(yaw) * 1 + math.sin(yaw) * 2, n.z - math.sin(yaw) * 1 + math.cos(yaw) * 2)
check("ahead of its crane" in r and " 6.0 m ahead" in r and abs(math.dist(aim, (a.x, a.z)) - 6) < 0.01,
      f"PLACE-011 with an automatic arm: a quarter of the way from 4 to 12 m, from the detection node ({r})")
m.console("vsMove", "back")
m.L("""
T.trees = {}
T.tiger.spec_automaticArmControlHarvester = nil
T.goodTree = T.tree(140, 50)
T.near1 = T.tree(140, 52.5)        -- 2.5 m from the tree on the side of the first directions (0, 30, 60 degrees)
""")
r = m.console("vsMove", "tree")
check(r.startswith("Moved") and abs(n.x - 147) < 1e-6 and abs(n.z - 50) < 1e-6,
      f"PLACE-012 a trunk next to the tree on the near side or in the crane's way: the first direction without one, 90 ({n.x:.1f}, {n.z:.1f})")
m.console("vsMove", "back")
m.L("function getTerrainHeightAtWorldPos(t, x, y, z) return 100 + 0.1 * x end")
check(m.console("vsMove", "tree") == "No tree with open ground next to it within 200 m",
      "PLACE-012 PLACE-013 ground sloping more than 0.35 m under the machine: no spot; says so")
# the Tiger's radius here is 5.4 m: the ground is sampled 10.8 m apart across it
m.L("function getTerrainHeightAtWorldPos(t, x, y, z) return 100 + 0.03 * x end")
r_032 = m.console("vsMove", "tree")
m.console("vsMove", "back")
m.L("function getTerrainHeightAtWorldPos(t, x, y, z) return 100 + 0.035 * x end")
r_038 = m.console("vsMove", "tree")
check(r_032.startswith("Moved") and r_038 == "No tree with open ground next to it within 200 m",
      f"PLACE-012 0.32 m up or down under the machine is fine, 0.38 m is too much ({r_032}; {r_038})")

# ---------------------------------------------------------------- spots
m = Mod()
m.L("T.camNode = T.newNode(0, 0, 0); T.nodes[T.camNode].dir = { 1, 0, 0 }; g_cameraManager.active = T.camNode")
r = m.console("vsSpot")
saved = m.T.xmlSaved["C:/profile/modSettings/FS25_VideoStudio/settings.xml"]
check(r == "Spot for Riverbend Springs saved: vsMove puts machines here, facing the way you look"
      and saved["videoStudio.spots.spot(0)#map"] == "Riverbend Springs" and saved["videoStudio.spots.spot(0)#x"] == "90.00"
      and saved["videoStudio.spots.spot(0)#z"] == "40.00" and saved["videoStudio.spots.spot(0)#yaw"] == f"{math.atan2(1, 0):.4f}",
      f"PLACE-030 PLACE-031 vsSpot saves where you stand and the way you look ({dict(saved)})")
r = m.console("vsSpot", "clear")
check(r == "No spot on this map: vsMove finds an open, flat place by itself" and m.VS.spots["Riverbend Springs"] is None
      and m.T.xmlSaved["C:/profile/modSettings/FS25_VideoStudio/settings.xml"]["videoStudio.spots.spot(0)#map"] is None,
      "PLACE-030 vsSpot clear")
m = Mod(load_map=False)
m.L("""
T.xmlFiles['C:/profile/modSettings/FS25_ScreenshotStudio/settings.xml'] = {
    ['screenshotStudio.spots.spot(0)#map'] = 'Riverbend Springs', ['screenshotStudio.spots.spot(0)#x'] = '1', ['screenshotStudio.spots.spot(0)#z'] = '2',
    ['screenshotStudio.spots.spot(1)#map'] = 'Hutan Pantai', ['screenshotStudio.spots.spot(1)#x'] = '5', ['screenshotStudio.spots.spot(1)#z'] = '6',
    ['screenshotStudio.spots.spot(1)#yaw'] = '0.5' }
T.xmlFiles['C:/profile/modSettings/FS25_VideoStudio/settings.xml'] = {
    ['videoStudio.spots.spot(0)#map'] = 'Riverbend Springs', ['videoStudio.spots.spot(0)#x'] = '10.5', ['videoStudio.spots.spot(0)#z'] = '20', ['videoStudio.spots.spot(0)#yaw'] = '1.25' }
""")
m.VS.loadMap(m.VS)
sp, hp = m.VS.spots["Riverbend Springs"], m.VS.spots["Hutan Pantai"]
check((sp.x, sp.z, sp.yaw) == (10.5, 20, 1.25) and (hp.x, hp.z, hp.yaw) == (5, 6, 0.5),
      "PLACE-031 spots read at load: Screenshot Studio's, then Video Studio's own (which win)")

done()
