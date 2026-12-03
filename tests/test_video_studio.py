"""Offline test of VideoStudio.lua: the game's engine functions are stubbed in Lua (lupa).

    python tests/test_video_studio.py

Checks the clips (START/END cards with the clip number, the camera path, framing, HUD and camera
restored), the shots and their options, the showcase, every color (copies, one distance, the camera
carrying on round), getting round obstacles, the time-lapse, moving machines (follow, tripod), lights,
driving, the clip list (_clips_*.xml) and the autorun, in Lua 5.1 (tests/harness.py).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

MOD = Mod(load_map=False)
lua, T, VS, G = MOD.lua, MOD.T, MOD.VS, MOD.G
FRAMES = MOD.frames
run, frame, segments, clips, console = MOD.run, MOD.frame, MOD.segments, MOD.clips, MOD.console


def manifest():
    return MOD.manifest()[0]


def reset_frames():
    FRAMES.clear()


def in_frame(pose, points, fov_deg, aspect=16 / 9):
    """Every point inside the picture of a camera at pose (looking along -dir)."""
    cx, cy, cz, dx, dy, dz, _ = pose
    l = math.sqrt(dx * dx + dy * dy + dz * dz)
    fwd = (-dx / l, -dy / l, -dz / l)
    up0 = (0, 1, 0)
    right = (fwd[1] * up0[2] - fwd[2] * up0[1], fwd[2] * up0[0] - fwd[0] * up0[2], fwd[0] * up0[1] - fwd[1] * up0[0])
    rl = math.sqrt(sum(c * c for c in right))
    right = tuple(c / rl for c in right)
    up = (right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0])
    tv = math.tan(math.radians(fov_deg) / 2)
    worst = 0
    for p in points:
        v = (p[0] - cx, p[1] - cy, p[2] - cz)
        z = sum(a * b for a, b in zip(v, fwd))
        if z <= 0:
            return False, 9
        x = sum(a * b for a, b in zip(v, right)) / z / (tv * aspect)
        y = sum(a * b for a, b in zip(v, up)) / z / tv
        worst = max(worst, abs(x), abs(y))
    return worst <= 1.0, worst

TIGER_CORNERS = [(100 + dx, 100 + dy, 50 + dz) for dx in (-2, 2) for dy in (0, 4) for dz in (-5, 5)]

# ---------------------------------------------------------------- load
VS.loadMap(VS)
check(all(T.commands[c] is not None for c in ('vsShot', 'vsShowcase', 'vsStop', 'vsLight', 'vsDrive', 'vsWork', 'vsTarget')),
      'console commands registered')

# ---------------------------------------------------------------- one orbit
console('vsShot', 'orbit', 'dur=6')
check(T.hud.visible is False, 'CLIP-003 HUD hidden while filming')
run(0.05)
check(FRAMES[-1][0] == 'start' and FRAMES[-1][1] == 1, 'CLIP-010 CLIP-012 START card with clip number 1 right away')
run(3.2 + 6 + 0.6)
segs = segments()
check([s[0] for s in segs] == ['start', 'end'], f'CLIP-010 one START then one END card ({[s[0] for s in segs]})')
cl = clips()
check(len(cl) == 1 and cl[0][0] == 1, 'CLIP-011 the clip is found between its cards (number read from the 8 cells)')
roll = [FRAMES[i][2] for i in range(cl[0][1], cl[0][2] + 1)]
check(abs(len(roll) / 60 - 6) < 0.1, f'CLIP-021 SHOT-011 clip is 6 s long ({len(roll) / 60:.2f} s)')
dists = [math.dist(p[:3], (100, 102, 50)) for p in roll]
check(max(dists) - min(dists) < 0.05, f'FRAME-012 orbit keeps one distance ({min(dists):.2f}..{max(dists):.2f} m)')
angles = [math.degrees(math.atan2(p[0] - 100, p[2] - 50)) % 360 for p in roll]
turned = sum(((angles[i + 1] - angles[i] + 180) % 360) - 180 for i in range(len(angles) - 1))
check(abs(abs(turned) - 360) < 3, f'SHOT-003 orbit turns all the way round ({turned:.0f} degrees)')
fits = [in_frame(p, TIGER_CORNERS, 40) for p in roll[::20]]
check(all(f[0] for f in fits), f'FRAME-010 the whole machine is in the picture all the way round (worst {max(f[1] for f in fits):.2f})')
check(max(f[1] for f in fits) > 0.6, 'FRAME-010 and it fills the picture (not a speck)')
speeds = [math.dist(roll[i][:3], roll[i + 1][:3]) for i in range(len(roll) - 1)]
check(speeds[0] < speeds[len(speeds) // 2] / 5, 'SHOT-007 eased: starts slowly')
check(T.hud.visible is True and G.g_cameraManager.active == 999, 'CLIP-003 HUD and the player camera back afterwards')
m = manifest()
check(len(m) == 1 and m[0]['shot'] == 'orbit' and m[0]['code'] == '1' and m[0]['what'] == 'Tiger 6S'
      and m[0]['mod'] == 'FS25_RopaTiger6S_ProEdition', f'LIST-011 clip list written ({m[:1]})')
check(abs(float(m[0]['duration']) - 6) < 0.05, 'LIST-011 clip list has the length')
check(any('FS25_RopaTiger6S_ProEdition/_clips_' in p for p in T.xmlSaved.keys()), "LIST-001 LIST-002 clip list in the subject's mod folder")

# ---------------------------------------------------------------- quiet: other mods' drawing hidden, cards still drawn
reset_frames()
console('vsShot', 'static', 'dur=1')
run(0.2)
before = len(lua_list(T.rects))
check(FRAMES[-1][0] == 'start', 'CLIP-013 card drawn while the drawing functions are muted')
G.drawFilledRect(0, 0, 1, 1, 1, 1, 1, 1)
check(len(lua_list(T.rects)) == before, "QUIET-001 others' drawFilledRect does nothing during a clip")
run(5)
G.drawFilledRect(0, 0, 1, 1, 1, 1, 1, 1)
check(len(lua_list(T.rects)) > 0, 'QUIET-003 drawFilledRect back after the run')

# ---------------------------------------------------------------- menu clips: only other mods' drawing goes
lua.execute("""
FS25_Filmed = setmetatable({}, { __index = _G })
FS25_Other = setmetatable({}, { __index = _G })
T.mods = g_modManager.getActiveMods
g_modManager.getActiveMods = function() return { { modName = "FS25_VideoStudio" }, { modName = "FS25_Filmed" }, { modName = "FS25_Other" } } end
""")
console('vsFolder', 'FS25_Filmed')
reset_frames()
console('vsShot', 'ui', 'dur=1')
run(0.5)
lua.execute("T.drawn = 0; FS25_Other.renderText(0, 0, 1, 'Courseplay'); T.otherDrew = T.drawn; FS25_Filmed.renderText(0, 0, 1, 'sheet'); renderText(0, 0, 1, 'menu')")
check(T.otherDrew == 0 and T.drawn == 2, f"QUIET-010 menu clip: another mod's text hidden, the filmed mod's and the game's drawn ({T.otherDrew}, {T.drawn})")
run(5)
lua.execute("T.drawn = 0; FS25_Other.renderText(0, 0, 1, 'Courseplay')")
check(T.drawn == 1 and lua.eval("rawget(FS25_Other, 'renderText')") is None, "QUIET-003 the other mod's drawing back after the clip")
reset_frames()
console('vsShot', 'ui', 'dur=1', 'keep=FS25_Other')
run(0.5)
lua.execute("T.drawn = 0; FS25_Other.renderText(0, 0, 1, 'AutoDrive HUD')")
check(lua.eval("T.drawn") == 1, "QUIET-010 keep=: the mod named there still draws in a menu clip (a HUD the filmed mod sits on)")
run(5)
console('vsFolder')
lua.execute("g_modManager.getActiveMods = T.mods")

# ---------------------------------------------------------------- cards drawn last, after mods that draw after the mission
lua.execute("""
T.order = {}
local mine = FSBaseMission.draw
FSBaseMission.draw = function(...) mine(...) table.insert(T.order, 'modwindow') end      -- e.g. Mod Reveal
""")
reset_frames()
console('vsShot', 'static', 'dur=1')
lua.execute("T.order = {}; T.rects = {}; FSBaseMission.draw(g_currentMission)")
order = lua_list(T.order)
check(order[:1] == ['modwindow'] and len(lua_list(T.rects)) > 0, 'CLIP-014 cards drawn after a window another mod draws after the mission')
run(6, record=False)

# ---------------------------------------------------------------- options
c = VS.makeClip(VS, 'orbit', VS.parseOptions(VS, lua.table('dur=20', 'deg=180', 'elev=8', 'dist=1.2', 'fov=30', 'dir=-1')))
check(c.dur == 20 and c['from'].a == 35 and c.to.a == 35 - 180 and c['from'].e == 8 and abs(c['from'].d - 1.2) < 1e-9 and c.fov == 30,
      'SHOT-011 SHOT-012 SHOT-014 options: dur, deg, dir=-1, elev, dist, fov')
c = VS.makeClip(VS, 'arc', VS.parseOptions(VS, lua.table('side=right')))
check(c['from'].a == -15 and c.to.a == -70 and c.fixedAngle, 'SHOT-013 SHOT-016 side=right mirrors the arc, angle fixed')
c = VS.makeClip(VS, 'pushin', VS.parseOptions(VS, lua.table('a0=90', 'd1=0.8', 'ease=linear')))
check(c['from'].a == 90 and c.to.d == 0.8 and c.ease == 'linear', 'SHOT-015 SHOT-017 raw pose keys a0= d1=, ease')
c = VS.makeClip(VS, 'follow', VS.parseOptions(VS, lua.table('dur=0')))
check(c.untilStopped and c.dur == 300, 'SHOT-011 dur=0: until stopped, 300 s at most')
c = VS.makeClip(VS, 'ui', VS.parseOptions(VS, lua.table('dur=0', 'max=900', 'hand=FS25_X')))
check(c.untilStopped and c.dur == 900, 'SHOT-011 dur=0 max=900: a long one filmed by hand (hand= is for the runner, ignored)')
lua.execute("T.help = true; function T.hud:setInputHelpVisible(v) T.help = v end")
reset_frames()
console('vsShot', 'ui', 'dur=1', 'help=0')
run(0.5)
check(lua.eval("T.help") is False, 'CLIP-032 help=0: the F1 box hidden while the clip rolls')
run(5)
check(lua.eval("T.help") is True, 'CLIP-032 help=0: the F1 box back after the clip')

# ---------------------------------------------------------------- showcase
reset_frames()
T.xmlSaved = lua.table()
T.date = "20261120_121000"
console('vsShowcase', 'quick')
run(60)
cl = clips()
m = manifest()
nums = [c[0] for c in cl]
check(len(cl) == 4 and nums == list(range(nums[0], nums[0] + 4)), f'SHOT-030 CLIP-012 showcase quick: 4 clips, numbered on ({nums})')
check([x['shot'] for x in m] == ['pushin', 'orbit', 'arc', 'drone'], 'SHOT-030 LIST-013 in the clip list in order')
gaps = [cl[i + 1][1] - cl[i][2] for i in range(len(cl) - 1)]
check(all(g > 60 for g in gaps), 'CLIP-020 cards cover the camera jump between clips (a second or more)')
check(VS.run is None and T.hud.visible, 'CLIP-003 run over, HUD back')

# ---------------------------------------------------------------- obstacle: the arc goes round the other side
reset_frames()
T.obstacles = lua.table(lua.table())
obs = T.obstacles[1]
obs.id, obs.x, obs.y, obs.z, obs.r = 77, 106.2, 102, 57.4, 1.5   # a pole on the front-left, between the arc and the machine
console('vsShot', 'arc', 'dur=2')
run(0.1)
check(VS.clip['from'].a < 0, f"FRAME-031 arc blocked on the left: taken on the right (from a={VS.clip['from'].a})")
check(any('in the way' in l for l in lua_list(T.logs)), 'FRAME-031 logged what was in the way')
run(8)
T.obstacles = lua.table()

# ---------------------------------------------------------------- every color
reset_frames()
T.date = "20261120_122000"
console('vsShot', 'colors', 'dur=1.5', 'deg=40')
run(0.1)
check(T.nodes[T.tiger.rootNode].visible is False, 'COLOR-021 the machine hidden while its copies are filmed')
run(40)
cl = clips()
m = [x for x in manifest() if x['shot'] == 'colors']
check(len(cl) == 4 and [x['color'] for x in m] == ['Red', 'Green', 'Blue', 'Black'], f"COLOR-003 LIST-012 one clip per selectable color ({[x.get('color') for x in m]})")
check(len(lua_list(T.copiesLoaded)) == 4 and len(lua_list(T.deleted)) == 4, 'COLOR-020 COLOR-021 a copy per color, all deleted again')
check(all(not c.cfg is None for c in lua_list(T.copiesLoaded)) and [c.cfg.baseColor for c in lua_list(T.copiesLoaded)] == [1, 2, 4, 5],
      'COLOR-020 copies in each color')
ends = [FRAMES[c[2]][2] for c in cl]
starts = [FRAMES[c[1]][2] for c in cl]
jumps = [math.dist(ends[i][:3], starts[i + 1][:3]) for i in range(len(cl) - 1)]
step = math.dist(FRAMES[cl[0][1]][2][:3], FRAMES[cl[0][1] + 1][2][:3])
check(max(jumps) < step * 3 + 0.01, f'COLOR-011 the camera carries on where the last color stopped (jump {max(jumps):.3f} m, a frame {step:.3f} m)')
dd = [math.dist(FRAMES[c[1]][2][:3], (100, 102, 50)) for c in cl]
check(max(dd) - min(dd) < 0.01, 'COLOR-012 one distance for every color')
check(T.nodes[T.tiger.rootNode].visible is True, 'COLOR-021 the machine shown again')

# ---------------------------------------------------------------- time-lapse
reset_frames()
T.env.timeLog = lua.table()
T.env.dayTime = 9 * 3600000
console('vsShot', 'timelapse', 'dur=4', 'from=6', 'to=20')
run(10)
hours = [t / 3600000 for t in lua_list(T.env.timeLog)]
check(min(hours) < 6.5 and max(hours) > 19.5, f'WORK-010 time-lapse runs the clock from 6 to 20 ({min(hours):.1f}..{max(hours):.1f})')
check(T.env.dayTime == 9 * 3600000, 'WORK-011 and puts it back afterwards')

# ---------------------------------------------------------------- moving machine: follow and tripod
def drive():
    n = T.nodes[T.tiger.rootNode]
    n.z = n.z + (8 / 3.6) / 60          # 8 km/h forward (+Z)
T.speed = 8
reset_frames()
console('vsShot', 'follow', 'dur=4')
run(10, each=drive)
cl = clips()
roll = [FRAMES[i][2] for i in range(cl[0][1], cl[0][2] + 1)]
n = T.nodes[T.tiger.rootNode]
behind = [p[2] for p in roll]
check(behind[-1] > behind[0] + 5, 'WORK-001 follow: the camera drives along')
check(all(p[2] < 50 + 0.0 + (i / 60 + 3) * 8 / 3.6 + 10 for i, p in enumerate(roll)), 'WORK-001 SHOT-005 and stays behind the machine')
reset_frames()
console('vsShot', 'flypast', 'dur=4')
run(10, each=drive)
cl = clips()
roll = [FRAMES[i][2] for i in range(cl[0][1], cl[0][2] + 1)]
check(max(math.dist(roll[0][:3], p[:3]) for p in roll) < 1e-6, 'WORK-002 flypast: the camera stands still')
check(abs(roll[0][1] - 101.4) < 0.75, f'WORK-002 on a tripod 1.4 m above the ground ({roll[0][1] - 100:.2f} m)')
dirs = [math.degrees(math.atan2(p[3], p[5])) for p in roll]
check(max(dirs) - min(dirs) > 20, 'WORK-002 and turns to watch it go past')
T.speed = 0

# ---------------------------------------------------------------- stop
reset_frames()
console('vsShot', 'orbit', 'dur=30')
run(5)
check(console('vsStop').startswith('Stopping'), 'CLIP-040 vsStop while rolling')
run(1)
segs = segments()
check(segs[-1][0] == 'end' and VS.run is None, 'CLIP-040 ends with an END card and the run is over')

# ---------------------------------------------------------------- own camera
reset_frames()
G.g_cameraManager.active = 999
console('vsShot', 'pov', 'dur=1')
run(4)
check(all(f[2] is None for f in FRAMES), 'CLIP-031 SHOT-006 pov: our camera never takes over')
check(any(f[0] == 'start' for f in FRAMES) and any(f[0] == 'end' for f in FRAMES), 'CLIP-031 pov: still has its cards')

# ---------------------------------------------------------------- light, driving, working
console('vsLight', 'night')
check(T.tiger.lights == 15 and abs(T.env.dayTime / 3600000 - 22.75) < 0.01, 'LIGHT-001 LIGHT-007 night: 22:45, vehicle lights on')
console('vsLight', 'golden')
check(T.tiger.lights == 0 and abs(T.env.dayTime / 3600000 - 18.5) < 0.01, 'LIGHT-001 LIGHT-007 golden: 18:30, lights off again')
console('vsLight', 'off')
check(VS.light is None, 'light off: back to the old time')
r = console('vsDrive', '8')
check(T.tiger.cruise == 1 and T.tiger.cruiseSpeed == 8 and T.tiger.motorOn, f'VEH-020 vsDrive 8: engine on, cruise control at 8 ({r})')
console('vsDrive', 'stop')
check(T.tiger.cruise == 0, 'VEH-020 vsDrive stop')

# ---------------------------------------------------------------- the sun
sun = lua.eval('T.newNode(0, 0, 0)')
T.nodes[sun].dir = lua.table(1, -0.3, 0)        # the light node's +Z points down and to +X: flipped, the sun is up towards -X
T.env.lighting.sunLightId = sun
yaw, up, how = VS.sunYaw(VS)
check(abs(math.degrees(yaw) - (-90)) < 1e-6 or abs(math.degrees(yaw) + 90) < 1e-6, f"FRAME-040 sun direction from the light node ({math.degrees(yaw):.0f} degrees, via {how})")
check(up > 10, f"FRAME-040 sun above the horizon ({up:.0f} degrees)")
T.env.lighting.sunLightId = None

# ---------------------------------------------------------------- vsMove: to open ground and back
lua.execute("""
function T.tiger:setAbsolutePosition(x, y, z, rx, ry, rz, parts) local n = T.nodes[self.rootNode]; n.x, n.y, n.z = x, y, z end
function T.tiger:removeFromPhysics() self.physics = false end
function T.tiger:addToPhysics() self.physics = true end
""")
n = T.nodes[T.tiger.rootNode]
home = (n.x, n.z)
T.obstacles = lua.table(lua.table())     # a shed right where it stands: the first spots that fit are further out
T.obstacles[1].id, T.obstacles[1].x, T.obstacles[1].y, T.obstacles[1].z, T.obstacles[1].r = 88, n.x, 102, n.z, 3
lua.execute("""
function overlapBox(x, y, z, rx, ry, rz, ex, ey, ez, cb, target)
    for _, o in ipairs(T.obstacles) do
        if math.abs(o.x - x) < ex + o.r and math.abs(o.z - z) < ez + o.r then target[cb](target, o.id) end
    end
end
""")
r = console('vsMove')
moved = math.dist((n.x, n.z), home)
check(r.startswith('Moved Tiger 6S') and moved >= 40 and T.tiger.physics, f'PLACE-001 PLACE-002 PLACE-005 vsMove: {r} ({moved:.0f} m)')
check(console('vsMove').startswith('Already moved'), 'PLACE-007 only once')
r = console('vsMove', 'back')
check(abs(n.x - home[0]) < 1e-6 and abs(n.z - home[1]) < 1e-6, f'PLACE-020 vsMove back: where it was ({r})')
# a shed outside the cleared box but where the camera goes round the first place: not that place
T.obstacles[2] = lua.table()
T.obstacles[2].id, T.obstacles[2].x, T.obstacles[2].y, T.obstacles[2].z, T.obstacles[2].r = 89, home[0], 102, home[1] + 40 + 30, 3
lua.execute("VideoStudio.SPOT_VIEW = 8")
r = console('vsMove')
spot = (n.x, n.z)
check(r.startswith('Moved Tiger 6S') and math.dist(spot, (home[0], home[1] + 40)) > 1 and 'may be in some views' not in r,
      f'PLACE-003 vsMove: not where a shed is in the camera views ({r}, at {spot[0] - home[0]:.0f}, {spot[1] - home[1]:.0f})')
console('vsMove', 'back')
T.obstacles[2].x = home[0] + 1000
lua.execute("VideoStudio.SPOT_VIEW = 3.0")
G.overlapBox = None
T.obstacles = lua.table()

# ---------------------------------------------------------------- vsMove tree: next to a tree it can reach
lua.execute("""
ClassIds = { SHAPE = 1 }
RigidBodyType = { STATIC = 1, DYNAMIC = 2 }
function getHasClassId(id, c) return T.trees[id] ~= nil end
function getSplitType(id) return 1 end
function getUserAttribute(id, name) return nil end
function getRigidBodyType(id) return T.trees[id].log and 2 or 1 end
local o = T.nodes[T.tiger.rootNode]
T.trees = {}
T.treeA = T.newNode(o.x + 30, 100, o.z)                 -- the nearest standing tree
T.treeB = T.newNode(o.x + 30, 100, o.z + 9)             -- its neighbor: the side towards it is blocked
T.logC = T.newNode(o.x + 10, 100, o.z)                  -- a felled log: not a tree to fell
T.stumpD = T.newNode(o.x + 15, 100, o.z - 3)            -- a stump left by felling (static, but cut)
T.trees[T.treeA], T.trees[T.treeB], T.trees[T.logC], T.trees[T.stumpD] = {}, {}, { log = true }, { cut = true }
function getIsSplitShapeSplit(id) return T.trees[id].cut == true end
function overlapSphere(x, y, z, r, cb, target)
    for id in pairs(T.trees) do
        local p = T.nodes[id]
        if (p.x - x) ^ 2 + (p.z - z) ^ 2 <= r * r then target[cb](target, id) end
    end
end
T.tiger.setAbsolutePosition = function(self, x, y, z, rx, ry, rz) local p = T.nodes[self.rootNode]; p.x, p.y, p.z, T.movedYaw = x, y, z, ry end
""")
r = console('vsMove', 'tree')
a, b = T.nodes[T.treeA], T.nodes[T.treeB]
d_a, d_b = math.dist((n.x, n.z), (a.x, a.z)), math.dist((n.x, n.z), (b.x, b.z))
yaw = T.movedYaw
facing = (math.sin(yaw) * (a.x - n.x) + math.cos(yaw) * (a.z - n.z)) / d_a
check(r.startswith('Moved Tiger 6S') and abs(d_a - 7) < 0.01, f'PLACE-010 PLACE-011 PLACE-013 vsMove tree: 7 m from the nearest tree ({r}, {d_a:.2f} m)')
check(facing > 0.999, f'PLACE-011 and facing it ({facing:.3f})')
check(d_b > 6.5, f'PLACE-012 clear of the next tree ({d_b:.1f} m)')
r = console('vsMove', 'back')
check(abs(n.x - home[0]) < 1e-6 and abs(n.z - home[1]) < 1e-6, f'PLACE-020 vsMove back after a tree: where it was ({r})')
lua.execute("T.trees = {}")
check(console('vsMove', 'tree').startswith('No tree'), 'PLACE-013 no tree around: says so, nothing moved')
lua.execute("overlapSphere, ClassIds, RigidBodyType, getHasClassId, getSplitType, getUserAttribute, getRigidBodyType, getIsSplitShapeSplit = nil")

# ---------------------------------------------------------------- already sitting in the target; powered keys
console('vsTarget', 'Tiger')
r = console('vsEnter')
check(r.startswith('Already in Tiger') and lua.eval('g_localPlayer.vehicle == T.tiger'), f'VEH-010 vsEnter while sitting in the target: stays in ({r})')
lua.execute("T.tiger.motorOn = false; function T.tiger:setIsTurnedOn(on) self.turnedOn = on end")
r = console('vsPower')
check(T.tiger.motorOn and T.tiger.turnedOn, f'VEH-022 vsPower: engine running, machine switched on ({r})')
lua.execute("T.saved = 0; function g_currentMission:saveSavegame() T.saved = T.saved + 1 end")
r = console('vsSave')
check(lua.eval("T.saved") == 1 and r == 'Saving the game', f'VEH-032 vsSave: the game saves now ({r})')
lua.execute("g_currentMission.saveSavegame = nil")
lua.execute("""
T.tiger.spec_foldable = { turnOnFoldDirection = -1, foldingParts = { { animationName = 'fold' } }, foldAnimTime = 1, foldMoveDirection = 0 }
function T.tiger:setFoldDirection(d) T.foldDir = d end
""")
r = console('vsUnfold')
check(lua.eval("T.foldDir") == -1 and r.startswith('Unfolding 1 part'), f'VEH-023 vsUnfold: the way it works ({r})')
r = console('vsUnfold', 'fold')
check(lua.eval("T.foldDir") == 1 and r.startswith('Folding'), f'VEH-023 vsUnfold fold: folded again ({r})')
lua.execute("""
T.copy = { spec_foldable = { foldingParts = { { animationName = 'fold' } } }, times = {} }
function T.copy:setAnimationTime(name, t) self.times[name] = t end
function T.tiger:getAnimationTime(name) return 0 end
T.tiger.spec_foldable.foldAnimTime, T.tiger.spec_foldable.foldMoveDirection = 0, -1
VideoStudio:mirrorFold(T.copy, T.tiger)
""")
check(lua.eval("T.copy.times.fold") == 0 and lua.eval("T.copy.spec_foldable.foldMoveDirection") == -1,
      'COLOR-024 a color copy: unfolded at once like the original')
lua.execute("T.tiger.spec_foldable = nil; T.tiger.setFoldDirection = nil; T.tiger.getAnimationTime = nil")
lua.execute("T.tiger.setIsTurnedOn = nil; T.tiger.turnedOn = nil; VideoStudio.target = nil")

# ---------------------------------------------------------------- building on foot: the player model hidden
g = G.g_localPlayer
g.vehicle = None
T.tiger.customEnvironment = None
bnode = lua.eval('T.newNode(200, 100, 200)')
bld = lua.eval('{}')
bld.rootNode = bnode
bld.customEnvironment = 'FS25_PigBarnWithRobot'
lua.execute('function T.bldName() return "Pig Barn" end')
bld.getName = lua.eval('function(self) return "Pig Barn" end')
G.g_currentMission.placeableSystem.placeables = lua.table(bld)
lua.execute('function g_localPlayer:getPosition() return 190, 100, 190 end')
G.g_currentMission.vehicleSystem.vehicles = lua.table()
reset_frames()
console('vsShot', 'drone', 'dur=1')
run(0.5)
check(T.playerModel is False, 'CLIP-033 on foot: the player model hidden while filming')
check(VS.clip.subject.what == 'Pig Barn', 'FRAME-001 on foot: the nearest building is filmed')
run(5)
check(T.playerModel is True, 'CLIP-033 and shown again afterwards')

# ---------------------------------------------------------------- a building framed by its meshes, not its yard
lua.execute("""
T.children = {}
function getNumOfChildren(n) return #(T.children[n] or {}) end
function getChildAt(n, i) return T.children[n][i + 1] end
T.spheres = {}
function getShapeWorldBoundingSphere(n) local s = T.spheres[n]; if s then return s[1], s[2], s[3], s[4] end return 0, 0, 0, 0 end
local root = T.newNode(500, 100, 500)
local barn, roof, fence = T.newNode(), T.newNode(), T.newNode()
T.children[root] = { barn, roof, fence }
T.spheres[barn] = { 500, 108, 500, 20 }
T.spheres[roof] = { 500, 118, 504, 8 }
T.spheres[fence] = { 580, 101, 500, 1.5 }       -- the pasture fence, 80 m away
T.yardBarn = { rootNode = root, customEnvironment = 'FS25_X',
    spec_placement = { testAreas = {} } }
function T.yardBarn:getName() return 'Yard Barn' end
""")
corners = lua_list(VS.placeableCorners(VS, T.yardBarn))
xs = [c[1] for c in corners]
check(len(corners) == 8 and max(xs) < 520 and min(xs) > 480, f"FRAME-021 building box from its meshes: {min(xs):.0f}..{max(xs):.0f} m, the fence 80 m off left out")
check(any('by its meshes' in l for l in lua_list(T.logs)), 'FRAME-023 its size logged')
# with a placement area: its footprint, as high as the meshes standing on it
lua.execute('''
local s, e = T.newNode(488, 100, 485), T.newNode(512, 100, 515)
T.yardBarn.spec_placement.testAreas = { { startNode = s, endNode = e } }
''')
VS.sizeLogged = None
corners = lua_list(VS.placeableCorners(VS, T.yardBarn))
xs, ys = [c[1] for c in corners], [c[2] for c in corners]
check(min(xs) == 488 and max(xs) == 512 and max(ys) > 118, f"FRAME-020 area footprint {min(xs):.0f}..{max(xs):.0f}, mesh height {max(ys) - 100:.0f} m")
G.getShapeWorldBoundingSphere = None

# ---------------------------------------------------------------- autorun
reset_frames()
T.xmlFiles['C:/profile/modSettings/FS25_VideoStudio/autorun.xml'] = lua.table(**{
    'autorun#savegame': '3', 'autorun#created': '20261120_120500',
    'autorun.step(0)': 'vsLight golden', 'autorun.step(1)': 'vsShot static dur=2', 'autorun.step(2)': 'wait 1',
    'autorun.step(3)': 'quit'})
T.date = "20261120_121500"
VS.autorunChecked = None
run(30)
logs = lua_list(T.logs)
check(any('autorun: started, 4 steps' in l for l in logs), 'AUTO-001 AUTO-010 autorun read')
check(any('step 2/4 vsShot static dur=2' in l for l in logs) and T.exited, 'AUTO-011 AUTO-013 autorun ran the steps, waited for the clip, quit')
check(T.xmlFiles['C:/profile/modSettings/FS25_VideoStudio/autorun.xml'] is None, 'AUTO-004 autorun file deleted once read')

done()
