"""The console commands and menus (CMD); the autorun file and its steps (AUTO).

    python tests/test_mod_console.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Mod, check, done, lua_list  # noqa: E402

# ---------------------------------------------------------------- registration and settings
m = Mod(load_map=False)
m.L("""T.descs = {}
function addConsoleCommand(name, desc, fn, target) T.commands[name] = { fn, target }; table.insert(T.descs, { name, desc }) end""")
m.VS.loadMap(m.VS)
names = [d[1] for d in lua_list(m.T.descs)]
want = ["vsShot", "vsShots", "vsShowcase", "vsStop", "vsLight", "vsWeather", "vsVehicleLights", "vsDrive", "vsMove", "vsSun",
        "vsSpot", "vsWork", "vsUnfold", "vsSave", "vsPower", "vsTarget", "vsList", "vsEnter", "vsMenu", "vsKeys", "vsTab",
        "vsSpawn", "vsFarmName", "vsFolder", "vsFov", "vsQuiet", "vsClear", "vsRadius"]
check(names == want and all(len(d[2]) > 10 for d in lua_list(m.T.descs)), "CMD-001 28 commands added at load, each with a description")
m.VS.deleteMap(m.VS)
check(all(m.T.commands[n] is None for n in want), "CMD-001 all removed when leaving")

m = Mod()
check(m.console("vsFolder", "FS25 Cool/Mod") == "Folder: FS25_Cool_Mod" and m.VS.forcedFolder == "FS25_Cool_Mod"
      and m.console("vsFolder") == "Folder: the subject's mod" and m.VS.forcedFolder is None, "CMD-002 vsFolder")
check(m.console("vsFov", "32.5") == "Field of view: 32.5 degrees" and m.VS.fov == 32.5
      and m.console("vsFov") == "Field of view: 40 degrees" and m.VS.fov is None, "CMD-003 vsFov")
check(m.console("vsClear", "off") == "Camera moves avoid things in the way: off" and m.VS.avoidObstacles is False
      and m.console("vsClear") == "Camera moves avoid things in the way: on" and m.console("vsClear", "on").endswith("on"),
      "CMD-004 vsClear on/off/toggle")
check(m.console("vsRadius", "25") == "Building size: 25 m" and m.VS.placeableRadius == 25
      and m.console("vsRadius") == "Building size: from its placement area" and m.VS.placeableRadius is None, "CMD-005 vsRadius")
check(m.console("vsKeys", "ctrl+f", "tractor", "enter") == "Keys for the runner: ctrl+f tractor enter", "CMD-006 vsKeys only answers")

# ---------------------------------------------------------------- menus
GUI = """
InGameMenu = {}
T.shown, T.dialogsShown, T.goTo, T.clicked, T.selected, T.nexts = {}, {}, 0, 0, nil, 0
T.prices, T.settings = { name = "pricesFrame" }, { name = "x" }
T.menu = { pageFrames = { T.prices, T.settings }, currentPage = T.prices,
    pageTabs = {}, pageTabsList = { setSelectedIndex = function(self, i) T.selected = i end } }
function T.menu:goToPage(f) T.goTo = T.goTo + 1; if T.pageWorks then self.currentPage = f end end
function T.menu:onPageNext() T.nexts = T.nexts + 1 end
T.menu.pageTabs[T.settings] = { target = "tgt", onClickCallback = function(t, btn) T.clicked = T.clicked + 1 end }
g_gui = { screenControllers = { [InGameMenu] = T.menu }, frames = { settingsFrame = T.settings },
    guis = { InGameMenu = {}, ShopMenu = {}, ShopMenuExtra = {}, YesNoDialog = {} }, dialogs = {} }
function g_gui:showGui(n) table.insert(T.shown, n) end
function g_gui:showDialog(n) table.insert(T.dialogsShown, n) end
function g_gui:closeAllDialogs() T.closed = true end
"""
m = Mod(extra=GUI)
before = len(m.logs())
r = m.console("vsMenu")
log = m.logs()[before:]
check(r == "2 menu pages, 4 screens/dialogs: listed in the log"
      and log == ["[VideoStudio] In-game menu pages: 1 pricesFrame, 2 settingsFrame",
                  "[VideoStudio] Screens and dialogs: InGameMenu, ShopMenu, ShopMenuExtra, YesNoDialog"],
      f"CMD-010 vsMenu alone lists the pages and screens ({log})")
m.L("T.pageWorks = true")
r = m.console("vsMenu", "settings")
for _ in range(3):
    m.G.Gui.update()
check(r == "In-game menu, going to page settingsFrame" and lua_list(m.T.shown) == ["InGameMenu"] and m.T.goTo == 1
      and m.VS.pendingPage is None and "[VideoStudio] In-game menu on page settingsFrame" in m.logs(),
      "CMD-011 vsMenu <page>: the menu opens and goes to the page")
m.L("T.pageWorks = false; T.goTo = 0; T.menu.currentPage = T.prices")
r = m.console("vsMenu", "2")
seen = {}
for i in range(1, 530):
    m.G.Gui.update()
    if i in (8, 9, 40, 85):
        seen[i] = (m.T.goTo, m.T.clicked, m.T.selected, m.T.nexts)
check(seen[8] == (8, 0, None, 0) and seen[9][1] == 1 and seen[40][2] == 2 and seen[85][3] == 1 and m.T.nexts == 30
      and m.VS.pendingPage is None and "[VideoStudio] In-game menu: page settingsFrame didn't open" in m.logs(),
      f"CMD-011 by number; tries 8 times, clicks its sidebar button, selects its row, steps through, gives up ({seen})")
r = m.console("vsMenu", "shopmenu")
r2 = m.console("vsMenu", "yesno")
r3 = m.console("vsMenu", "garage")
check(r == "Opened ShopMenu" and r2 == "Opened YesNoDialog" and lua_list(m.T.dialogsShown) == ["YesNoDialog"]
      and r3 == "No screen, dialog or menu page called garage: vsMenu lists them",
      "CMD-012 a screen by name (the exact name wins), a dialog as a dialog, nothing matching")
r = m.console("vsMenu", "close")
check(r == "Menus closed" and m.T.closed is True and lua_list(m.T.shown)[-1] == "", "CMD-013 vsMenu close")

m = Mod(extra=GUI)
m.L("g_gui.screenControllers = {}")
check(m.console("vsTab", "x") == "No menu page open", "CMD-014 no page open")
m.L("""
g_gui.screenControllers = { [InGameMenu] = T.menu }
T.prices.subCategoryPaging = { texts = { "Overview", "Prices" }, setState = function(self, i) T.tabState = i end }
T.prices.subCategoryBox = { elements = { { getText = function() return "INVENTORY" end, target = "t",
    onClickCallback = function() T.inv = true end } } }
""")
r1 = m.console("vsTab", "prices")
r2 = m.console("vsTab", "1")
r3 = m.console("vsTab", "inventory")
r4 = m.console("vsTab", "settings")
r5 = m.console("vsTab", "zzz")
check(r1 == "Tab Prices" and r2 == "Tab Overview" and m.T.tabState == 1 and r3 == "Tab INVENTORY" and m.T.inv is True
      and r4 == "Page settingsFrame" and r5 == "No tab 'zzz': the tabs are in the log"
      and "[VideoStudio] Tabs of this page: Overview, Prices" in m.logs(),
      f"CMD-014 vsTab: the tab row, a mod's tab button, a page, else the tabs logged ({r1}, {r3}, {r4})")

# ---------------------------------------------------------------- the autorun
AUTO = """
T.logTimes = {}
function print(s) table.insert(T.logs, s); table.insert(T.logTimes, { s, T.now }) end
"""
PATH = "C:/profile/modSettings/FS25_VideoStudio/autorun.xml"


def autorun(steps, save="3", created="20261120_120500", now="20261120_121500", extra=""):
    a = Mod(extra=AUTO + extra, load_map=False)
    a.T.date = now
    vals = {"autorun#savegame": save, "autorun#created": created}
    vals.update({f"autorun.step({i})": s for i, s in enumerate(steps)})
    a.T.xmlFiles[PATH] = a.lua.table_from(vals)
    a.VS.loadMap(a.VS)
    return a


a = autorun(["  vsFov 30  ", "", "wait 2", "quit"])
a.run(0.1, record=False)
check(a.VS.autorun is not None and lua_list(a.VS.autorun.steps) == ["vsFov 30", "wait 2", "quit"],
      "AUTO-001 the steps in order, trimmed, empty ones left out")
check(a.T.xmlFiles[PATH] is None, "AUTO-004 a file that runs is deleted as soon as it is read")

a = autorun(["quit"])
a.L("g_currentMission.gameStarted = false")
a.run(1, record=False)
waited = a.VS.autorunChecked
a.L("g_currentMission.gameStarted = true; T.player = g_localPlayer; g_localPlayer = nil")
a.run(1, record=False)
waited2 = a.VS.autorunChecked
a.L("g_localPlayer = T.player")
a.run(0.1, record=False)
check(waited is None and waited2 is None and a.VS.autorunChecked is True and a.VS.autorun is not None,
      "AUTO-002 looked at once the mission has started and there is a player")
a.L("T.xmlFiles['" + PATH + "'] = { ['autorun#savegame'] = '3', ['autorun#created'] = '20261120_121400', ['autorun.step(0)'] = 'quit' }")
a.run(1, record=False)
check(a.T.xmlFiles[PATH] is not None, "AUTO-002 only once per savegame")

a = autorun(["quit"], save="5")
a.run(1, record=False)
check(a.VS.autorun is None and a.T.xmlFiles[PATH] is not None
      and "[VideoStudio] autorun: autorun.xml is for savegame 5, this is 3: not run" in a.logs(), "AUTO-003 another savegame's: not run, kept")
a = autorun(["quit"], created="20261120_115400")
a.run(1, record=False)
old = a.VS.autorun is None and a.T.xmlFiles[PATH] is None and "[VideoStudio] autorun: autorun.xml is old (20261120_115400), not run" in a.logs()
a = autorun(["quit"], created="20261120_121600")
a.run(1, record=False)
future = a.VS.autorun is None and a.T.xmlFiles[PATH] is None
a = autorun(["quit"], created="20261120_115500")
a.run(1, record=False)
check(old and future and a.VS.autorun is not None, "AUTO-004 older than 20 minutes or from the future: not run, deleted; 20 minutes: run")
sm = a.VS.stampMinutes
check(sm("20270101_0005") - sm("20261231_2355") == 10 and sm("20240301_0000") - sm("20240228_2359") == 1441
      and sm("20230301_0000") - sm("20230228_2359") == 1 and sm("21000301_0000") - sm("21000228_2359") == 1 and sm("nonsense") is None,
      "AUTO-005 minutes of the calendar: over midnight and the new year, leap years (2024, not 2023 or 2100)")
a = autorun(["quit"], created="20261231_2355", now="20270101_000500")
a.run(1, record=False)
check(a.VS.autorun is not None, "AUTO-005 a file from 23:55 runs at 00:05 the next day")

a = autorun(["vsFov 30", "quit"], extra="""
g_gui = { dialogs = { { name = "MergeDialog" }, { target = { name = "InfoDialog" } } }, guis = {} }
function g_gui:closeAllDialogs() T.closedAt = T.now end""")
t0 = a.T.now
a.run(11.9, record=False)
early = a.VS.fov
a.run(0.3, record=False)
check(early is None and a.VS.fov == 30 and abs(a.T.closedAt - t0 - 12) < 0.05
      and "[VideoStudio] autorun: started, 2 steps, first in 12 s" in a.logs()
      and "[VideoStudio] Closed 2 dialog(s) the game had open: MergeDialog, InfoDialog" in a.logs(),
      "AUTO-010 the first step 12 s after; the game's dialogs closed before it")

a = autorun(["vsFov 31", "bogus step", "vsFarmName 1 X", "wait", "quit"], extra="g_farmManager = { getFarmById = function() error('boom') end }")
a.run(30, record=False)
logs = a.logs()
check(a.VS.fov == 31 and "[VideoStudio] autorun: step 1/5 vsFov 31 -> Field of view: 31 degrees" in logs
      and "[VideoStudio] autorun: step 2/5 bogus step -> unknown step" in logs
      and any(l.startswith("[VideoStudio] autorun: step 3/5 vsFarmName 1 X -> ERROR ") and "boom" in l for l in logs)
      and "[VideoStudio] autorun: step 4/5 wait -> waiting" in logs and a.T.exited,
      "AUTO-011 commands with their words, an error goes on, an unknown step, wait")
p_unknown, _ = a.VS.runStep(a.VS, "bogus step")
p_other, _ = a.VS.runStep(a.VS, "vsFov 40")
check(p_unknown == 0 and p_other == 1, f"AUTO-012 an unknown step waits 0 s, a command without a pause of its own 1 s ({p_unknown}, {p_other})")

steps = ["vsLight golden", "vsTarget Tiger", "wait 2.5", "vsWeather sun", "vsShot static dur=1", "vsEnter", "vsMove back",
         "vsKeys x", "vsMenu", "quit"]
a = autorun(steps)
a.run(80, record=False)
at = {}
for s, t in ((x[1], x[2]) for x in lua_list(a.T.logTimes)):
    if "autorun: step " in s:
        at[int(s.split("step ")[1].split("/")[0])] = t
gaps = [round(at[i + 1] - at[i], 1) for i in range(1, 9)]
clip = 3 + 1 + 0.45
check(gaps[0] == 4 and gaps[1] == 1 and gaps[2] == 2.5 and gaps[3] == 6 and abs(gaps[4] - clip) <= 0.1
      and gaps[5] == 8 and gaps[6] == 6 and gaps[7] == 4,
      f"AUTO-012 each step's pause, a clip's step waits for the clip ({gaps})")
logs = a.logs()
check("[VideoStudio] autorun: done, 1 clip(s)" in logs and logs.index("[VideoStudio] autorun: done, 1 clip(s)") < logs.index("[VideoStudio] autorun: quitting")
      and a.T.exited and a.VS.autorun is None, "AUTO-013 done with the clips filmed, then quitting, and the game ends")
a = autorun(["vsFov 33"])
a.run(15, record=False)
check("[VideoStudio] autorun: done, 0 clip(s)" in a.logs() and not a.T.exited, "AUTO-013 no quit: done, the game stays")

a = autorun(["vsFov 34", "vsShot static dur=1", "vsFov 35", "quit"])
a.run(0.1, record=False)
for _ in range(60 * 25):
    a.T.now = a.T.now + 1 / 60
    a.G.Gui.update()
check(a.VS.fov == 35 and a.T.exited and len(a.manifest()[0]) == 1, "AUTO-014 the steps go on from the GUI's update (a menu open)")

done()
