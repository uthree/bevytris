"""SOLO B "Window Seat" — the second single-play piece. G major, 124 BPM,
32-bar loop (61.9 s). A soft bossa: nylon guitar, upright bass, rim clave
and a clarinet tune.

A(1-8) -> A'(9-16) -> B(17-24, the tune climbs to its top) -> A(25-32).
"""
from lib import Song

s = Song("solo_b", 124, 32, "latin")
A = ["Imaj7", "Imaj7", "ii7", "V7", "iii7", "VI7", "ii7", "V7"]
s.section(1, 8, "A", "G major", A)
s.section(9, 8, "A2", "G major", A)
s.section(17, 8, "B", "G major", ["IVmaj7", "iv7", "iii7", "VI7", "ii7", "V7", "Imaj7", "ii7 V7"])
s.section(25, 8, "A3", "G major", A)

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.45, damping=0.6, mix=1.0, pre_delay_ms=18)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-4)

HUM = dict(humanize=0.3)
lead = s.track("Lead", "Soft clarinet", gain=-14.5, pan=0.1, perf=HUM, sends=[("Room", -6)])
gtr = s.track("Guitar", "Nylon guitar", gain=-1, pan=-0.25, perf=HUM, sends=[("Room", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=120))])
bass = s.track("Bass", "Upright bass", gain=-3, preset="finger_bass", perf=dict(humanize=0.2))
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-3, perf=HUM, sends=[("Room", -12)])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=200, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=3, ceiling_db=-1.0, release_ms=150))]

# one or two chords per bar
CA = [["Gmaj7"], ["Gmaj7"], ["Am7"], ["D7"], ["Bm7"], ["E7"], ["Am7"], ["D7"]]
CB = [["Cmaj7"], ["Cm7"], ["Bm7"], ["E7"], ["Am7"], ["D7"], ["Gmaj7"], ["Am7", "D7"]]
PLAN = CA + CA + CB + CA
# guitar voicings without the root: the bass has it
GV = {"Gmaj7": "F#3 B3 D4", "Am7": "G3 C4 E4", "D7": "F#3 C4 E4", "Bm7": "A3 D4 F#4",
      "E7": "G#3 D4 F#4", "Cmaj7": "G3 B3 E4", "Cm7": "G3 Bb3 Eb4"}
ROOT = {"Gmaj7": ("G2", "D2"), "Am7": ("A2", "E2"), "D7": ("D2", "A2"), "Bm7": ("B2", "F#2"),
        "E7": ("E2", "B2"), "Cmaj7": ("C2", "G2"), "Cm7": ("C2", "G2")}

# --- guitar: the two-bar bossa figure (1, 2, 3&, 4& | 1&, 3, 4) ----------------------
FIG = [[0, 1, 2.5, 3.5], [0.5, 2, 3]]
for i, chords in enumerate(PLAN):
    bar = 1 + i
    for off in FIG[i % 2]:
        ch = chords[0] if len(chords) == 1 or off < 2 else chords[1]
        gtr.part.chord(bar, 1 + off, 0.45, GV[ch], 0.62 if off in (0, 2) else 0.52)

# --- bass: root on 1, root on 2&, fifth on 3, fifth on 4& ------------------------------
for i, chords in enumerate(PLAN):
    bar = 1 + i
    if len(chords) == 1:
        r, f = ROOT[chords[0]]
        bass.part.line(bar, 1, f"{r}/1.5 {r}/.5 {f}/1.5 {f}/.5", vel=0.72)
    else:
        (r1, _), (r2, _) = ROOT[chords[0]], ROOT[chords[1]]
        bass.part.line(bar, 1, f"{r1}/1.5 {r1}/.5 {r2}/1.5 {r2}/.5", vel=0.72)

# --- clarinet (hand-written tune) --------------------------------------------------------
L = lead.part
A1 = [
    "B4/1.5 A4/.5 B4/1 D5/1",
    "F#5/3 r/1",
    "r/.5 E5/.5 G5/.5 E5/.5 C5/1 B4/1",
    "C5/1.5 A4/.5 F#4/2",
    "D5/1.5 E5/.5 D5/1 F#5/1",
    "G#5/3 r/1",
    "r/.5 G5/.5 E5/.5 C5/.5 B4/1 A4/1",
    "F#4/2 A4/1 C5/1",
]
A2 = [
    "B4/1.5 A4/.5 B4/1 E5/1",
    "D5/3 r/1",
    "r/.5 E5/.5 G5/.5 A5/.5 G5/1 E5/1",
    "F#5/1.5 E5/.5 C5/2",
    "D5/1 F#5/1 A5/1.5 G5/.5",
    "G#5/1.5 F#5/.5 E5/1 D5/1",
    "C5/1.5 B4/.5 A4/1 C5/1",
    "B4/3 r/1",
]
B = [
    "E5/.5 G5/.5 B5/2.5 r/.5",
    "Bb5/1.5 G5/.5 Eb5/2",
    "D5/.5 F#5/.5 A5/2 F#5/1",
    "G#5/1.5 B5/.5 D6/2",
    "C6/1.5 B5/.5 A5/1 G5/1",
    "F#5/1.5 E5/.5 D5/1 C5/1",
    "B4/3 D5/1",
    "C5/2 A4/1 r/1",
]
A3 = A1[:7] + ["F#4/1.5 A4/.5 C5/2"]
for start, phrase, vel in ((1, A1, 0.62), (9, A2, 0.64), (17, B, 0.7), (25, A3, 0.62)):
    for i, t in enumerate(phrase):
        L.line(start + i, 1, t, vel=vel)

# --- drums: rim clave, soft hats, a kick that sits with the bass -------------------------
D = drums.part
for b in range(1, 33):
    D.bar(b, h="oxoxoxox", vel=0.45)
    D.bar(b, k="x..xx..x", vel=0.5)
    D.bar(b, rim="x..x..x." if b % 2 else "..x..x..", vel=0.7)
for b in (16, 24):
    D.bar(b, step=0.25, s="............g.o.", vel=0.6)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/solo_b_loop.wav", loop=True)
