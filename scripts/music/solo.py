"""SOLO — lo-fi study loop for single play and sprint. F major, 80 BPM,
24-bar loop (72 s). One ii9-V13-Imaj9-vi9 loop throughout; the sections
differ by which parts play.

A (1-8)  keys, bass, drums (kick and hats only in bars 1-2), vibes answers
B (9-16) the vibraphone melody
C (17-24) drums and bass drop out for two bars, then the melody climbs
"""
from lib import Song

s = Song("solo", 80, 24, "hip_hop_lofi")
for start, label in ((1, "A"), (9, "B"), (17, "C")):
    s.section(start, 8, label, "F major", ["ii7", "V7", "Imaj7", "vi7"] * 2)

SW = dict(swing_percent=60, swing_grid="sixteenth")
s.ret("Room", [("auris.fx.reverb", dict(room_size=0.35, damping=0.7, mix=1.0, pre_delay_ms=10)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250, lp_enabled=1, lp_freq=7000))], gain=-6)
s.ret("Tape", [("auris.fx.tape", dict(time=560, feedback=0.35, wow=0.4, flutter=0.35, age=0.5, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-9)

keys = s.track("Keys", "Felt piano", gain=6, preset="electric_piano_soul",
               perf=dict(SW, humanize=0.3), sends=[("Room", -8), ("Tape", -14)],
               fx=[("auris.fx.tube", dict(drive_db=8, output_db=-4, iron=0.4)),
                   ("auris.fx.eq", dict(lp_enabled=1, lp_freq=8500, hp_enabled=1, hp_freq=90))])
vibes = s.track("Vibes", "Vibraphone", gain=1, pan=0.15, perf=dict(SW, humanize=0.35),
                sends=[("Tape", -4), ("Room", -6)], fx=[("auris.fx.eq", dict(lp_enabled=1, lp_freq=9000))])
bass = s.track("Bass", "Upright bass", gain=-1, preset="finger_bass", perf=dict(SW, humanize=0.2))
drums = s.track("Drums", "Dry drum kit", kind="drum", gain=-1, perf=dict(SW, humanize=0.35), sends=[("Room", -14)],
                fx=[("auris.fx.distortion", dict(mode=3, bits=11, mix=0.25, drive_db=0)),
                    ("auris.fx.eq", dict(lp_enabled=1, lp_freq=7500, hs_gain=-2))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-14, ratio=1.8, attack_ms=30, release_ms=200, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=6, ceiling_db=-1.0, release_ms=120))]

# --- keys: rootless voicings, a lazy push before beat four -------------------
VOICE = {"Gm9": "Bb3 D4 F4 A4", "C13": "Bb3 D4 E4 A4", "Fmaj9": "A3 C4 E4 G4", "Dm9": "F3 A3 C4 E4"}
CH = ["Gm9", "C13", "Fmaj9", "Dm9"]
for bar in range(1, 25):
    v = VOICE[CH[(bar - 1) % 4]]
    soft = 17 <= bar <= 18
    keys.part.chord(bar, 1, 2.5, v, 0.5 if soft else 0.56)
    keys.part.chord(bar, 3.75, 1.0 if bar % 4 else 1.25, v, 0.4 if soft else 0.46)

# --- bass: long roots and a chromatic step into the next chord --------------
WALK = ["G1/2 r/1 D2/.5 A1/.5", "C2/2 r/1 G1/.5 E1/.5", "F1/2 r/1 C2/.5 E2/.5", "D2/2 r/1 A1/.5 F1/.5"]
for bar in list(range(1, 17)) + list(range(19, 25)):
    bass.part.line(bar, 1, WALK[(bar - 1) % 4], vel=0.78)

# --- vibes ----------------------------------------------------------------------
V = vibes.part
# A: short answers at the end of each four-bar phrase
V.line(4, 2, "C6/.5 A5/.5 F5/1 r/1", vel=0.55)
V.line(8, 2, "D6/.5 C6/.5 A5/.5 G5/.5 F5/1", vel=0.55)
# B: the theme — a rising figure that turns, then an answer that falls home
V.line(9, 1, "r/1 A4/.5 C5/.5 D5/1 F5/1", vel=0.68)
V.line(10, 1, "E5/1.5 D5/.5 C5/1 r/1", vel=0.62)
V.line(11, 1, "r/.5 G5/.5 A5/.5 G5/.5 E5/1 C5/1", vel=0.65)
V.line(12, 1, "D5/3 r/1", vel=0.6)
V.line(13, 1, "r/1 A4/.5 C5/.5 D5/1 F5/.5 G5/.5", vel=0.68)
V.line(14, 1, "A5/1.5 G5/.5 E5/1 r/1", vel=0.64)
V.line(15, 1, "r/.5 C5/.5 D5/.5 E5/.5 G5/1 E5/1", vel=0.62)
V.line(16, 1, "F5/2 E5/1 r/1", vel=0.6)
# C: two bars of keys alone, then the theme a third higher and resolving down
V.line(18, 3, "C6/.5 A5/.5 G5/1", vel=0.45)
V.line(19, 1, "r/1 E5/.5 G5/.5 A5/1 C6/1", vel=0.68)
V.line(20, 1, "A5/2 G5/.5 F5/.5 E5/1", vel=0.62)
V.line(21, 1, "D5/1.5 F5/.5 A5/1 G5/1", vel=0.64)
V.line(22, 1, "E5/3 r/1", vel=0.58)
V.line(23, 1, "r/.5 A4/.5 C5/.5 E5/.5 G5/2", vel=0.62)
V.line(24, 1, "F5/1 E5/1 D5/1 r/1", vel=0.58)

# --- drums (16th grid) -----------------------------------------------------------
D = drums.part
K = "x.....x...o....."
S = "....x.......x..."
H = "x.o.x.o.x.o.xgo."
for bar in range(1, 25):
    if bar in (17, 18):
        continue
    if bar in (1, 2):
        D.bar(bar, step=0.25, k="x.........o.....", h="o.g.o.g.o.g.o.g.")
        continue
    h = H if bar % 4 else "x.o.x.o.x.o.x..."
    D.bar(bar, step=0.25, k=K if bar % 8 else "x.....x.........", s=S, h=h)
    if bar % 4 == 0:
        D.bar(bar, step=0.25, oh="..............o.")
# the bar before C drops the kick for the last beat
D.notes = [x for x in D.notes if not (x["bar"] == 16 and x["beat"] >= 4 and x["pitch"] == 36)]

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/solo_loop.wav", loop=True)
