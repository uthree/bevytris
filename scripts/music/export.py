"""Render Auris projects as Ogg Vorbis loops for the game.

Usage: python export.py <out dir> <game assets/music dir> [song ...]
"""

import subprocess
import sys
import wave
from pathlib import Path

from lib import AURIS, chk
from mcp import Client

SR = 48_000


def run(args):
    result = subprocess.run(args, check=False, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(" ".join(map(str, args)) + "\n" + result.stderr[-2000:])


def frames(path):
    with wave.open(str(path)) as wav:
        return wav.getnframes()


def export(project, assets):
    out = project.parent.parent
    name = project.stem
    info = chk(Client().call("inspect_project", {"project": project.as_posix()}))
    start_tick, _ = info["loop_region"]
    bpm = info["tempo_map"]["points"][0]["bpm"]
    intro_frames = round(start_tick / info["ticks_per_quarter"] * 60 / bpm * SR)

    cycle = out / f"{name}_cycle.wav"
    run([AURIS, "render", project, "-o", cycle, "--loop", "--force", "--bit-depth", "16"])
    wav = cycle
    if intro_frames:
        full = out / f"{name}_full.wav"
        run([AURIS, "render", project, "-o", full, "--force", "--bit-depth", "16", "--no-tail"])
        # Fade the intro into the first 10 ms of the warmed loop.
        crossfade = 480
        wav = out / f"{name}_joined.wav"
        filters = (
            f"[0:a]atrim=end_sample={intro_frames + crossfade},asetpts=N/SR/TB[a];"
            f"[1:a]asetpts=N/SR/TB[b];[a][b]acrossfade=ns={crossfade}:c1=tri:c2=tri[o]"
        )
        run([
            "ffmpeg", "-y", "-v", "error", "-i", full, "-i", cycle,
            "-filter_complex", filters, "-map", "[o]", "-c:a", "pcm_s16le", wav,
        ])
    total = frames(wav)
    assert total == intro_frames + frames(cycle), (name, total, intro_frames)

    ogg = assets / f"{name}.ogg"
    run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg])
    print(f"{name}: {total / SR:.2f}s (loop {intro_frames}..{total}), "
          f"ogg {ogg.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    out, assets = (Path(path).resolve() for path in sys.argv[1:3])
    names = sys.argv[3:] or sorted(
        path.stem for path in out.glob("*/*.auris") if path.parent.name == path.stem
    )
    if not names:
        raise SystemExit(f"No Auris projects found in {out}")
    assets.mkdir(parents=True, exist_ok=True)
    for name in names:
        export(out / name / f"{name}.auris", assets)
