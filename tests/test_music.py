"""The music generator (XTRA-001..003). Needs numpy (the tools' own requirement); without it this test is skipped.

    python tests/test_music.py
"""
import os, shutil, sys, tempfile, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, done, TOOLS  # noqa: E402
sys.path.insert(0, TOOLS)
try:
    import numpy as np
except ImportError:
    print("SKIPPED: numpy isn't installed (pip install numpy); the music generator needs it")
    sys.exit(0)
import vs_music, fs25_video  # noqa: E402
from contextlib import redirect_stdout  # noqa: E402
import io  # noqa: E402

tmp = tempfile.mkdtemp(prefix="vs_music_")


def read(path):
    with wave.open(path) as w:
        info = (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes())
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2) / 32767.0
    return info, data


a = os.path.join(tmp, "a.wav")
with redirect_stdout(io.StringIO()) as o:
    rc = fs25_video.main(["music", a, "12.5", "--seed", "2"])
(rate, ch, width, n), x = read(a)
check(rc == 0 and o.getvalue().strip() == a and (rate, ch, width) == (48000, 2, 2) and n == int(12.5 * 48000),
      f"XTRA-001 a 48 kHz, 2 channel, 16 bit WAV of exactly that length ({n} frames)")
check(abs(np.abs(x).max() - 0.89) < 0.001, f"XTRA-001 its loudest sample at 0.89 of full scale ({np.abs(x).max():.4f})")
b = vs_music.write(os.path.join(tmp, "b.wav"), 12.5, seed=2)
c = vs_music.write(os.path.join(tmp, "c.wav"), 12.5, seed=3)
d = vs_music.write(os.path.join(tmp, "d.wav"), 12.5, seed=2, key="F")
xb, xc, xd = read(b)[1], read(c)[1], read(d)[1]
check(np.array_equal(x, xb) and not np.allclose(x, xc, atol=0.05) and not np.allclose(x, xd, atol=0.05)
      and len({tuple(vs_music.PROGRESSIONS[s % 4]) for s in (1, 2, 3, 4)}) == 4,
      "XTRA-002 the same seed makes the same track; another seed or key another one")
fade_in = np.abs(x[:int(0.1 * 48000)]).max()
first = np.abs(x[:int(1.5 * 48000)]).mean()
middle = np.abs(x[int(5 * 48000):int(6.5 * 48000)]).mean()
end_len = int(min(5.0, 12.5 / 6) * 48000)
check(fade_in < 0.02 and first < middle and np.abs(x[-200:]).max() < 0.01 and np.abs(x[-end_len:-end_len + 4800]).mean() > np.abs(x[-4800:]).mean() * 3,
      f"XTRA-003 fades in from silence and out to silence over its end ({fade_in:.4f}, {first:.3f} < {middle:.3f})")
long = read(vs_music.write(os.path.join(tmp, "e.wav"), 40, seed=1))[1]
check(np.abs(long[-int(5 * 48000) - 4800:-int(5 * 48000)]).mean() > 5 * np.abs(long[-int(0.5 * 48000):]).mean()
      and np.abs(long[-int(5.5 * 48000):-int(5 * 48000)]).mean() > 0.05, "XTRA-003 a longer track fades over its last 5 s")
shutil.rmtree(tmp, ignore_errors=True)
done()
