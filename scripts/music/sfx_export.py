"""Build and render the sound effects, then cut them into the game's files.

usage: python sfx_export.py <out dir> <game assets/sfx dir>

Every effect is cut from its slot, faded out over its last few
milliseconds, mixed to mono and peak-normalized to -1 dBFS. Each also
gets a muffled twin in `muffled/` (two 750 Hz low-passes and a soft
limiter), which the game plays while the zone stops time.
"""
import os, re, subprocess, sys
import sfx
from lib import AURIS

SR = 48000


def run(args):
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(" ".join(args) + "\n" + p.stderr[-2000:])
    return p.stdout + p.stderr


def peak_db(path):
    out = run(["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"])
    return float(re.search(r"max_volume: (-?[\d.]+) dB", out)[1])


def finish(src, dst, start=None, length=None):
    """Cut, fade, mono, normalize; then the muffled twin."""
    tmp = dst + ".tmp.wav"
    chain = []
    if start is not None:
        fade = min(0.15, length * 0.4)
        chain = [f"atrim=start={start}:duration={length}", "asetpts=N/SR/TB",
                 f"afade=t=out:st={length - fade}:d={fade}"]
    chain.append("pan=mono|c0=0.5*c0+0.5*c1")
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", ",".join(chain), "-ar", str(SR), "-c:a", "pcm_s16le", tmp])
    gain = -1.0 - peak_db(tmp)
    run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"volume={gain}dB", "-c:a", "pcm_s16le", dst])
    os.remove(tmp)
    wet = os.path.join(os.path.dirname(dst), "muffled", os.path.basename(dst))
    run(["ffmpeg", "-y", "-v", "error", "-i", dst, "-af",
         "lowpass=f=750,lowpass=f=750,volume=4dB,alimiter=limit=0.89:level=disabled",
         "-c:a", "pcm_s16le", wet])


if __name__ == "__main__":
    out, assets = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(assets, "muffled"), exist_ok=True)

    path = sfx.s.build(out)
    full = f"{out}/sfx_full.wav"
    run([AURIS, "render", path, "-o", full, "--force", "--bit-depth", "16"])
    slot = 2 * 4 * sfx.BEAT
    for i, name in enumerate(sfx.ORDER):
        length = sfx.SFX[name][0]
        finish(full, f"{assets}/{name}.wav", start=i * slot, length=length)
        print(f"{name}: {length:.2f}s")

    path = sfx.alarm.build(out)
    cycle = f"{out}/sfx_alarm_cycle.wav"
    run([AURIS, "render", path, "-o", cycle, "--loop", "--force", "--bit-depth", "16"])
    finish(cycle, f"{assets}/danger_alarm.wav")
    print("danger_alarm: loop")
