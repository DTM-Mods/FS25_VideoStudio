"""Every color (COLOR); light presets, mist, weather and the vehicle lights (LIGHT).

    python tests/test_mod_colors.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

COPIES = """
function T.tickLoads()
    for i = #T.loads, 1, -1 do
        local l = T.loads[i]
        if T.now >= l.at then
            table.remove(T.loads, i)
            local node = T.newNode(l.data.pos[1], l.data.pos[2], l.data.pos[3])
            local copy = { rootNode = node, components = { { node = node } }, cfg = l.data.configurations, data = l.data,
                           places = {}, anims = 0, like = l.args.like, deletedBefore = #T.deleted }
            function copy:delete() table.insert(T.deleted, self) end
            function copy:setAbsolutePosition(x, y, z, rx, ry, rz, parts) table.insert(self.places, parts == nil and "root" or #parts) end
            if T.copyFold then
                copy.spec_foldable = { foldingParts = { { animationName = "fold" } } }
                function copy:setAnimationTime(n, t) self.anims = self.anims + 1 end
            end
            table.insert(T.copiesLoaded, copy)
            l.cb(l.target, { copy }, T.loadState or VehicleLoadingState.OK, l.args)
        end
    end
end
"""


def picked(m, configs, titles=None, name=None):
    """pickColorConfig on a store item with these configurations {name: [choice names]} and titles {name: title}"""
    lua = m.lua
    picked.n = getattr(picked, "n", 0) + 1
    item = lua.table(xmlFilename=f"item{picked.n}.xml",
                     configurations=lua.table_from({k: lua.table(*[lua.table(name=n, index=i + 1) for i, n in enumerate(v)])
                                                    for k, v in configs.items()}))
    m.T.xmlFiles[item.xmlFilename] = lua.table_from({f"vehicle.{k}Configurations#title": t for k, t in (titles or {}).items()})
    return m.VS.pickColorConfig(m.VS, item, name)


# ---------------------------------------------------------------- which colors
m = Mod()
m.L("g_i18n = { getText = function(self, key) if key == 'cfg_paint' then return 'Paint job' end return key end }")
two = ["A", "B"]
check(picked(m, {"baseColor": two, "rimColor": two}, name="rimColor") == "rimColor"
      and picked(m, {"baseColor": two}, name="wrappingColor") is None, "COLOR-001 config= when the item has it")
check(picked(m, {"baseColor": two, "designColor": two}, {"baseColor": "Rim color", "designColor": "$l10n_cfg_paint"}) == "designColor",
      "COLOR-001 a title (with its l10n text) that says paint wins")
check(picked(m, {"baseColor": two, "rimColor": two}, {"baseColor": "Wheel color", "rimColor": "Accent"}) == "rimColor",
      "COLOR-001 else the first whose title names no other part")
check(picked(m, {"baseColor": two, "rimColor": two}, {"baseColor": "Wheel color", "rimColor": "Seat"}) == "baseColor"
      and picked(m, {"baseColor": ["A"], "rimColor": two}) == "rimColor",
      "COLOR-001 else the first of them; one with a single choice doesn't count")
check(picked(m, {"zebraColor": two, "cabinColor": two, "axisColor": ["A"], "tires": two}) == "cabinColor"
      and picked(m, {"tires": two}) is None, "COLOR-001 else any with color in its name (alphabetical); none: nil")

m = Mod()
m.L("T.storeItem.configurations = { wheels = { { name = 'A' }, { name = 'B' } } }")
m.console("vsShot", "colors")
m.console("vsShot", "static", "dur=1")
check(m.VS.clip.shot == "static" and "[VideoStudio] Colors: Tiger 6S has no color option: skipped" in m.logs(),
      "COLOR-002 no color option: logged, the next clip plays")
m.run(6, record=False)
m.console("vsShot", "colors", "config=rimColor")
check("[VideoStudio] Colors: Tiger 6S has no color option called rimColor: skipped" in m.logs(), "COLOR-002 with the name asked for")

m = Mod()
m.L("local list = {} for i = 1, 20 do list[i] = { name = 'C' .. i, index = i, isSelectable = (i ~= 7) } end; T.storeItem.configurations = { baseColor = list }")
m.console("vsShot", "colors", "max=5", "dur=0.5")
m.run(60, record=False)
got = [c.cfg.baseColor for c in lua_list(m.T.copiesLoaded)]
n_sel = 19
want = [[i for i in range(1, 21) if i != 7][int(k * (n_sel - 1) / 4 + 0.5)] for k in range(5)]
check(got == want and got[0] == 1 and got[-1] == 20, f"COLOR-003 max=5 of 19 selectable: spread, first and last in ({got})")
for mx in ("1", "0", "1.7"):
    m = Mod()
    m.L("local list = {} for i = 1, 20 do list[i] = { name = 'C' .. i, index = i, isSelectable = (i ~= 7) } end; T.storeItem.configurations = { baseColor = list }")
    m.console("vsShot", "colors", "max=" + mx, "dur=0.5")
    m.run(20, record=False)
    got = [c.cfg.baseColor for c in lua_list(m.T.copiesLoaded)]
    check(got == [1] and any("Colors of Tiger 6S: 1 of 19 x baseColor" in l for l in m.logs()),
          f"COLOR-004 max={mx}: only the first choice is filmed ({got})")

# ---------------------------------------------------------------- the clips
m = Mod(extra=COPIES)
clips = []


def watch():
    c = m.VS.clip
    if c is not None and c.color is not None and (not clips or clips[-1][0] != c.number):
        clips.append((c.number, c.color, c["from"].a, c.to.a, c.D, c.ease))


m.console("vsShot", "colors", "dur=1.5", "angle=10", "deg=60", "max=3")
m.console("vsShot", "static", "dur=1")
m.run(30, each=watch)
lst, _ = m.manifest()
check([c["shot"] for c in lst] == ["colors", "colors", "colors", "static"]
      and all(abs(float(c["duration"]) - 1.5) < 0.03 for c in lst[:3]) and all(c[5] == "linear" for c in clips),
      f"COLOR-010 one linear clip per color of dur=, before what was queued after ({[c['shot'] for c in lst]})")
check([(c[2], c[3]) for c in clips] == [(10, 30), (30, 50), (50, 70)], f"COLOR-011 the sweep split over the colors ({clips})")
check(len({round(c[4], 9) for c in clips}) == 1, "COLOR-012 one distance for every color")
segs = [s for s in m.segments() if s[0] == "start"]
lens = [s[3] - s[2] + 1 for s in segs]
check(abs(lens[0] - (0.5 + 3.0) * 60) <= 2 and abs(lens[1] - (0.5 + 1.6) * 60) <= 2 and abs(lens[2] - (0.5 + 1.6) * 60) <= 2,
      f"COLOR-013 COLOR-020 START card while the copy loads (0.5 s here), then 3.0 s first and 1.6 s for later colors ({lens})")
check(m.T.nodes[m.T.tiger.rootNode].visible is True and len(lua_list(m.T.deleted)) == 3,
      "COLOR-021 the next clip that isn't a color: copies deleted, the machine shown")
check([c["color"] for c in lst[:3]] == ["Red", "Blue", "Black"] and [c["colorIndex"] for c in lst[:3]] == ["1", "2", "3"]
      and all(c["colorCount"] == "3" for c in lst[:3]), "COLOR-020 the clip list gets the color, its place and the count")

m = Mod(extra=COPIES)
m.L("""T.tiger.configurations = { baseColor = 1, wheels = 3 }
function VehicleLoadingData:setIgnoreShopOffset(v) self.ignoreOffset = v end
function VehicleLoadingData:setOwnerFarmId(id) self.farm = id end
T.nodes[T.tiger.rootNode].rot = { 0, 0.7, 0 }
T.storeItem.configurations.baseColor[5].name = nil""")
m.console("vsShot", "colors", "dur=0.5", "max=2")
m.run(0.2)
loading = (m.VS.clip.state, m.frames[-1][0])
m.run(1)
d = lua_list(m.T.loads)[0].data if lua_list(m.T.loads) else lua_list(m.T.copiesLoaded)[0].data
check(loading == ("loading", "start") and d.storeItem.xmlFilename == "tiger.xml" and d.configurations.baseColor == 1
      and d.configurations.wheels == 3 and lua_list(d.pos) == [100, 100, 50] and lua_list(d.rot) == [0, 0.7, 0]
      and d.ignoreOffset is True and d.addToPhysics is False and d.isSaved is False and d.farm == 1,
      "COLOR-020 the copy: the machine's configurations with the color changed, its place and turn, no shop offset, no physics, not saved, its farm")
m.run(20, record=False)
lst, _ = m.manifest()
check([c["color"] for c in lst] == ["Red", "baseColor 5"], f"COLOR-020 a choice without a name: <config> <i> ({[c['color'] for c in lst]})")
copies = lua_list(m.T.copiesLoaded)
check(len(copies) == 2 and copies[0].deletedBefore == 0 and copies[1].deletedBefore == 1 and m.E("T.deleted[1] == T.copiesLoaded[1]"),
      "COLOR-021 each color's copy deleted when the next one loads")

m = Mod(extra=COPIES + """
T.cart = { rootNode = T.newNode(100, 100, 42), components = {}, configFileName = "cart.xml", configurations = { baseColor = 2 } }
T.cart.components = { { node = T.cart.rootNode } }
function T.cart:getName() return "Cart" end
T.cartItem = { xmlFilename = "cart.xml", configurations = { baseColor = { { name = "Blue", index = 1 }, { name = "red", index = 2 },
    { name = "Gold", index = 3 }, { name = "Black", index = 4 } } } }
T.ball = { rootNode = T.newNode(100, 100, 40), components = {}, configFileName = "ball.xml", configurations = {} }
T.ball.components = { { node = T.ball.rootNode } }
T.ballItem = { xmlFilename = "ball.xml", configurations = { rimColor = { { name = "X" }, { name = "Y" } } } }
local get = g_storeManager.getItemByXMLFilename
g_storeManager.getItemByXMLFilename = function(self, f) if f == "cart.xml" then return T.cartItem end
    if f == "ball.xml" then return T.ballItem end return get(self, f) end
T.tiger.getChildVehicles = function() return { T.tiger, T.cart, T.ball } end
""")
m.console("vsShot", "colors", "dur=0.5")
m.run(1)
during = (m.T.nodes[m.T.cart.rootNode].visible, m.T.nodes[m.T.ball.rootNode].visible)
m.run(40, record=False)
copies = lua_list(m.T.copiesLoaded)
cart = [c.cfg.baseColor for c in copies if m.E("true") and c.data.storeItem.xmlFilename == "cart.xml"]
ball = [c.cfg.rimColor for c in copies if c.data.storeItem.xmlFilename == "ball.xml"]
check(cart == [2, 2, 1, 4] and ball == [1, 2] and during == (False, False),
      f"COLOR-022 what is hitched changes too: by name (any case), else by place; its own color option; hidden meanwhile ({cart}, {ball})")
check(m.T.nodes[m.T.cart.rootNode].visible is True, "COLOR-021 hitched machines shown again at the end")

m = Mod(extra=COPIES)
m.T.loadDelay = 40
m.console("vsShot", "colors", "dur=0.5", "max=2")
m.run(31, record=False)
check(any("Clip 1: the color copy didn't load in 30 s, skipped" in l for l in m.logs()) and m.VS.clip.number == 2,
      "COLOR-023 a copy that doesn't load in 30 s: its clip skipped")
m.run(80, record=False)
m = Mod(extra=COPIES)
m.L("T.loadState = VehicleLoadingState.ERROR")
m.console("vsShot", "colors", "dur=0.5", "max=2")
m.run(3, record=False)
check(any("Color Red: the copy of Tiger 6S didn't load (2)" in l for l in m.logs()) and len(lua_list(m.T.deleted)) >= 1
      and m.manifest()[0] == [], "COLOR-023 a copy in a bad state: deleted, the clip skipped")
m = Mod(extra=COPIES)
m.L("local load = VehicleLoadingData.load; function VehicleLoadingData:load() error('no such xml') end")
m.console("vsShot", "colors", "dur=0.5", "max=2")
check(any("Color Red: loading Tiger 6S failed" in l for l in m.logs()) and any("Color Red: no copy, skipped" in l for l in m.logs()),
      "COLOR-023 a copy that fails to load: logged, the clip skipped")

m = Mod(extra=COPIES)
m.L("""T.copyFold = true
T.tiger.spec_foldable = { foldingParts = { { animationName = "fold" } }, foldAnimTime = 0.3, foldMoveDirection = 1 }
function T.tiger:getAnimationTime(n) return 0.3 end""")
m.console("vsShot", "colors", "dur=1", "max=2", "fold=alt")
m.run(0.6, record=False)
c1 = lua_list(m.T.copiesLoaded)[0]
a0 = c1.anims
m.run(1, record=False)
a1 = c1.anims
check(c1.spec_foldable.foldAnimTime == 0.3 and c1.spec_foldable.foldMoveDirection == 1 and a1 > a0 > 0
      and lua_list(c1.places)[-1] == 1, f"COLOR-024 the copy folded like the original and placed part by part, every frame ({a0}, {a1})")
m.run(10, record=False)
c2 = lua_list(m.T.copiesLoaded)[1]
check(c2.anims == 0 and set(lua_list(c2.places)) == {"root"} and c2.spec_foldable.foldAnimTime is None,
      "COLOR-025 fold=alt: the second color stays folded as it loads, placed only at the machine's spot")

# ---------------------------------------------------------------- light presets
m = Mod()
L = [(p.id, p.hour, p.weather, p.text, bool(p.fog), bool(p.lights)) for p in lua_list(m.VS.LIGHTS)]
check(L == [("golden", 18.5, "SUN", "golden hour", False, False), ("morning", 7.25, "SUN", "morning mist", True, False),
            ("midday", 12.5, "SUN", "midday sun", False, False), ("overcast", 13.0, "CLOUDY", "overcast, soft light", False, False),
            ("dawn", 6.0, "SUN", "dawn", False, False), ("night", 22.75, "SUN", "night, vehicle lights on", False, True)],
      "LIGHT-001 the six presets")
hours = []
for _ in range(7):
    m.VS.onKeyLight()
    hours.append(m.T.env.dayTime / 3600000)
check(hours == [18.5, 7.25, 12.5, 13.0, 6.0, 22.75, 8.0] and m.VS.light is None,
      f"LIGHT-002 Right Shift + 4 goes through them, then the game's time back ({hours})")
r = m.console("vsLight")
check(r == "Light 1/6: golden hour, 18:30" and lua_list(m.T.notes)[-1] == "Video Studio: Light 1/6: golden hour, 18:30",
      "LIGHT-002 LIGHT-003 vsLight alone: the next one; answer and notification")
r = m.console("vsLight", "midday", "15.75")
check(r == "Light 3/6: midday sun, 15:45" and m.T.env.dayTime == 15.75 * 3600000, f"LIGHT-003 a preset at an hour ({r})")
check(m.console("vsLight", "sunset") == "Unknown light. Use one of: golden, morning, midday, overcast, dawn, night, off",
      "LIGHT-003 unknown light")
m.L("T.env.currentDay, T.env.currentMonotonicDay = 12, 40")
r = m.console("vsLight", "off")
check(r == "Time is back to where it was (the weather stays)" and m.T.env.dayTime == 8 * 3600000
      and m.T.env.currentDay == 10 and m.T.env.currentMonotonicDay == 10, "LIGHT-004 off: the day and time remembered by the first preset")
check(m.console("vsLight", "off") == "Light: the game's own", "LIGHT-004 nothing remembered")

m = Mod()
m.L("""T.lit, T.weathers = 0, {}
T.env.lighting.update = function() T.lit = T.lit + 1 end
T.env.weather.consoleCommandWeatherSet = function(self, t) table.insert(T.weathers, t) end""")
m.console("vsLight", "overcast")
m.console("vsLight", "golden")
times = lua_list(m.T.env.timeLog)
check(lua_list(m.T.weathers) == ["CLOUDY", "SUN"] and m.T.lit == 2 and times == [13 * 3600000, 18.5 * 3600000]
      and m.T.env.currentDay == 10, "LIGHT-005 the time on the same day, the lighting updated, the preset's weather")
m.L("WeatherType.CLOUDY = nil")
m.console("vsLight", "overcast")
check(lua_list(m.T.weathers) == ["CLOUDY", "SUN"] and "[VideoStudio] Weather type CLOUDY doesn't exist here, keeping the weather" in m.logs(),
      "LIGHT-005 a weather type the game doesn't have: logged, kept")

m = Mod()
m.L("T.fogUpdater.setTargetFog = function(self, fog, ms) self.targetFog = fog; T.fogMs = ms end")
m.console("vsLight", "morning")
fog = m.T.fogUpdater.targetFog
check(fog.groundFogCoverageEdge0 == 0.05 and fog.groundFogCoverageEdge1 == 0.9 and fog.groundFogExtraHeight == 20
      and fog.groundFogGroundLevelDensity == 0.7 and fog.heightFogMaxHeight == 600 and fog.heightFogGroundLevelDensity == 0.35
      and fog.groundFogStartDayTimeMinutes == 0 and fog.groundFogEndDayTimeMinutes == 1439
      and fog.groundFogWeatherTypes[1] is True and m.T.fogMs == 1000, "LIGHT-006 morning mist: the fog's values, all day, for sun, over 1 s")
m.console("vsLight", "midday")
check(m.T.fogUpdater.targetFog == "gameFog", "LIGHT-006 the next preset without mist puts the old fog back")
m.console("vsLight", "morning")
m.console("vsLight", "off")
check(m.T.fogUpdater.targetFog == "gameFog", "LIGHT-006 vsLight off puts it back too")
m.L("T.env.weather.seasonToFog = {}")
check(m.console("vsLight", "morning") == "Light 2/6: morning mist, 07:15 (no fog in this game)", "LIGHT-006 no fog in the game")

m = Mod()
m.console("vsVehicleLights", "on")
m.console("vsLight", "golden")
kept = m.T.tiger.lights
m.console("vsLight", "night")
m.console("vsLight", "off")
check(kept == 15 and m.T.tiger.lights == 0, "LIGHT-007 lights the player turned on stay; night's go with vsLight off")

# ---------------------------------------------------------------- weather and the machine's lights
m = Mod()
r = m.console("vsWeather", "Rain")
r2 = m.console("vsWeather", "fog")
r3 = m.console("vsWeather")
check(r == "Weather: Rain" and m.T.weather == "RAIN" and r2 == "Weather not changed (see log)" and r3 == "vsWeather sun|cloudy|rain|snow",
      f"LIGHT-010 vsWeather ({r}, {r2})")
m.L("""T.tiger.beacon = nil
T.trailer = { rootNode = T.newNode(100, 100, 40), components = {} }
function T.trailer:setLightsTypesMask(mask) self.lights = mask end
T.tiger.getChildVehicles = function() return { T.tiger, T.trailer } end""")
res = {}
for mode in ("on", "beacon", "all", "off"):
    r = m.console("vsVehicleLights", mode)
    res[mode] = (m.T.tiger.lights, m.T.tiger.beacon, m.T.trailer.lights, r)
check(res["on"][:3] == (15, False, 15) and res["beacon"][:3] == (0, True, 0) and res["all"][:3] == (15, True, 15)
      and res["off"][:3] == (0, False, 0) and res["on"][3] == "Vehicle lights on (2 vehicle(s))",
      f"LIGHT-011 on/beacon/all/off for every vehicle in the group ({res})")
check(m.console("vsVehicleLights") == "Vehicle lights on (2 vehicle(s))" and m.console("vsVehicleLights", "disco") == "vsVehicleLights on|off|beacon|all",
      "LIGHT-011 default on; another word: usage")

done()
