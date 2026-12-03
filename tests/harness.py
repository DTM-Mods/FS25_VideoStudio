"""Shared bits of the offline tests: check(), the game's engine stubbed in Lua, and the mod loaded into Lua 5.1.

Mod() is a fresh game with VideoStudio.lua loaded (lupa's real Lua 5.1, the game's version; plain lupa only when
lupa.lua51 is missing). The stubs record what the mod draws (T.rects), logs (T.logs), saves (T.xmlSaved), loads
(T.loads) and registers (T.commands), so the tests check real values.
"""
import math, os, re, sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
SCRIPT = os.path.join(ROOT, "scripts", "VideoStudio.lua")

try:
    import lupa.lua51 as _lupa
except ImportError:          # an older lupa without its Lua 5.1 module
    import lupa as _lupa

FAILURES = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        FAILURES.append(msg)
    return bool(cond)


def done():
    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILED")
        sys.exit(1)
    print("all ok")
    sys.exit(0)


STUBS = r'''
unpack = unpack or table.unpack
math.atan2 = math.atan2 or function(y, x) return math.atan(y, x) end
T = { now = 100.0, files = {}, nodes = {}, nextNode = 1, logs = {}, notes = {}, folders = {}, commands = {},
      xml = {}, nextXml = 1, xmlSaved = {}, loads = {}, deleted = {}, loadDelay = 0.5, rects = {}, drawn = 0 }
function getTimeSec() return T.now end
function print(s) table.insert(T.logs, s) end
T.date = "20261120_120000"
function getDate(f) return T.date end
function getUserProfileAppPath() return "C:/profile/" end
function createFolder(p) T.folders[p] = true end
T.xmlFiles = {}
function fileExists(p) return T.files[p] == true or T.xmlFiles[p] ~= nil end
function loadXMLFile(name, path)
    local values = T.xmlFiles[path]
    if values == nil then return 0 end
    local id = T.nextXml; T.nextXml = id + 1; T.xml[id] = { path = path, values = values }; return id
end
function deleteFile(p) T.xmlFiles[p] = nil; T.files[p] = nil end
function doExit() T.exited = true end
function createXMLFile(name, path, root) local id = T.nextXml; T.nextXml = id + 1; T.xml[id] = { path = path, values = {} }; return id end
function setXMLString(x, k, v) T.xml[x].values[k] = v end
function getXMLString(x, k) local o = T.xml[x]; return o ~= nil and o.values[k] or nil end
function saveXMLFile(x) T.xmlSaved[T.xml[x].path] = T.xml[x].values end
function delete(n) end
function getName(n) return "node" .. tostring(n) end
-- the engine's 2D drawing; the global table only gets it from its metatable (like the game)
setmetatable(_G, { __index = { drawFilledRect = function(x, y, w, h, r, g, b, a)
    table.insert(T.rects, { x, y, w, h, r, g, b, a }) end } })
function renderText() T.drawn = T.drawn + 1 end
function T.newNode(x, y, z) local id = T.nextNode; T.nextNode = id + 1; T.nodes[id] = {x = x or 0, y = y or 0, z = z or 0, dir = {0, 0, 1}, rot = {0, 0, 0}, visible = true}; return id end
local newNode = T.newNode
function createCamera(name, fov) local n = newNode(); T.nodes[n].fov = fov; return n end
function setFovY(n, fov) T.nodes[n].fov = fov end
function getRootNode() return 0 end
function link() end
function setFastShadowUpdate() end
function setWorldTranslation(n, x, y, z) local o = T.nodes[n]; o.x, o.y, o.z = x, y, z end
function getWorldTranslation(n) local o = T.nodes[n]; return o.x, o.y, o.z end
function getWorldRotation(n) local r = T.nodes[n].rot; return r[1], r[2], r[3] end
function setDirection(n, dx, dy, dz, ux, uy, uz) T.nodes[n].dir = {dx, dy, dz} end
-- local x = node +X (fz, -fx), z = forward (dir, flat)
function localToWorld(n, x, y, z)
    local o = T.nodes[n]; local d = o.dir; local len = math.sqrt(d[1] * d[1] + d[3] * d[3])
    local fx, fz = d[1] / len, d[3] / len
    return o.x + x * fz + z * fx, o.y + y, o.z - x * fx + z * fz
end
function worldToLocal(n, x, y, z)
    local o = T.nodes[n]; local d = o.dir; local len = math.sqrt(d[1] * d[1] + d[3] * d[3])
    local fx, fz = d[1] / len, d[3] / len
    local dx, dz = x - o.x, z - o.z
    return dx * fz - dz * fx, y - o.y, dx * fx + dz * fz
end
function localDirectionToWorld(n, x, y, z) local d = T.nodes[n].dir; return d[1], d[2], d[3] end
function getVisibility(n) return T.nodes[n].visible end
function setVisibility(n, v) T.nodes[n].visible = v end
function getTerrainHeightAtWorldPos(t, x, y, z) return 100 end
T.obstacles, T.nodeObjects = {}, {}
CollisionFlag = { DEFAULT = 1, TREE = 2, DYNAMIC_OBJECT = 4, VEHICLE = 8, BUILDING = 16, STATIC_OBJECT = 32, TERRAIN = 64 }
function raycastClosest(x, y, z, dx, dy, dz, maxDist, cb, target, mask)
    local best, bestT
    for _, o in ipairs(T.obstacles) do
        local ox, oy, oz = x - o.x, y - o.y, z - o.z
        local b = ox * dx + oy * dy + oz * dz
        local c = ox * ox + oy * oy + oz * oz - o.r * o.r
        local disc = b * b - c
        if disc >= 0 then
            local t = -b - math.sqrt(disc)
            if t >= 0 and t <= maxDist and (bestT == nil or t < bestT) then best, bestT = o, t end
        end
    end
    if best ~= nil then target[cb](target, best.id, x + dx * bestT, y + dy * bestT, z + dz * bestT, bestT) end
end
function addConsoleCommand(name, desc, fn, target) T.commands[name] = {fn, target} end
function removeConsoleCommand(name) T.commands[name] = nil end
function addModEventListener(l) T.listener = l end
MathUtil = { vector2Length = function(x, z) return math.sqrt(x * x + z * z) end }
Utils = { appendedFunction = function(a, b) return function(...) if a then a(...) end b(...) end end }
PlayerInputComponent = { registerGlobalPlayerActionEvents = function() end }
InputAction = { VS_SHOWCASE = 1, VS_ORBIT = 2, VS_FOLLOW = 3, VS_LIGHT = 4, VS_STOP = 5 }
g_inputBinding = { registerActionEvent = function(self, a, target, cb) return true, a end, setActionEventTextVisibility = function() end }
Gui = { update = function() end, draw = function() end }
FSBaseMission = { INGAME_NOTIFICATION_OK = 1, draw = function() end }
g_cameraManager = { active = 999, cams = {},
    addCamera = function(self, c) self.cams[c] = true end,
    removeCamera = function(self, c) self.cams[c] = nil end,
    getActiveCamera = function(self) return self.active end,
    setActiveCamera = function(self, c) self.active = c end }
local hud = { visible = true }
function hud:getIsVisible() return self.visible end
function hud:setIsVisible(v) self.visible = v end
T.hud = hud
WeatherType = { SUN = 1, CLOUDY = 2, RAIN = 3, SNOW = 4 }
local fogTemplate = {}
function fogTemplate:createFromTemplate() return { groundFogWeatherTypes = {} } end
T.fogUpdater = { targetFog = "gameFog" }
function T.fogUpdater:setTargetFog(fog, time) self.targetFog = fog end
T.env = { currentMonotonicDay = 10, currentDay = 10, dayTime = 8 * 3600000, daysPerPeriod = 1, currentSeason = 3,
    lighting = { update = function() end }, timeLog = {},
    weather = { fogUpdater = T.fogUpdater, seasonToFog = { [3] = fogTemplate },
                consoleCommandWeatherSet = function(self, t) T.weather = t end } }
function T.env:setEnvironmentTime(md, d, t, dpp) self.currentMonotonicDay, self.currentDay, self.dayTime = md, d, t
    table.insert(self.timeLog, t) end
VehicleLoadingState = { OK = 1, ERROR = 2 }
VehicleLoadingData = {}
VehicleLoadingData.__index = VehicleLoadingData
function VehicleLoadingData.new() return setmetatable({}, VehicleLoadingData) end
function VehicleLoadingData:setStoreItem(item) self.storeItem = item end
function VehicleLoadingData:setConfigurations(c) self.configurations = c end
function VehicleLoadingData:setPosition(x, y, z) self.pos = {x, y, z} end
function VehicleLoadingData:setRotation(x, y, z) self.rot = {x, y, z} end
function VehicleLoadingData:setIgnoreShopOffset(v) end
function VehicleLoadingData:setAddToPhysics(v) self.addToPhysics = v end
function VehicleLoadingData:setIsSaved(v) self.isSaved = v end
function VehicleLoadingData:setOwnerFarmId(id) end
function VehicleLoadingData:load(cb, target, args)
    table.insert(T.loads, { data = self, cb = cb, target = target, args = args, at = T.now + T.loadDelay })
end
function T.tickLoads()
    for i = #T.loads, 1, -1 do
        local l = T.loads[i]
        if T.now >= l.at then
            table.remove(T.loads, i)
            local node = T.newNode(l.data.pos[1], l.data.pos[2], l.data.pos[3])
            local copy = { rootNode = node, components = { { node = node } }, cfg = l.data.configurations }
            function copy:delete() table.insert(T.deleted, self) end
            function copy:setAbsolutePosition() end
            table.insert(T.copiesLoaded, copy)
            l.cb(l.target, { copy }, VehicleLoadingState.OK, l.args)
        end
    end
end
T.copiesLoaded = {}
T.storeItem = { xmlFilename = "tiger.xml", configurations = {
    baseColor = { { name = "Red", index = 1 }, { name = "Green", index = 2 }, { name = "hidden", index = 3, isSelectable = false },
                  { name = "Blue", index = 4 }, { name = "Black", index = 5 } } } }
g_storeManager = { getItemByXMLFilename = function(self, f) if f == "tiger.xml" then return T.storeItem end end }
Drivable = { CRUISECONTROL_STATE_OFF = 0, CRUISECONTROL_STATE_ACTIVE = 1 }
g_currentMission = { hud = hud, missionDynamicInfo = { isMultiplayer = false }, terrainRootNode = 5,
    missionInfo = { savegameIndex = 3, mapTitle = "Riverbend Springs" }, gameStarted = true,
    environment = T.env, placeableSystem = { placeables = {} }, vehicleSystem = { vehicles = {} },
    getNodeObject = function(self, id) return T.nodeObjects[id] end,
    addIngameNotification = function(self, kind, text) table.insert(T.notes, text) end }
g_modManager = { getActiveMods = function() return { { modName = "FS25_VideoStudio" } } end,
                 getModByName = function(self, n) return { version = "0.1.0.0" } end }
-- a harvester facing +Z at (100, 100, 50), 10 m long, 4 m wide, 4 m high, from a mod
local node = newNode(100, 100, 50)
T.tiger = { rootNode = node, components = { { node = node } }, size = { length = 10, width = 4, height = 4 },
    customEnvironment = "FS25_RopaTiger6S_ProEdition", configFileName = "tiger.xml", configurations = { baseColor = 1 } }
function T.tiger:getName() return "Tiger 6S" end
function T.tiger:getRootVehicle() return self end
function T.tiger:getChildVehicles() return { self } end
function T.tiger:getIsEnterable() return true end
function T.tiger:getOwnerFarmId() return 1 end
function T.tiger:getLastSpeed() return T.speed or 0 end
function T.tiger:getIsMotorStarted() return self.motorOn == true end
function T.tiger:startMotor() self.motorOn = true end
function T.tiger:setCruiseControlMaxSpeed(s) self.cruiseSpeed = s end
function T.tiger:setCruiseControlState(s) self.cruise = s end
function T.tiger:setLightsTypesMask(m) self.lights = m end
function T.tiger:setBeaconLightsVisibility(v) self.beacon = v end
T.tiger.spec_enterable = { cameras = { { isInside = true }, { isInside = false } } }
function T.tiger:setActiveCameraIndex(i) self.camIndex = i end
g_currentMission.vehicleSystem.vehicles = { T.tiger }
T.playerModel = true
g_localPlayer = { vehicle = T.tiger, graphicsComponent = {} }
function g_localPlayer.graphicsComponent:setModelVisibility(v) T.playerModel = v end
function g_localPlayer:getCurrentVehicle() return self.vehicle end
function g_localPlayer:getPosition() return 90, 100, 40 end
function g_localPlayer:requestToEnterVehicle(v) self.vehicle = v end
g_currentModName = "FS25_VideoStudio"
g_currentModDirectory = "C:/mods/FS25_VideoStudio/"
'''


def script_source(path=SCRIPT):
    """The script as the game reads it; GIANTS' `continue` (not Lua 5.1) as a no-op, like fs25_mod.py's check."""
    with open(path, encoding="utf-8") as f:
        return re.sub(r"continue", "do end", f.read())


def lua_list(t):
    return [t[i] for i in range(1, len(t) + 1)] if t is not None else []


class Mod:
    """A game with the mod loaded. extra: Lua run after the stubs, before the script."""
    def __init__(self, extra=None, load_map=True, script=SCRIPT):
        self.lua = _lupa.LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(STUBS)
        if extra:
            self.lua.execute(extra)
        self.lua.execute(script_source(script))
        self.T, self.VS, self.G = self.lua.eval("T"), self.lua.eval("VideoStudio"), self.lua.globals()
        self.frames = []          # per frame: (card kind or None, clip number or None, camera pose)
        if load_map:
            self.VS.loadMap(self.VS)

    def L(self, code):
        return self.lua.execute(code)

    def E(self, expr):
        return self.lua.eval(expr)

    def console(self, name, *args):
        c = self.T.commands[name]          # { method name, target }, like the game's console
        return c[2][c[1]](c[2], *args)

    def logs(self):
        return lua_list(self.T.logs)

    def frame(self):
        T, VS, G = self.T, self.VS, self.G
        T.rects = self.lua.table()
        VS.draw(VS)
        rects = lua_list(T.rects)
        kind = code = None
        if rects:
            r = rects[0]
            kind = "start" if (r[5], r[6], r[7]) == (1, 0, 1) else "end" if (r[5], r[6], r[7]) == (0, 1, 1) else "?"
            bits = [int(c[5]) for c in rects[1:9]]
            code = int("".join(map(str, bits)), 2) if len(bits) == 8 else None
        cam = VS.camera
        pose = None
        if cam is not None and G.g_cameraManager.active == cam:
            n = T.nodes[cam]
            pose = (n.x, n.y, n.z, n.dir[1], n.dir[2], n.dir[3], n.fov)
        self.frames.append((kind, code, pose))

    def run(self, seconds, step=1 / 60, record=True, each=None):
        T, VS = self.T, self.VS
        for _ in range(int(round(seconds / step))):
            T.now = T.now + step
            T.tickLoads()
            if each:
                each()
            VS.update(VS, step * 1000)
            if record:
                self.frame()

    def segments(self):
        """(kind, code, first, last) runs of cards in the recorded frames."""
        out, cur = [], None
        for i, (k, c, _) in enumerate(self.frames):
            if cur and (k, c) == tuple(cur[:2]):
                cur[3] = i
            else:
                if cur:
                    out.append(tuple(cur))
                cur = [k, c, i, i] if k else None
        if cur:
            out.append(tuple(cur))
        return out

    def clips(self):
        """(code, first frame, last frame) between each START card and the END card of its number."""
        segs = self.segments()
        out = []
        for i, s in enumerate(segs):
            if s[0] == "start":
                for e in segs[i + 1:]:
                    if e[0] == "end" and e[1] == s[1]:
                        out.append((s[1], s[3] + 1, e[2] - 1))
                        break
        return out

    def manifest(self):
        """The newest clip list (_clips_*.xml) as a list of {attribute: value}, and its root attributes."""
        paths = sorted(p for p in self.T.xmlSaved.keys() if "_clips_" in p)
        if not paths:
            return [], {}
        v = self.T.xmlSaved[paths[-1]]
        out, i = [], 0
        while v[f"clips.clip({i})#shot"] is not None:
            out.append({k.split("#")[1]: v[k] for k in v.keys() if k.startswith(f"clips.clip({i})#")})
            i += 1
        root = {k.split("#")[1]: v[k] for k in v.keys() if k.startswith("clips#")}
        return out, root
