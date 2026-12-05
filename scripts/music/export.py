"""Render every song, encode Ogg Vorbis for the game, and write the score
sidecar (loop points and notes for the piano-roll backdrop).

usage: python export.py <out dir> <game assets/music dir> [song ...]
"""
import json, os, subprocess, sys, wave
from mcp import Client
from lib import AURIS

SR = 48000
META = {
    # name: (title, tonic pitch class, minor?, intro_bars)
    "title": ("First Light", 2, False, 0),
    "solo": ("Quiet Columns", 5, False, 0),
    "zen": ("Still Water", 3, False, 0),
    "zen_peak": ("Weightless", 1, False, 0),
    "versus": ("Overdrive Duel", 4, True, 0),
    "result": ("Afterglow", 10, False, 2),
    "title_b": ("Snowfield", 5, False, 0),
    "solo_b": ("Window Seat", 7, False, 0),
    "zen_b": ("Paper Lanterns", 9, False, 0),
    "zen_peak_b": ("Orbit", 4, False, 0),
    "versus_b": ("Red Zone", 2, True, 0),
    "result_b": ("Encore", 5, False, 2),
    "versus_c": ("Iron Banner", 7, True, 0),
    "versus_d": ("Full Throttle", 9, False, 0),
    "solo_c": ("Corner Café", 3, False, 0),
    "zen_c": ("Morning Mist", 5, False, 0),
    "zen_peak_c": ("Lighthouse", 10, False, 0),
}
ROLE = {"lead": 0, "harmony": 1, "bass": 2, "drums": 3}


def role(name, kind):
    if kind == "Drum":
        return ROLE["drums"]
    n = name.lower()
    if n in ("lead", "flute", "vibes", "kalimba", "glock", "trumpet", "bell", "piano"):
        return ROLE["lead"]
    if n in ("bass", "sub", "timpani"):
        return ROLE["bass"]
    return ROLE["harmony"]


def run(args):
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(" ".join(args) + "\n" + p.stderr[-2000:] + p.stdout[-500:])
    return p.stdout


def frames(path):
    with wave.open(path) as w:
        return w.getnframes()


def export(out, assets, name):
    title, tonic, minor, intro = META[name]
    proj = f"{out}/{name}/{name}.auris"
    c = Client()
    info = c.call("inspect_project", {"project": proj})
    bpm = info["tempo_map"]["points"][0]["bpm"]
    loop = info["loop_region"]
    tpq = info["ticks_per_quarter"]
    bar_ticks = 4 * tpq
    loop_start_tick = loop[0]
    assert loop_start_tick == intro * bar_ticks, (name, loop)
    sec_per_beat = 60.0 / bpm

    # --- audio -------------------------------------------------------------------
    cycle = f"{out}/{name}_cycle.wav"
    run([AURIS, "render", proj, "-o", cycle, "--loop", "--force", "--bit-depth", "16"])
    wav = cycle
    intro_frames = 0
    if intro:
        full = f"{out}/{name}_full.wav"
        run([AURIS, "render", proj, "-o", full, "--force", "--bit-depth", "16", "--no-tail"])
        intro_frames = round(intro * 4 * sec_per_beat * SR)
        xf = 480  # 10 ms: the intro's own sound fades into the loop's first cycle
        wav = f"{out}/{name}_joined.wav"
        fc = (f"[0:a]atrim=end_sample={intro_frames + xf},asetpts=N/SR/TB[a];"
              f"[1:a]asetpts=N/SR/TB[b];[a][b]acrossfade=ns={xf}:c1=tri:c2=tri[o]")
        run(["ffmpeg", "-y", "-v", "error", "-i", full, "-i", cycle, "-filter_complex", fc, "-map", "[o]",
             "-c:a", "pcm_s16le", wav])
    total = frames(wav)
    cyc = frames(cycle)
    assert total == intro_frames + cyc, (total, intro_frames, cyc)
    ogg = f"{assets}/{name}.ogg"
    run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg])

    # --- score ---------------------------------------------------------------------
    notes = []
    loop_end_tick = loop_start_tick + round(cyc / SR / sec_per_beat * tpq)
    for t in info["tracks"]:
        # doubled parts would draw every note twice on the piano roll
        if t["kind"] not in ("Instrument", "Drum") or t["name"] in ("Guitar R", "Lead Double"):
            continue
        r = role(t["name"], t["kind"])
        for cl in t["clips"]:
            off = 0
            while True:
                page = c.call("read_notes", {"project": proj, "clips": [{"clip": cl["clip"], "offset": off}]})
                clip = page["clips"][0]
                for n in clip["notes"]:
                    beat0 = (n["bar"] - 1) * 4 + (n["beat"] - 1)
                    start = beat0 * sec_per_beat
                    end = start + n["length_beats"] * sec_per_beat
                    if intro == 0:
                        # the file starts at the loop start
                        start -= loop_start_tick / tpq * sec_per_beat
                        end -= loop_start_tick / tpq * sec_per_beat
                    notes.append([round(start, 4), round(end, 4), n["pitch"], r, round(n["velocity"], 3)])
                nxt = clip.get("next_offset")
                if not nxt:
                    break
                off = nxt
    notes.sort()
    meta = {
        "title": title,
        "bpm": bpm,
        "beats_per_bar": 4,
        "tonic": tonic,
        "minor": minor,
        "sample_rate": SR,
        "loop_start": intro_frames,
        "loop_end": total,
        "notes": notes,
    }
    with open(f"{assets}/{name}.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, separators=(",", ":"))
    print(f"{name}: {total / SR:.2f}s (loop {intro_frames}..{total}), {len(notes)} notes, "
          f"ogg {os.path.getsize(ogg) // 1024} KiB")


if __name__ == "__main__":
    out, assets = sys.argv[1], sys.argv[2]
    os.makedirs(assets, exist_ok=True)
    for name in sys.argv[3:] or META:
        export(out, assets, name)
