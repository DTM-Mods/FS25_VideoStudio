"""The mod zip (modDesc, script, texts, card texture), the five keys, loading and leaving a savegame (PKG).

    python tests/test_mod_package.py
"""
import os, re, sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness  # noqa: E402
from harness import Mod, check, done, lua_list, ROOT  # noqa: E402

desc = ET.parse(os.path.join(ROOT, "modDesc.xml")).getroot()

# ---------------------------------------------------------------- modDesc and files
icon = os.path.join(ROOT, desc.findtext("iconFilename"))
from PIL import Image  # noqa: E402
check(desc.get("descVersion") == "116" and desc.findtext("author") == "DTM Mods, Fennell"
      and desc.findtext("title/en") == "DTM Video Studio" and desc.findtext("title/de") == "DTM Videostudio"
      and desc.findtext("iconFilename") == "icon_videoStudio.png" and os.path.isfile(icon)
      and Image.open(icon).size == (256, 256) and Image.open(icon).format == "PNG",
      "PKG-001 descVersion 116, author, English and German title, the 256x256 PNG icon")
check(desc.find("multiplayer").get("supported") == "false", "PKG-002 single player only")
sources = [e.get("filename") for e in desc.iter("sourceFile")]
prefix = desc.find("l10n").get("filenamePrefix")
check(sources == ["scripts/VideoStudio.lua"] and os.path.isfile(os.path.join(ROOT, sources[0]))
      and prefix == "translations/translation"
      and all(os.path.isfile(os.path.join(ROOT, f"{prefix}_{lang}.xml")) for lang in ("en", "de")),
      f"PKG-003 one script {sources}, texts {prefix}_en/_de.xml")
m = Mod()
check(harness._lupa.__name__ == "lupa.lua51" and m.E("_VERSION") == "Lua 5.1" and m.VS is not None
      and m.T.commands["vsShot"] is not None, f"PKG-004 the script loads and runs in {m.E('_VERSION')}")
white = Image.open(os.path.join(ROOT, "textures", "white.png")).convert("RGBA")
check(white.getextrema() == ((255, 255), (255, 255), (255, 255), (255, 255)),
      "PKG-005 textures/white.png is a plain, opaque white image")

# ---------------------------------------------------------------- keys
want = {"VS_SHOWCASE": "KEY_rshift KEY_1", "VS_ORBIT": "KEY_rshift KEY_2", "VS_FOLLOW": "KEY_rshift KEY_3",
        "VS_LIGHT": "KEY_rshift KEY_4", "VS_STOP": "KEY_rshift KEY_0"}
actions = [a.get("name") for a in desc.find("actions")]
bindings = {b.get("action"): (b.find("binding").get("device"), b.find("binding").get("input"))
            for b in desc.find("inputBinding")}
check(actions == list(want) and bindings == {a: ("KB_MOUSE_DEFAULT", k) for a, k in want.items()},
      f"PKG-010 five actions, Right Shift + 1/2/3/4/0 ({bindings})")


def texts(lang):
    root = ET.parse(os.path.join(ROOT, "translations", f"translation_{lang}.xml")).getroot()
    return {t.get("name"): t.get("text") for t in root.iter("text")}


en, de = texts("en"), texts("de")
check(set(en) == set(de) == {"input_" + a for a in want} and all(de[k] for k in de)
      and en["input_VS_SHOWCASE"] == "Video Studio: showcase (a set of camera moves)"
      and en["input_VS_ORBIT"] == "Video Studio: 360 degree orbit"
      and en["input_VS_FOLLOW"] == "Video Studio: chase camera while you drive (on/off)"
      and en["input_VS_LIGHT"] == "Video Studio: light (golden hour, mist, midday, overcast, dawn, night, off)"
      and en["input_VS_STOP"] == "Video Studio: stop", "PKG-011 every action has its English and German text")

m.L("""
T.registered, T.hiddenHelp = {}, {}
g_inputBinding = {
    registerActionEvent = function(self, action, target, cb, up, down, always, start)
        table.insert(T.registered, { action = action, target = target, cb = cb }); return true, 100 + action end,
    setActionEventTextVisibility = function(self, id, visible) T.hiddenHelp[id] = (visible == false) end }
PlayerInputComponent.registerGlobalPlayerActionEvents({})
""")
reg = lua_list(m.T.registered)
hidden = m.T.hiddenHelp
same = m.E("""(function() local VS, r = VideoStudio, T.registered
    local cbs = { VS.onKeyShowcase, VS.onKeyOrbit, VS.onKeyFollow, VS.onKeyLight, VS.onKeyStop }
    for i = 1, 5 do if r[i].target ~= VS or r[i].cb ~= cbs[i] then return false end end
    return true end)()""")
check([r.action for r in reg] == [1, 2, 3, 4, 5] and same and all(hidden[100 + i] for i in range(1, 6)),
      "PKG-012 the five actions registered with the player's global action events, help text hidden")

# the keys do what they say
k = Mod()
k.VS.onKeyOrbit()
check(k.VS.clip is not None and k.VS.clip.shot == "orbit" and k.VS.clip.dur == 16 and k.VS.clip.text == "orbit",
      "PKG-013 Right Shift + 2: one orbit with its defaults")
k.run(30, record=False)
k.VS.onKeyFollow()
check(k.VS.clip.shot == "follow" and k.VS.clip.untilStopped and k.VS.clip.text == "follow dur=0",
      "PKG-013 Right Shift + 3: a follow clip until stopped")
k.run(5, record=False)
k.VS.onKeyFollow()
check(k.VS.clip.stopNow is True, "PKG-013 Right Shift + 3 again while it rolls: stops it")
k.run(2, record=False)
k.VS.onKeyLight()
check(k.VS.light == 1 and abs(k.T.env.dayTime / 3600000 - 18.5) < 1e-6, "PKG-013 Right Shift + 4: the first light, golden")
k.VS.onKeyShowcase()
check(k.VS.clip.shot == "pushin" and len(lua_list(k.VS.queue)) == 7, "PKG-013 Right Shift + 1: the vehicle showcase (8 clips)")
k.run(1, record=False)
k.VS.onKeyStop()
check(k.VS.run is None and len(lua_list(k.VS.queue)) == 0, "PKG-013 Right Shift + 0: stops and clears the queue")

# ---------------------------------------------------------------- the docs match the mod
commands = {c[1] for c in lua_list(m.VS.COMMANDS)}
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
named = set(re.findall(r"\bvs[A-Z]\w+", desc.findtext("description/en"))) | set(re.findall(r"\bvs[A-Z]\w+", readme))
shots = set(lua_list(m.VS.SHOT_ORDER))
table = readme[readme.index("| Shot |"):readme.index("Options: ")]
in_table = set(re.findall(r"`([a-z]+)`", table))
check(named and named <= commands, f"PKG-020 every vs command the modDesc and README name exists ({sorted(named - commands)})")
check(in_table == shots, f"PKG-020 the README's shot table is the mod's 20 shots ({sorted(in_table ^ shots)})")
en_desc = desc.findtext("description/en")
keys = [("1", "showcase"), ("2", "orbit"), ("3", "Follow|chase"), ("4", "light"), ("0", "stop")]
check(all(re.search(rf"Right Shift \+ {n}\*?\*?:? .*?({w})", en_desc, re.I) for n, w in keys)
      and all(re.search(rf"\*\*Right Shift \+ {n}\*\* \| \*\*({w})", readme, re.I) for n, w in keys),
      "PKG-021 modDesc and README list the keys as bound: 1 showcase, 2 orbit, 3 follow, 4 light, 0 stop")

# ---------------------------------------------------------------- loading and leaving
logs = m.logs()
check(len(lua_list(m.VS.COMMANDS)) == 28 and all(m.T.commands[c] is not None for c in commands)
      and m.VS.version == "0.1.0.0"
      and "[VideoStudio] Loaded 0.1.0.0. Right Shift + 1 showcase, 2 orbit, 3 follow, 4 light, 0 stop. vsShots lists the shots." in logs,
      "PKG-030 on load: commands registered, version from the mod manager, the load line logged")

d = Mod()
d.L("""
function T.tiger:setAbsolutePosition(x, y, z) local n = T.nodes[self.rootNode]; n.x, n.y, n.z = x, y, z end
""")
home = (d.T.nodes[d.T.tiger.rootNode].x, d.T.nodes[d.T.tiger.rootNode].z)
d.console("vsMove")
moved = (d.T.nodes[d.T.tiger.rootNode].x, d.T.nodes[d.T.tiger.rootNode].z) != home
d.console("vsLight", "golden")
d.console("vsTarget", "Tiger")
d.console("vsShot", "static", "dur=5")
d.console("vsShot", "orbit")
d.run(1, record=False)
cam = d.VS.camera
during = (d.T.hud.visible, d.G.g_cameraManager.active == cam)
d.VS.deleteMap(d.VS)
before = len(lua_list(d.T.rects))
d.G.drawFilledRect(0, 0, 1, 1, 1, 1, 1, 1)
check(moved and during == (False, True) and d.T.hud.visible is True and d.G.g_cameraManager.active == 999
      and d.VS.run is None and d.VS.clip is None and len(lua_list(d.T.rects)) == before + 1,
      "PKG-031 leaving: the run ends, HUD and the player's camera back, other mods' drawing back")
check(all(d.T.commands[c] is None for c in commands) and d.G.g_cameraManager.cams[cam] is None and d.VS.camera is None
      and d.VS.light is None and d.VS.lightSaved is None and d.VS.target is None and len(lua_list(d.VS.queue)) == 0
      and d.VS.autorun is None and d.VS.marker is None,
      "PKG-031 leaving: commands removed, camera removed, light, target, queue and autorun forgotten")
check(d.VS.moved is None and (d.T.nodes[d.T.tiger.rootNode].x, d.T.nodes[d.T.tiger.rootNode].z) == home,
      "PKG-031 leaving: the moved machine is back where it was")

w = Mod()
w.console("vsShot", "static", "dur=1")
w.console("vsShot", "orbit", "dur=5")
w.run(7, record=False)
rolling = (w.VS.run.count, w.VS.clip.shot, w.VS.clip.state)
w.VS.deleteMap(w.VS)
lst, _ = w.manifest()
check(rolling == (1, "orbit", "roll") and [x["shot"] for x in lst] == ["static"] and w.VS.run is None,
      f"PKG-031 LIST-001 leaving mid-run: the list has the clips finished so far, not the one rolling ({rolling}, {lst})")
check(not [p for p in d.T.xmlSaved.keys() if "_clips_" in p],
      "PKG-031 LIST-003 leaving before a clip finished: no list")

c = Mod()
c.console("vsShot", "colors", "dur=2")
c.run(1, record=False)
hidden_then = c.T.nodes[c.T.tiger.rootNode].visible
c.VS.deleteMap(c.VS)
check(hidden_then is False and len(lua_list(c.T.copiesLoaded)) == 1 and len(lua_list(c.T.deleted)) == 1
      and c.T.nodes[c.T.tiger.rootNode].visible is True and c.VS.copies is None,
      "PKG-031 leaving during the colors: the copy deleted, the machine shown again")

everything = d.logs() + m.logs() + k.logs()
check(len(everything) > 10 and all(l.startswith("[VideoStudio] ") for l in everything),
      f"PKG-032 every log line starts with [VideoStudio] ({[l for l in everything if not l.startswith('[VideoStudio] ')][:2]})")

done()
