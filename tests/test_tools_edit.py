"""The editor (EDIT): the storyboard, styles, the pieces and their overlays, sound, the thumbnail, description,
teaser, Shorts, the check and the brand. ffmpeg and ffprobe are stubbed (their arguments are checked); the PNG
overlays and the thumbnail are really drawn (Pillow). The real render is in test_pipeline.py.

    python tests/test_tools_edit.py
"""
import io, json, os, re, shutil, sys, tempfile, types, zipfile
from contextlib import redirect_stdout

TMP = tempfile.mkdtemp(prefix="vs_edit_")
os.environ["FS25_DOCS"] = os.path.join(TMP, "docs")
os.environ["VS_VIDEOS"] = os.path.join(TMP, "videos")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, done, TOOLS  # noqa: E402
sys.path.insert(0, TOOLS)
import vs_common, vs_edit, fs25_video  # noqa: E402
from PIL import Image  # noqa: E402

# ---------------------------------------------------------------- stubs: ffmpeg, ffprobe, the music generator
LENGTHS = {}


class FF:
    def __init__(self):
        self.calls, self.loud, self.check_err = [], "", ""

    def __call__(self, args, quiet=True, check=True, **kw):
        args = [str(a) for a in args]
        self.calls.append(args)
        out = args[-1]
        if out.endswith(".png"):
            im = Image.new("RGB", (1600, 900), (100, 100, 100))
            im.paste((150, 150, 150), (800, 0, 1600, 900))
            im.save(out)
        elif out not in ("-",) and "." in os.path.basename(out) and not os.path.exists(out):
            open(out, "wb").close()
        r = types.SimpleNamespace(stderr="", returncode=0)
        if any("print_format=json" in a for a in args):
            r.stderr = self.loud
        if any("ebur128" in a for a in args):
            r.stderr = self.check_err
        return r

    def find(self, word):
        return [c for c in self.calls if any(word in a for a in c)]


ff = FF()
REAL_CHECK, REAL_RENDER = vs_edit.check, vs_edit.render
vs_edit.ffmpeg = ff
vs_edit.probe = lambda p: {"duration": LENGTHS.get(os.path.basename(p), 6.0), "audio": not os.path.basename(p).startswith("mute"),
                           "width": 1600, "height": 900, "fps": 60, "start": 0}
music_calls = []
sys.modules["vs_music"] = types.SimpleNamespace(write=lambda out, seconds, seed=1, key="D", bpm=92: music_calls.append((out, seconds, seed, key, bpm)) or out)

# ---------------------------------------------------------------- a mod, a brand, clips
repo = os.path.join(TMP, "FS25_RopaTiger6S_ProEdition")
os.makedirs(repo)
open(os.path.join(repo, "modDesc.xml"), "w", encoding="utf-8").write(
    "<modDesc><author>Fennell</author><version>1.2.3.4</version><title><en>Ropa Tiger 6S Pro Edition</en><de>X</de></title>"
    "<description><en><![CDATA[Category: Harvesters\nPrice: 500000\n\nThe Tiger, but better.\nSix rows.\n\nSecond paragraph.]]></en></description></modDesc>")
brand_dir = os.path.join(TMP, "brand")
os.makedirs(brand_dir)
for f in ("intro.mp4", "outro.mp4", "wm.png", "font.ttf"):
    open(os.path.join(brand_dir, f), "wb").close()
Image.new("RGBA", (64, 64), (255, 255, 255, 255)).save(os.path.join(brand_dir, "wm.png"))
neutral = json.load(open(os.path.join(vs_common.BRANDS, "brand_neutral.json")))
brand = dict(neutral, name="Test Brand", byline="DTM Mods", mod_url="https://dtmmods.com/mods/{slug}/", intro="intro.mp4",
             outro="outro.mp4", watermark="wm.png", links={"More mods": "https://dtmmods.com"}, tags=["FS25"],
             hashtags="#FS25 #mods")
BRAND = os.path.join(brand_dir, "brand_test.json")
json.dump(brand, open(BRAND, "w"))
clip_dir = os.path.join(TMP, "rec", "clips")
os.makedirs(clip_dir)
CLIPS = [("pushin", 5), ("orbit", 8), ("arc", 4), ("drone", 5), ("crane", 9), ("colors", 2), ("colors", 2), ("follow", 6),
         ("side", 6), ("ui", 10), ("pov", 7)]
entries = []
for i, (shot, sec) in enumerate(CLIPS, start=1):
    e = {"file": f"{i:02d}_{shot}.mov", "shot": shot, "seconds": sec, "what": "Tiger 6S", "mod": "FS25_RopaTiger6S_ProEdition"}
    if shot == "colors":
        e.update(color=["Red", "Blue"][i - 6], colorIndex=i - 5, colorCount=2)
    entries.append(e)
    LENGTHS[e["file"]] = sec
entries[2]["mod"] = "basegame"
json.dump({"clips": entries}, open(os.path.join(clip_dir, "clips.json"), "w"))

sb = vs_edit.auto_storyboard(clip_dir, repo=repo, brand=BRAND)
secs = sb["sections"]
shots = [fs25_video.shot_of(s) for s in secs]
check(shots == ["pushin", "orbit", "arc", "crane", "colors", "colors", "follow", "side", "ui", "pov", "drone"]
      and secs[-1].get("end_card") and sum(1 for s in secs if s.get("end_card")) == 1,
      f"EDIT-010 the order: main moves, colors, moving shots, ui/pov, the drone last under the link ({shots})")
check(secs[0].get("title") and secs[0]["chapter"] == "Overview" and secs[4]["chapter"] == "Colors"
      and secs[4]["caption"] == {"heading": "2 colors", "text": "Every shop color; what's hitched to it changes too."}
      and secs[6]["chapter"] == "At work" and secs[8]["chapter"] == "In the game"
      and [s.get("chapter") for s in secs].count(None) == 7, "EDIT-011 title, chapters and the colors' caption")
check([s["trim"] for s in secs] == [[0.25, 0.25]] * 4 + [[0, 0]] * 2 + [[0.4, 0.3]] * 2 + [[0.3, 0.3]] * 2 + [[0.25, 0.25]]
      and all(s["speed"] == 1.0 for s in secs) and secs[4]["chip"] == {"label": "Red", "prefix": "1/2"}
      and secs[5]["chip"] == {"label": "Blue", "prefix": "2/2"} and secs[5]["transition"] == "cut" and secs[4]["transition"] is None,
      "EDIT-012 trims, chips, colors cut to the next")
check(sb["hook"] == {"clip": "02_orbit.mov", "start": 2.0, "seconds": 4.0}
      and vs_edit.auto_storyboard(clip_dir, repo=repo, brand=BRAND, style="clean")["hook"] is None,
      "EDIT-013 the hook: 4 s from the orbit's middle; none in the clean style")
check(sb["title"] == "Ropa Tiger 6S Pro Edition" and sb["kicker"] == "Farming Simulator 25 mod" and sb["line"] == "Version 1.2.3.4 · by DTM Mods"
      and sb["mod"] == "FS25_RopaTiger6S_ProEdition" and sb["version"] == "1.2.3.4"
      and vs_edit.auto_storyboard(clip_dir, repo=repo, brand=BRAND, title="Mine")["title"] == "Mine",
      "EDIT-014 title from the repo's modDesc (or --title), kicker, line")
check(sb["url"] == "https://dtmmods.com/mods/ropatiger6s-proedition/"
      and sb["end_card"] == {"heading": "Free download", "url": "dtmmods.com/mods/ropatiger6s-proedition/"},
      "EDIT-015 the download link from the brand with the mod as a slug; the end card")
check(sb["thumbnail"] == {"clip": "01_pushin.mov", "at": 0.85, "text": "Ropa Tiger 6S Pro Edition", "accent": ""},
      "EDIT-016 the thumbnail from the push-in at 85%, the title as its words")
check(sb["music"] == "generated" and sb["music_seed"] == 1 and sb["music_volume"] == 1.0 and sb["game_audio"] == 0.45,
      "EDIT-017 generated music, seed 1, full volume, game sound at 0.45")
# no repo: the mods folder's zip; nothing: the first clip's subject
os.makedirs(os.path.join(vs_common.DOCS, "mods"))
with zipfile.ZipFile(os.path.join(vs_common.DOCS, "mods", "FS25_Zipped.zip"), "w") as z:
    z.writestr("modDesc.xml", "<modDesc><version>9.9</version><title><en>Zipped Mod</en></title></modDesc>")
c2 = os.path.join(TMP, "c2")
os.makedirs(c2)
json.dump({"clips": [{"file": "01_orbit.mov", "shot": "orbit", "seconds": 8, "what": "Thing", "mod": m} for m in
                     ("FS25_Zipped", "FS25_Zipped", "basegame")]}, open(os.path.join(c2, "clips.json"), "w"))
vs_edit.find_repo = lambda name, root=None: None
z = vs_edit.auto_storyboard(c2, brand=BRAND)
json.dump({"clips": [{"file": "01_orbit.mov", "shot": "orbit", "seconds": 8, "what": "Thing", "mod": "basegame"}]},
          open(os.path.join(c2, "clips.json"), "w"))
n = vs_edit.auto_storyboard(c2, brand=BRAND)
check(z["title"] == "Zipped Mod" and z["version"] == "9.9" and n["title"] == "Thing" and n["line"] == "by DTM Mods",
      "EDIT-014 the mod most clips are of, from its zip in the mods folder; else the clip's subject")
json.dump({"clips": [{"file": f"0{i}_{s}.mov", "shot": s, "seconds": t} for i, (s, t) in enumerate([("orbit", 8), ("arc", 12), ("static", 5)], 1)]},
          open(os.path.join(c2, "clips.json"), "w"))
x = vs_edit.auto_storyboard(c2, brand=BRAND)
json.dump({"clips": [{"file": f"0{i}_{s}.mov", "shot": s, "seconds": t} for i, (s, t) in enumerate([("orbit", 8), ("ui", 12)], 1)]},
          open(os.path.join(c2, "clips.json"), "w"))
y = vs_edit.auto_storyboard(c2, brand=BRAND)
check([s["clip"] for s in x["sections"]][-1] == "02_arc.mov" and x["sections"][-1].get("end_card")
      and y["sections"][-1]["clip"] == "02_ui.mov" and y["sections"][-1].get("end_card") and x["hook"]["clip"] == "01_orbit.mov",
      "EDIT-010 no drone: the longest main move closes when there are more than two, else the last section gets the end card")

# ---------------------------------------------------------------- styles and looks
S = vs_edit.STYLES
check(S == {"showcase": {"transition": "fade", "tdur": 0.6, "grade": "natural", "bars": 0, "hook": True},
            "cinematic": {"transition": "fade", "tdur": 0.9, "grade": "film", "bars": 2.0, "hook": True},
            "clean": {"transition": "fade", "tdur": 0.5, "grade": "natural", "bars": 0, "hook": False},
            "punchy": {"transition": "smoothleft", "tdur": 0.35, "grade": "vivid", "bars": 0, "hook": True}},
      "EDIT-020 the four styles")
cin = vs_edit.auto_storyboard(clip_dir, repo=repo, brand=BRAND, style="cinematic")
check((cin["grade"], cin["bars"], cin["transition"], cin["tdur"]) == ("film", 2.0, "fade", 0.9), "EDIT-020 the storyboard takes its style's look")
G = vs_edit.GRADES
check(sorted(G) == ["film", "natural", "none", "vivid", "warm"] and G["none"] == "" and "curves=" in G["film"] and "vignette" in G["film"]
      and "colorbalance" in G["film"], "EDIT-021 the grades; film: a curve, warm highlights, a vignette")
r = vs_edit.Renderer(dict(sb, grade="hue=s=0"), os.path.join(TMP, "o0"), echo=lambda *a: None)
check(r.grade == "hue=s=0" and vs_edit.Renderer(dict(sb, grade="warm"), os.path.join(TMP, "o0"), echo=lambda *a: None).grade == G["warm"],
      "EDIT-021 any other text is used as a filter")
check(vs_edit._bars_filter(2.0, 1600, 900) == ",drawbox=x=0:y=0:w=1600:h=50:color=black:t=fill,drawbox=x=0:y=850:w=1600:h=50:color=black:t=fill"
      and vs_edit._bars_filter(0, 1600, 900) == "" and vs_edit._bars_filter(16 / 9, 1600, 900) == "", "EDIT-022 the letterbox")

# ---------------------------------------------------------------- the pieces
r = vs_edit.Renderer(dict(sb, grade="natural", bars=2.0), os.path.join(TMP, "o1"), echo=lambda *a: None)
ff.calls.clear()
seg = r.segment("x", os.path.join(clip_dir, "02_orbit.mov"), 0.25, 4.0, speed=2.0, zoom=[0.9, 0.1, 0.3])
a = ff.calls[-1]
fc = a[a.index("-filter_complex") + 1]
check(a[:5] == ["-ss", "0.250", "-t", "4.000", "-i"] and "setpts=(PTS-STARTPTS)/2.0,fps=60,crop=iw*0.3000:ih*0.3000:iw*0.7000:ih*0.1000,"
      "scale=1600:900:flags=lanczos:force_original_aspect_ratio=decrease,pad=1600:900:(ow-iw)/2:(oh-ih)/2" in fc
      and vs_edit.GRADES["natural"] in fc and "drawbox=x=0:y=850" in fc and "atempo=2.0" in fc and "volume=0.45" in fc
      and a[a.index("-t", 5) + 1] == "2.000", "EDIT-030 a piece: trim, speed (sound too), zoom, scaled and padded, grade, letterbox, game sound level")
r.segment("y", os.path.join(clip_dir, "mute.mov"), 0, 3.0)
a = ff.calls[-1]
check("anullsrc=r=48000:cl=stereo" in a and "atempo" not in a[a.index("-filter_complex") + 1], "EDIT-030 no sound in the clip: silence")
sb2 = dict(sb, hook={"clip": "02_orbit.mov", "start": 2.0, "seconds": 4.0}, intro=True, outro=True, outro_seconds=3,
           sections=[dict(secs[0]), dict(secs[1], transition="cut"), dict(secs[2], transition="wipeleft", tdur=0.3), dict(secs[3])])
LENGTHS["intro.mp4"], LENGTHS["outro.mp4"] = 3.0, 10.0
r = vs_edit.Renderer(sb2, os.path.join(TMP, "o2"), echo=lambda *a: None)
segs, trans = r.build_segments()
check([s["kind"] for s in segs] == ["hook", "intro", "section", "section", "section", "section", "outro"]
      and trans == [("fadeblack", 0.6), ("fadeblack", 0.6), ("cut", 0), ("wipeleft", 0.3), ("fade", 0.6), ("fadeblack", 0.8)],
      f"EDIT-031 EDIT-032 hook, intro, sections, outro; their transitions ({trans})")
ff.calls.clear()
r.join([{"path": "a.mkv", "seconds": 1.0}, {"path": "b.mkv", "seconds": 5.0}, {"path": "c.mkv", "seconds": 5.0}], [("fade", 0.9), ("cut", 0)])
fc = ff.calls[-1][ff.calls[-1].index("-filter_complex") + 1]
check("xfade=transition=fade:duration=0.500:offset=0.500" in fc and "concat=n=2:v=1:a=1" in fc and "acrossfade=d=0.500" in fc,
      "EDIT-031 a transition never longer than half a piece; cut joins straight")
ff.calls.clear()
o = r.brand_clip("99_outro", os.path.join(brand_dir, "outro.mp4"), 3)
fc = ff.calls[-1][ff.calls[-1].index("-filter_complex") + 1]
check(o["seconds"] == 3 and "fade=t=out:st=2.200:d=0.8" in fc and r.brand_clip("i", os.path.join(brand_dir, "intro.mp4"))["seconds"] == 3.0,
      "EDIT-032 the outro shortened by outro_seconds, fading out over 0.8 s; the intro as it is")
caps = []
real_lt = vs_edit.lower_third
vs_edit.lower_third = lambda brand, path, heading, text="", W=1600, H=900, align="left": caps.append(heading) or real_lt(brand, path, heading, text, W, H)
ov = r.overlays_for(0, {"title": True}, 10.0)
check([(round(o["in"], 3), round(o["out"], 3)) for o in ov] == [(0.2, 5.9), (0.5, 5.6), (0.95, 5.6)] and all(os.path.isfile(o["png"]) for o in ov)
      and Image.open(ov[0]["png"]).size == (1600, 900), "EDIT-033 the title: scrim, title, line, until 5.6 s")
ov = r.overlays_for(1, {"title": True, "caption": {"heading": "Header", "text": "Nine rows."}}, 10.0)
ov_short = r.overlays_for(2, {"title": True}, 4.0)
check([(round(o["in"], 3), round(o["out"], 3)) for o in ov[:3]] == [(0.2, 3.5), (0.5, 3.2), (0.95, 3.2)] and abs(ov[3]["in"] - 3.75) < 1e-9
      and abs(ov[3]["out"] - 7.95) < 1e-9 and ov_short[1]["out"] == 3.8, "EDIT-033 with a caption until 3.2 s, the caption after it; a short section")
ov = r.overlays_for(3, {"caption": {"heading": "Open", "step": 2, "at": 1.0}, "keys": [{"keys": ["Shift", "P"], "label": "Opens"}],
                        "chip": {"label": "Red", "prefix": "1/3"}, "end_card": True}, 6.0)
check([(round(o["in"], 3), round(o["out"], 3)) for o in ov] == [(1.0, 5.2), (0.4, 3.6), (0.12, 5.95), (1.5, 6.0)]
      and caps[-1] == "2.  Open" and ov[0]["slide"] == (44, 0) and all(Image.open(o["png"]).size == (1600, 900) for o in ov),
      f"EDIT-034 caption (step number), keycaps, chip, end card and their times ({[(o['in'], o['out']) for o in ov]})")
vs_edit.lower_third = real_lt
ff.calls.clear()
r.final("joined.mkv", "final.wav", os.path.join(TMP, "o2", "v.mp4"), (8.0, 30.0))
a = ff.calls[-1]
fc = a[a.index("-filter_complex") + 1]
check("[2:v]scale=72:72,format=rgba,colorchannelmixer=aa=0.55[wm]" in fc and "overlay=x=W-w-48:y=H-h-36:enable='between(t,8.000,30.000)'" in fc
      and a[a.index("-loop") + 5] == os.path.join(brand_dir, "wm.png"), "EDIT-035 the watermark: bottom right, 4.5% wide, 55%, in its window")
check(a[a.index("-c:v") + 1] == "libx264" and a[a.index("-preset") + 1] == "slow" and a[a.index("-crf") + 1] == "16"
      and a[a.index("-profile:v") + 1] == "high" and "keyint=120:min-keyint=60" in a and a[a.index("-r") + 1] == "60"
      and a[a.index("-c:a") + 1] == "aac" and a[a.index("-b:a") + 1] == "320k" and a[a.index("-ar") + 1] == "48000"
      and "+faststart" in a and f"title={sb2['title']}" in a, "EDIT-002 x264 slow crf 16 High, 60 fps, AAC 320k 48 kHz, fast start, title")
r_d = vs_edit.Renderer(dict(sb2, watermark=False), os.path.join(TMP, "o3"), draft=True, echo=lambda *a: None)
r_d.final("joined.mkv", "final.wav", os.path.join(TMP, "v_draft.mp4"), (1, 2))
check("h264_nvenc" in ff.calls[-1] and "-filter_complex" not in ff.calls[-1], "EDIT-002 --draft: NVENC; no watermark when the storyboard says so")

# ---------------------------------------------------------------- sound
ff.calls.clear()
mpath = r.music(60.0)
check(music_calls[-1] == (os.path.join(r.work, "music.wav"), 60.5, 1, "D", 92.0) and mpath.endswith("music.wav"),
      f"EDIT-040 generated: the track for the video's length with its seed, key and tempo ({music_calls[-1]})")
r.sb["music"] = "none"
check(r.music(60.0) is None, "EDIT-040 none: no music")
r.sb["music"] = os.path.join(brand_dir, "intro.mp4")
r.music(10.0)
a = ff.calls[-1]
check(a[:2] == ["-stream_loop", "-1"] and "afade=t=in:d=1.2,afade=t=out:st=8.000:d=2.000" in a[a.index("-af") + 1]
      and a[a.index("-t") + 1] == "10.000", "EDIT-040 a file: looped to the length, faded in 1.2 s, out over a fifth (at most 4 s)")
r.music(60.0)
check("afade=t=out:st=56.000:d=4.000" in ff.calls[-1][ff.calls[-1].index("-af") + 1], "EDIT-040 a long video: faded out over the last 4 s")
ff.loud = 'x {"input_i" : "-23.5", "input_tp" : "-4.0", "input_lra" : "6.0", "input_thresh" : "-34.0", "target_offset" : "0.2"} y'
ff.calls.clear()
r.mix("joined.mkv", "music.wav", 60.0)
a1, a2, a3 = ff.calls
check("amix=inputs=2:normalize=0:duration=first" in a1[a1.index("-filter_complex") + 1] and "volume=1.0" in a1[a1.index("-filter_complex") + 1]
      and a2[a2.index("-af") + 1] == "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"
      and a3[a3.index("-af") + 1] == "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-23.5:measured_TP=-4.0:measured_LRA=6.0:measured_thresh=-34.0:offset=0.2:linear=true,aresample=48000",
      "EDIT-041 game sound and music mixed, then -14 LUFS in two passes, linear")
ff.loud = '{"input_i" : "-70.0", "input_tp" : "-90", "input_lra" : "0", "input_thresh" : "-80", "target_offset" : "0"}'
open(os.path.join(r.work, "mixed.wav"), "w").write("silence")
ff.calls.clear()
fin = r.mix("joined.mkv", None, 60.0)
check(len(ff.calls) == 2 and open(fin).read() == "silence", "EDIT-041 a silent mix is left as it is")

# ---------------------------------------------------------------- the thumbnail
frame = os.path.join(TMP, "frame.png")
fr = Image.new("RGB", (1600, 900), (100, 120, 140))
fr.paste((160, 130, 110), (800, 0, 1600, 900))
fr.save(frame)
nb = vs_common.load_brand("neutral")
out = vs_edit.thumbnail(nb, frame, os.path.join(TMP, "thumb.jpg"), "Tiger Pro Edition", "pro")
im = Image.open(out).convert("RGB")
from PIL import ImageEnhance  # noqa: E402
ref = ImageEnhance.Color(ImageEnhance.Contrast(fr.resize((1280, 720), Image.LANCZOS)).enhance(1.08)).enhance(1.12)
close = lambda p, q: all(abs(x - y) <= 3 for x, y in zip(p, q))
acc = tuple(int(nb["colors"]["accent"][i:i + 2], 16) for i in (1, 3, 5))
light = tuple(int(nb["colors"]["light"][i:i + 2], 16) for i in (1, 3, 5))
bottom = [im.getpixel((x, y)) for x in range(0, 1280, 2) for y in range(560, 712, 2)]
n_acc = sum(1 for p in bottom if close(p, acc))
n_light = sum(1 for p in bottom if close(p, light))
check(im.size == (1280, 720) and close(im.getpixel((100, 100)), ref.getpixel((100, 100))) and close(im.getpixel((1200, 100)), ref.getpixel((1200, 100)))
      and n_acc > 50 and n_light > 50 and im.getpixel((1270, 716))[0] < ref.getpixel((1270, 716))[0] - 30,
      f"EDIT-050 1280x720, more contrast and color, a dark gradient at the bottom, the words in light and the accent ({n_acc}, {n_light})")
out2 = vs_edit.thumbnail(nb, frame, os.path.join(TMP, "thumb2.jpg"), "One Two")
im2 = Image.open(out2).convert("RGB")
n_acc2 = sum(1 for p in (im2.getpixel((x, y)) for x in range(0, 1280, 2) for y in range(560, 712, 2)) if close(p, acc))
ovb = dict(nb, thumbnail_overlay=os.path.join(TMP, "ov.png"))
Image.new("RGBA", (64, 64), (255, 0, 0, 255)).save(ovb["thumbnail_overlay"])
im3 = Image.open(vs_edit.thumbnail(ovb, frame, os.path.join(TMP, "thumb3.jpg"), "X")).convert("RGB")
check(n_acc2 > 50 and close(im3.getpixel((100, 100)), (255, 0, 0)), "EDIT-050 no accent: the last word; the brand's overlay")

# ---------------------------------------------------------------- chapters, description, render's other files
segs = [{"kind": "hook", "seconds": 4}, {"kind": "section", "chapter": "Overview", "seconds": 30}, {"kind": "section", "chapter": "Colors", "seconds": 30},
        {"kind": "outro", "seconds": 20}]
ch = vs_edit.chapters_of(segs, [0, 4, 34, 64], {}, 84)
check(ch == [("00:00", "Intro"), ("00:34", "Colors"), ("01:04", "More mods")], f"EDIT-051 More mods at the outro; under 10 s merged ({ch})")
dsc = vs_edit.description(sb, dict(nb, name="DTM Mods", links={"More mods": "https://dtmmods.com"}, tags=["FS25"], hashtags="#FS25"),
                          [("00:00", "Intro"), ("00:34", "Colors")], "made with DTM Video Studio's own music generator (free to use)")
check(dsc.splitlines() == ["TITLE IDEAS", "  Ropa Tiger 6S Pro Edition | Farming Simulator 25 mod | DTM Mods",
                           " Ropa Tiger 6S Pro Edition 1.2.3.4: showcase | FS25", "", "TAGS", "  FS25, Ropa Tiger 6S Pro Edition", "",
                           "DESCRIPTION", "", "The Tiger, but better. Six rows.", "",
                           "Download (free): https://dtmmods.com/mods/ropatiger6s-proedition/", "Version in this video: 1.2.3.4", "",
                           "Chapters", "00:00 Intro", "00:34 Colors", "", "More mods: https://dtmmods.com", "",
                           "Music: made with DTM Video Studio's own music generator (free to use)", "", "#FS25"],
      "EDIT-052 description.txt: title ideas, tags, the description, download, version, chapters, links, music, hashtags")

out_dir = os.path.join(TMP, "rec", "video")
ff.calls.clear()
ff.loud = '{"input_i" : "-20", "input_tp" : "-3", "input_lra" : "5", "input_thresh" : "-30", "target_offset" : "0"}'
sb3 = dict(sb, music="generated", hook=None, sections=sb["sections"][:3], brand=BRAND)
res = vs_edit.render(sb3, out_dir, clean=True, shorts=True, echo=lambda *a: None)
saved = json.load(open(os.path.join(out_dir, "storyboard.json")))
check(saved["title"] == sb3["title"] and os.path.basename(res["video"]) == "ropa-tiger-6s-pro-edition_1600x900.mp4",
      "EDIT-001 EDIT-002 the storyboard saved beside the video, named after the title")
check(not os.path.isdir(os.path.join(out_dir, "_work")), "EDIT-003 --clean deletes _work")
th = Image.open(os.path.join(out_dir, "thumbnail.jpg"))
thc = ff.find("thumb_frame.png")[0]
check(th.size == (1280, 720) and abs(float(thc[thc.index("-ss") + 1]) - 0.85 * 5.0) < 1e-3 and "description.txt" in os.listdir(out_dir),
      "EDIT-050 EDIT-052 render: the thumbnail from its clip at 85%, the description")
# the pieces' starts: the intro (3 s), then three sections (the stub's pieces are 6 s long) with 0.6 s fades between
teaser = [c for c in ff.calls if c[-1].endswith("teaser.mp4")][0]
gif = [c for c in ff.calls if c[-1].endswith("teaser.gif")][0]
s0 = 3.0 - 0.6
s1 = s0 + 6.0 - 0.6
check(abs(float(teaser[teaser.index("-ss") + 1]) - (s1 + 1.0)) < 1e-3 and teaser[teaser.index("-t") + 1] == "5.000" and "-an" in teaser
      and "fade=t=in:d=0.4,fade=t=out:st=4.500:d=0.5" in teaser and gif[gif.index("-t") + 1] == "5.000"
      and "fps=15,scale=640:-2" in gif[gif.index("-filter_complex") + 1],
      f"EDIT-053 the teaser from the second section, 1 s in, 8 s or the section less 1 s; the gif 6 s at 15 fps, 640 wide")
short = [c for c in ff.calls if c[-1].endswith("shorts.mp4")][0]
fc = short[short.index("-filter_complex") + 1]
check(short[short.index("-ss") + 1] == f"{s0:.3f}" and short[short.index("-t") + 1] == "17.000" and "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur" in fc
      and "[bg][fg]overlay=(W-w)/2:(H-h)/2" in fc and "afade=t=out:st=15.500:d=1.5" in short,
      "EDIT-054 Shorts: 1080x1920 over a blurred copy, the sections less 1 s (at most 45), the sound fading out over 1.5 s")
check(vs_edit.make_shorts.__defaults__[-1] == 45, "EDIT-054 at most 45 s")
wm = [c for c in ff.calls if any("colorchannelmixer=aa=0.55" in a for a in c)][0]
check(f"between(t,{s0 + 6:.3f},{s1 + 6 - 0.6 + 6:.3f})" in wm[wm.index("-filter_complex") + 1], "EDIT-035 render: the watermark from 6 s into the first section to the end of the last")

# ---------------------------------------------------------------- the commands
got = {}
vs_edit.render = lambda sbx, out, draft=False, shorts=False, clean=False, **k: got.update(sb=sbx, out=out, draft=draft, shorts=shorts) or \
    {"video": os.path.join(out, "v.mp4"), "seconds": 10, "chapters": None}
vs_edit.check = lambda path: got.setdefault("checked", path) and [("ok", "fine")]
with redirect_stdout(io.StringIO()) as o:
    fs25_video.main(["storyboard", clip_dir, "--brand", BRAND, "--repo", repo])
written = json.load(open(os.path.join(clip_dir, "storyboard.json")))
written["title"] = "Edited title"
json.dump(written, open(os.path.join(clip_dir, "storyboard.json"), "w"))
with redirect_stdout(io.StringIO()) as o:
    fs25_video.main(["make", clip_dir, "--storyboard", os.path.join(clip_dir, "storyboard.json"), "--draft"])
check(got["sb"]["title"] == "Edited title" and got["out"] == os.path.join(TMP, "rec", "video") and got["draft"] is True
      and got["checked"] == os.path.join(TMP, "rec", "video", "v.mp4") and "(no chapters: too short)" in o.getvalue(),
      "EDIT-001 storyboard writes clips/storyboard.json; make --storyboard renders it into video/ beside the clips and checks it")

# ---------------------------------------------------------------- the check
ve = vs_edit
ve.check, ve.render = REAL_CHECK, REAL_RENDER
ve.probe = lambda p: {"width": 1280, "height": 720, "fps": 30.0, "duration": 61.0, "audio": False}
ff.check_err = ("[Parsed_blackdetect] black_start:1.5 black_end:2.5 black_duration:1.0\n[freezedetect] freeze_start: 10.0\n"
                "[freezedetect] freeze_duration: 3.2\n  Integrated loudness:\n    I:         -17.0 LUFS\n  True peak:\n    Peak:        -1.2 dBFS\n")
open(os.path.join(TMP, "v.mp4"), "wb").write(b"0" * 2000000)
rep = ve.check(os.path.join(TMP, "v.mp4"))
check(rep == [("ok", "1280x720, 30 fps, 61.0 s, 2 MB"), ("!", "size 1280x720, wanted 1600x900"), ("!", "30.00 fps, wanted 60"), ("?", "no sound"),
              ("?", "loudness -17.0 LUFS (YouTube plays at -14)"), ("ok", "loudness -17.0 LUFS, true peak -1.2 dBFS"),
              ("?", "black from 1.5 to 2.5 s (1.0 s)"), ("?", "frozen picture from 10.0 s for 3.2 s")]
      and "blackdetect=d=0.6:pix_th=0.06,freezedetect=n=0.002:d=2.5" in ff.calls[-1], f"EDIT-060 the check ({rep})")
ve.probe = lambda p: {"width": 1600, "height": 900, "fps": 59.7, "duration": 61.0, "audio": True}
ff.check_err = "    I:         -14.8 LUFS\n"
rep2 = ve.check(os.path.join(TMP, "v.mp4"))
ve.probe = lambda p: {"width": 1280, "height": 720, "fps": 60, "duration": 1, "audio": True}
open(os.path.join(TMP, "x.mp4"), "wb").close()
with redirect_stdout(io.StringIO()):
    rc_bad = fs25_video.main(["check", os.path.join(TMP, "x.mp4")])
check([lvl for lvl, _ in rep2] == ["ok", "ok"] and rc_bad == 1, "EDIT-060 within 0.5 fps and 1.5 LU: fine; a wrong size exits 1")

# ---------------------------------------------------------------- the brand and the mod's details
bdir = os.path.join(TMP, "b1", "b2", "repo")
os.makedirs(os.path.join(TMP, "b1", "_brand", "font"))
os.makedirs(bdir)
open(os.path.join(TMP, "b1", "_brand", "font", "Outfit.ttf"), "w").close()
check(vs_common.find_upwards(os.path.join("_brand", "font", "Outfit.ttf"), start=bdir) == os.path.join(TMP, "b1", "_brand", "font", "Outfit.ttf")
      and vs_common.find_upwards(os.path.join("_brand", "font", "Outfit.ttf"), start=os.path.join(bdir, "a", "b")) is None,
      "EDIT-070 the kit is found in the repository's folder or the 3 above it")
real_find = vs_common.find_upwards
vs_common.find_upwards = lambda rel, start=None, levels=4: None
auto_none = vs_common.load_brand("auto")
vs_common.find_upwards = lambda rel, start=None, levels=4: "/x/Outfit.ttf" if rel.endswith("Outfit.ttf") else None
auto_dtm = vs_common.load_brand("auto")
vs_common.find_upwards = real_find
json.dump(dict(brand, font="font.ttf"), open(os.path.join(brand_dir, "brand_font.json"), "w"))
own = vs_common.load_brand(os.path.join(brand_dir, "brand_font.json"))
check(auto_none["name_or_path"] == "neutral" and auto_dtm["name_or_path"] == "dtm" and auto_dtm["byline"] == "DTM Mods"
      and own["intro"] == os.path.join(brand_dir, "intro.mp4") and own["font"] == os.path.join(brand_dir, "font.ttf"),
      "EDIT-070 auto: DTM's kit when found, else neutral; a JSON's files found next to it")
check(auto_none["font"] == next((f for f in vs_common.SYSTEM_FONTS if os.path.isfile(f)), None), "EDIT-070 no font: a system font")
info = vs_common.mod_info(repo)
check(info == {"title": "Ropa Tiger 6S Pro Edition", "version": "1.2.3.4", "author": "Fennell",
               "description": "The Tiger, but better. Six rows.", "name": "FS25_RopaTiger6S_ProEdition"},
      f"EDIT-071 the mod's details from its modDesc ({info})")

shutil.rmtree(TMP, ignore_errors=True)
done()
