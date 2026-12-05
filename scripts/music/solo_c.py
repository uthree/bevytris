"""SOLO C "Corner Café" — the third single-play piece. Eb major, 84 BPM,
swung sixteenths, 24-bar loop (68.6 s). Neo-soul: warm guitar chords,
finger bass, a soft dry kit and a flute tune.

A(1-8) -> B(9-16, the tune reaches its top) -> A(17-24).
"""
from lib import Song

s = Song("solo_c", 84, 24, "rnb_neo_soul")
A = ["Abmaj7", "Gm7", "Fm7", "Bb7"] * 2
B = ["Cm7", "Fm7", "Bb7", "Ebmaj7", "Abmaj7", "Gm7", "Fm7", "Bb7"]
PLAN = A + B + A
RN = {"Abmaj7": "IVmaj7", "Gm7": "iii7", "Fm7": "ii7", "Bb7": "V7", "Cm7": "vi7", "Ebmaj7": "Imaj7"}
s.section(1, 8, "A", "Eb major", [RN[c] for c in A])
s.section(9, 8, "B", "Eb major", [RN[c] for c in B])
s.section(17, 8, "A2", "Eb major", [RN[c] for c in A])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.4, damping=0.65, mix=1.0, pre_delay_ms=12)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-5)

SW = dict(swing_percent=58, swing_grid="sixteenth")
lead = s.track("Flute", "Flute", gain=2, pan=0.1, perf=dict(SW, humanize=0.3), sends=[("Room", -6)])
gtr = s.track("Guitar", "Warm electric guitar", gain=-1, pan=-0.3, perf=dict(SW, humanize=0.3), sends=[("Room", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=120))])
bass = s.track("Bass", "Finger bass", gain=-3, preset="finger_bass", perf=dict(SW, humanize=0.2))
drums = s.track("Drums", "Dry drum kit", kind="drum", gain=-4, perf=dict(SW, humanize=0.3), sends=[("Room", -14)],
                fx=[("auris.fx.eq", dict(hs_enabled=1, hs_freq=6000, hs_gain=-4))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=200, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=4, ceiling_db=-1.0, release_ms=150))]

GV = {"Abmaj7": "G3 C4 Eb4", "Gm7": "F3 Bb3 D4", "Fm7": "Eb3 Ab3 C4", "Bb7": "Ab3 D4 F4",
      "Cm7": "Bb3 Eb4 G4", "Ebmaj7": "G3 Bb3 D4"}
ROOT = {"Abmaj7": ("Ab1", "Eb2"), "Gm7": ("G1", "D2"), "Fm7": ("F1", "C2"), "Bb7": ("Bb1", "F2"),
        "Cm7": ("C2", "G2"), "Ebmaj7": ("Eb2", "Bb2")}
for i, ch in enumerate(PLAN):
    bar = 1 + i
    # a lazy neo-soul comp: on 1, pushed into 3, a short one on 4
    gtr.part.chord(bar, 1, 0.75, GV[ch], 0.62)
    gtr.part.chord(bar, 2.75, 0.75, GV[ch], 0.55)
    gtr.part.chord(bar, 4, 0.25, GV[ch], 0.45)
    r, f = ROOT[ch]
    bass.part.line(bar, 1, f"{r}/1.5 r/.5 {r}/.5 {f}/.5 {r}/1", vel=0.75)
# the last note of every bar goes up the octave, a little lift into the next chord
for x in bass.part.notes:
    if x["beat"] == 4.0:
        x["pitch"] += 12

L = lead.part
TUNE = [
    "r/.5 Eb5/.5 G5/.5 Bb5/.5 C6/1.5 Bb5/.5",
    "Bb5/2 F5/1 G5/1",
    "Ab5/1.5 G5/.5 F5/1 Eb5/1",
    "D5/3 r/1",
    "r/.5 Eb5/.5 G5/.5 Bb5/.5 Eb6/1 C6/1",
    "D6/1.5 Bb5/.5 G5/2",
    "Ab5/1 C6/1 Bb5/1 Ab5/1",
    "F5/2 r/2",
    "G5/1.5 Bb5/.5 Eb6/1 D6/1",
    "C6/2 Ab5/1 F5/1",
    "D6/1.5 C6/.5 Bb5/1 Ab5/1",
    "G5/3 r/1",
    "r/.5 C6/.5 Eb6/.5 G6/.5 F6/1 Eb6/1",
    "D6/1.5 F6/.5 D6/1 Bb5/1",
    "C6/1 Ab5/1 F5/1 Ab5/1",
    "Bb5/2 r/2",
]
TUNE += TUNE[:7] + ["F5/1 Ab5/1 Bb5/2"]
for i, t in enumerate(TUNE):
    L.line(1 + i, 1, t, vel=0.62 if 8 <= i < 16 else 0.58)

D = drums.part
for b in range(1, 25):
    D.bar(b, step=0.25, k="x......xx.x.....", s="....x..g....x..g")
    D.bar(b, step=0.25, h="x.x.x.x.x.x.x.x.", vel=0.5)
for b in (8, 16, 24):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4 and x["pitch"] == 38)]
    D.bar(b, step=0.25, s="............g.o.", vel=0.7)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/solo_c_loop.wav", loop=True)
