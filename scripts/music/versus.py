"""VERSUS — battle theme. E minor, 168 BPM, 36-bar loop (~51 s).

Riff(1-4) -> Verse(5-12) -> Pre(13-16) -> Chorus(17-24) -> Chorus 2(25-32)
-> Break(33-36, riff over a V turnaround back into bar 1).
"""
from lib import Song, P

s = Song("versus", 168, 36, "rock")
s.section(1, 4, "Riff", "E minor", ["i", "i", "bVI bVII", "i"])
s.section(5, 8, "Verse", "E minor", ["i", "bVI", "bVII", "v", "i", "bVI", "iv", "V"])
s.section(13, 4, "Pre-chorus", "E minor", ["iv", "bVI", "bVII", "V"])
s.section(17, 8, "Chorus", "E minor", ["bVI", "bVII", "v", "i", "iv", "bVII", "bIII", "V"])
s.section(25, 8, "Chorus 2", "E minor", ["bVI", "bVII", "v", "i", "bVI", "bVII", "V", "i"])
s.section(33, 4, "Break", "E minor", ["i", "bVI", "bVII", "V"])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.42, damping=0.55, mix=1.0, pre_delay_ms=12))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=5, feedback=0.28, damping_hz=5000, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-8)

amp = ("auris.fx.guitar_amp", dict(drive_db=22, cabinet=2, bass_db=1, mid_db=-1, treble_db=1, output_db=-8))
hp_gtr = ("auris.fx.eq", dict(hp_enabled=1, hp_freq=100))
gl = s.track("Guitar L", "Electric Guitar", fx=[amp, hp_gtr], gain=-11, pan=-0.7, preset="rock_rhythm_guitar", sends=[("Room", -14)])
gr = s.track("Guitar R", "Electric Guitar", fx=[amp, hp_gtr], gain=-11, pan=0.7, preset="rock_rhythm_guitar", sends=[("Room", -14)])
bass = s.track("Bass", "Pick bass", gain=2, preset="finger_bass", fx=[("auris.fx.tube", dict(drive_db=6, output_db=-3))])
lead = s.track("Lead", "Synth Lead", gain=0, pan=0.05, sends=[("Echo", -6), ("Room", -10)],
               fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=180))])
dbl = s.track("Lead Double", "SuperSaw", gain=-9, sends=[("Room", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=220))])
arp = s.track("Arp", "Synth Pluck", gain=-8, pan=-0.25, preset="synth_bass_tight", sends=[("Echo", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))])
pad = s.track("Pad", "Synth Pad", gain=-11, sends=[("Room", -8)], fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=200))])
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-4, sends=[("Room", -12)],
                fx=[("auris.fx.eq", dict(hs_enabled=1, hs_freq=5000, hs_gain=-5)),
                    ("auris.fx.compressor", dict(threshold_db=-16, ratio=3.5, attack_ms=15, release_ms=120, makeup_db=2))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-12, ratio=2, attack_ms=20, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=0, ceiling_db=-1.0, release_ms=80))]

# --- power chords -----------------------------------------------------------
ROOT = {"E": "E2", "F#": "F#2", "G": "G2", "A": "A2", "B": "B2", "C": "C3", "D": "D3"}


def pc(r):
    lo = P(ROOT[r])
    return [lo, lo + 7, lo + 12]


def riff(part, bar, cells, octave=0, vel=0.85, power=True):
    """cells: 8 eighth-note slots of root names or '.'."""
    for i, r in enumerate(cells.split()):
        if r == ".":
            continue
        beat = 1 + i * 0.5
        notes = pc(r) if power else [P(ROOT[r]) - 12]
        for p in notes:
            part.n(bar, beat, 0.45, p + 12 * octave, vel if i % 2 == 0 else vel * 0.88)


RIFF = ["E E . E G . A B", "E E . E D . D B", "C C . C D D . D", "E E . E G F# E D"]
BREAK = ["E E . E G . A B", "C C . C E . G C", "D D . D F# . A D", "B B . B B A B D"]
# E and D are not in ROOT as upper notes; map extra names for the riff
ROOT.update({"F#": "F#2"})

for g in (gl, gr):
    for i, cells in enumerate(RIFF):
        riff(g.part, 1 + i, cells)
    for i, cells in enumerate(BREAK):
        riff(g.part, 33 + i, cells)

# verse / pre / chorus: driving power-chord eighths (palm muted in the verse by velocity)
VERSE = ["E", "C", "D", "B", "E", "C", "A", "B"]
PRE = ["A", "C", "D", "B"]
CHO1 = ["C", "D", "B", "E", "A", "D", "G", "B"]
CHO2 = ["C", "D", "B", "E", "C", "D", "B", "E"]
for g, lean in ((gl, 0.0), (gr, 0.03)):
    for i, r in enumerate(VERSE):
        riff(g.part, 5 + i, " ".join([r] * 8), vel=0.62)
    for i, r in enumerate(PRE):
        riff(g.part, 13 + i, " ".join([r] * 8), vel=0.7 + 0.05 * i)
    for i, r in enumerate(CHO1 + CHO2):
        bar = 17 + i
        # chorus: struck chord held for a beat and a half, then driving eighths
        for p in pc(r):
            g.part.n(bar, 1, 1.4, p, 0.95)
        for k in range(3, 8):
            for p in pc(r):
                g.part.n(bar, 1 + k * 0.5, 0.45, p, 0.85 if k % 2 == 0 else 0.75)

# --- bass ---------------------------------------------------------------------
B = {"E": "E1", "F#": "F#1", "G": "G1", "A": "A1", "B": "B1", "C": "C2", "D": "D2"}
for i, cells in enumerate(RIFF):
    for k, r in enumerate(cells.split()):
        if r != ".":
            bass.part.n(1 + i, 1 + k * 0.5, 0.45, B[r], 0.9 if k % 2 == 0 else 0.8)
for i, cells in enumerate(BREAK):
    for k, r in enumerate(cells.split()):
        if r != ".":
            bass.part.n(33 + i, 1 + k * 0.5, 0.45, B[r], 0.9 if k % 2 == 0 else 0.8)
for i, r in enumerate(VERSE + PRE):
    bar = 5 + i
    for k in range(8):
        bass.part.n(bar, 1 + k * 0.5, 0.45, B[r], 0.85 if k % 2 == 0 else 0.7)
for i, r in enumerate(CHO1 + CHO2):
    bar = 17 + i
    root = P(B[r])
    # octave-jumping eighths that lock with the kick on 1 and the and-of-2
    pat = [root, root, root + 12, root, root, root + 12, root, root + 7]
    for k, p in enumerate(pat):
        bass.part.n(bar, 1 + k * 0.5, 0.45, p, 0.9 if k in (0, 3, 4) else 0.72)
# into the chorus: a walk up on the V
bass.part.notes = [x for x in bass.part.notes if not (x["bar"] == 16 and x["beat"] >= 3)]
bass.part.line(16, 3, "B1/.5 C#2/.5 D#2/.5 F#2/.5", vel=0.88)

# --- lead (hand-written melody) ---------------------------------------------
L = lead.part
# verse
L.line(5, 1, "r/.5 B4/.5 B4/.5 A4/.5 B4/1 D5/.5 B4/.5")
L.line(6, 1, "G4/1.5 E4/.5 E4/1 r/1")
L.line(7, 1, "r/.5 A4/.5 A4/.5 G4/.5 A4/1 D5/.5 A4/.5")
L.line(8, 1, "F#4/1.5 D4/.5 D4/1 r/1")
L.line(9, 1, "r/.5 B4/.5 B4/.5 A4/.5 B4/1 E5/.5 D5/.5")
L.line(10, 1, "E5/1 D5/.5 C5/.5 B4/1 G4/1")
L.line(11, 1, "A4/.5 B4/.5 C5/.5 B4/.5 A4/1 G4/.5 A4/.5")
L.line(12, 1, "B4/2 r/.5 F#4/.5 A4/.5 D#5/.5")
# pre-chorus: longer values, climbing
L.line(13, 1, "E5/1.5 D5/.5 C5/1 A4/1", vel=0.8)
L.line(14, 1, "G5/1.5 E5/.5 D5/1 C5/1", vel=0.8)
L.line(15, 1, "F#5/1.5 E5/.5 D5/1 A4/.5 B4/.5", vel=0.82)
L.line(16, 1, "D#5/1 F#5/1 B5/2", vel=0.88)
# chorus: the hook leaps a sixth and sequences up a step
HOOK = [
    "E5/.5 G5/.5 C6/1.5 B5/.5 G5/1",
    "F#5/.5 A5/.5 D6/1.5 C6/.5 A5/1",
    "B5/1.5 A5/.5 F#5/1 D5/1",
]
for i, t in enumerate(HOOK):
    L.line(17 + i, 1, t, vel=0.92)
L.line(20, 1, "E5/2.5 r/.5 E5/.5 F#5/.5", vel=0.88)
L.line(21, 1, "G5/.5 A5/.5 C6/1.5 B5/.5 A5/1", vel=0.92)
L.line(22, 1, "F#5/.5 G5/.5 A5/1 D6/1 C6/1", vel=0.92)
L.line(23, 1, "B5/1 D6/.5 E6/1.5 D6/1", vel=0.96)
L.line(24, 1, "D#6/2 B5/1 F#5/1", vel=0.92)
for i, t in enumerate(HOOK):
    L.line(25 + i, 1, t, vel=0.94)
L.line(28, 1, "E5/2 G5/.5 F#5/.5 E5/.5 D5/.5", vel=0.88)
L.line(29, 1, HOOK[0], vel=0.95)
L.line(30, 1, "F#5/.5 A5/.5 D6/1 E6/1 D6/1", vel=0.95)
L.line(31, 1, "D#6/1.5 B5/.5 A5/1 F#5/1", vel=0.95)
L.line(32, 1, "G5/1 B5/1 E6/2", vel=0.98)
# break: long answering notes over the riff
L.line(33, 1, "B5/3 A5/.5 G5/.5", vel=0.8)
L.line(34, 1, "E5/2 G5/2", vel=0.78)
L.line(35, 1, "F#5/2 A5/2", vel=0.82)
L.line(36, 1, "B5/2.5 r/1.5", vel=0.85)
# the supersaw doubles the chorus an octave down
for x in L.notes:
    if 17 <= x["bar"] <= 32:
        dbl.part.n(x["bar"], x["beat"], x["length_beats"], x["pitch"] - 12, x["velocity"] * 0.9)

# --- arpeggio in the verse (sixteenths broken chord, electronic drive) --------
ARP = {"E": "E4 G4 B4 E5", "C": "C4 E4 G4 C5", "D": "D4 F#4 A4 D5", "B": "B3 D4 F#4 B4",
       "A": "A3 C4 E4 A4", "G": "G3 B3 D4 G4"}
ORDER = [0, 1, 2, 3, 2, 1, 2, 3]
for i, r in enumerate(VERSE + PRE):
    notes = ARP[r].split()
    for k in range(16):
        arp.part.n(5 + i, 1 + k * 0.25, 0.22, notes[ORDER[k % 8]], 0.7 if k % 4 == 0 else 0.5)

# --- pad holds the pre-chorus and chorus harmony ----------------------------
PADV = {"A": "A3 C4 E4", "C": "G3 C4 E4", "D": "A3 D4 F#4", "B": "B3 D#4 F#4", "E": "B3 E4 G4", "G": "B3 D4 G4"}
for i, r in enumerate(PRE + CHO1 + CHO2):
    bar = 13 + i
    # bars 19 and 27 are the minor v inside the chorus
    pad.part.chord(bar, 1, 4, "B3 D4 F#4" if bar in (19, 27) else PADV[r], 0.55)

# --- drums --------------------------------------------------------------------
# Cymbals stay under the band: one crash per section start, hats and ride
# played softer than the kick and snare, and no ride run of eighths.
D = drums.part


def crash(bar, vel=0.55):
    D.n(bar, 1, 1, 49, vel)


def rock(bar, k="x...x.x.", sn="..x...x.", h="xoxoxoxo"):
    D.bar(bar, k=k, s=sn)
    D.bar(bar, h=h, vel=0.6)


for b in range(1, 5):
    rock(b, k="x..xx.x.")
crash(1)
for b in range(5, 13):
    rock(b, k="x...x.xx" if b % 2 == 0 else "x...x.x.", h="xgogxgog")
for b in range(13, 15):
    rock(b, k="x...x...")
D.bar(15, k="x.x.x.x.", s="..x.x.xx")
D.bar(15, h="x.x.x.x.", vel=0.6)
D.bar(16, step=0.25, s="oooooooo xxxxXXXX", k="x...x...x...x...")
for b in range(17, 25):
    # the chorus keeps time on the ride, in quarters and softly
    D.bar(b, k="x..xx.x.", s="..x...x.")
    D.bar(b, r="x.o.x.o.", vel=0.5)
crash(17)
crash(21, 0.45)
for b in range(25, 33):
    # two-beat drive: kick on every beat, snare on every offbeat
    D.bar(b, k="x.x.x.x.", s=".x.x.x.x" if b % 2 else ".o.x.o.x")
    D.bar(b, h="x.x.x.x.", vel=0.5)
crash(25)
crash(29, 0.45)
for b in range(33, 36):
    rock(b, k="x..xx.x.")
crash(33, 0.5)
# turnaround fill back into bar 1
D.bar(36, step=0.25, k="x.......x.......", s="x.g.x.g.", t1="........xx......", t2="..........xx....",
      t3="............xxXX")
# small fills at section ends
for b in (4, 12, 24, 32):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4)]
    D.bar(b, step=0.25, s="............xxXx" if b != 32 else "............XXXX")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    print(path)
    render(path, f"{out}/versus_loop.wav", loop=True)
