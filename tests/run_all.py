"""Runs every offline test of DTM Video Studio (tests/test_*.py), each in its own Python. No game needed.

    pip install lupa pillow            (numpy and ffmpeg too for test_music and test_pipeline; skipped without)
    python tests/run_all.py            exit code 0 = all passed

In CI (the environment variable CI is set) test_pipeline.py is left out: it encodes a whole video (minutes), and
every requirement it checks is checked by a faster test too. Run it here, before a release.

The mod's tests load scripts/VideoStudio.lua into Lua 5.1 (lupa) on a stand-in for the game (tests/harness.py);
the tools' tests stub the game, Steam and ffmpeg. Every check message names the requirement IDs (docs/specs) it
checks.
"""
import glob, os, subprocess, sys, time

sys.dont_write_bytecode = True        # no __pycache__ in the repository
HERE = os.path.dirname(os.path.abspath(__file__))
HEAVY = {"test_pipeline.py"}


def main():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    failed, skipped = [], []
    tests = sorted(glob.glob(os.path.join(HERE, "test_*.py")))
    for path in tests:
        name = os.path.basename(path)
        if name in HEAVY and os.environ.get("CI"):
            skipped.append(name)
            print(f"skip  {name}: heavy, left out in CI (run it locally)")
            continue
        t0 = time.time()
        r = subprocess.run([sys.executable, path], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        out = (r.stdout or "") + (r.stderr or "")
        bad = [l for l in out.splitlines() if l.startswith("FAIL")]
        if r.returncode != 0:
            failed.append(name)
            print(f"FAIL  {name} ({time.time() - t0:.0f} s)")
            print("\n".join("      " + l for l in (bad or out.splitlines()[-30:])))
        elif out.startswith("SKIPPED"):
            skipped.append(name)
            print(f"skip  {name}: {out.strip()}")
        else:
            n = sum(1 for l in out.splitlines() if l.startswith("ok "))
            print(f"ok    {name}: {n} checks ({time.time() - t0:.0f} s)")
    print(f"\n{len(tests) - len(failed) - len(skipped)} passed, {len(skipped)} skipped, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
