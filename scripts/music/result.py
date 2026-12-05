"""RESULT — the result screen. Bb major, 120 BPM.
Bars 1-2 are a one-time brass fanfare; bars 3-10 are the loop (16 s), a
relaxed, bright groove with a glockenspiel tune.
"""
from lib import Song

s = Song("result", 120, 10, "orchestral", loop=(3, 8))
s.section(1, 2, "Fanfare", "Bb major", ["I", "IV V"])
s.section(3, 8, "Loop", "Bb major", ["Imaj7", "vi7", "IVmaj7", "V", "Imaj7", "iii7 VI7", "ii7", "V7"])

s.ret("Plate", [("auris.fx.plate", dict(decay=2.0, damping=0.5, mix=1.0, predelay=15)),
                ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-5)

tpt = s.track("Trumpet", "Trumpet", gain=0, sends=[("Plate", -6)])
bones = s.track("Brass", "French horn", gain=-2, pan=-0.2, sends=[("Plate", -6)])
timp = s.track("Timpani", "Timpani", gain=-3, sends=[("Plate", -10)])
glock = s.track("Glock", "Glockenspiel", gain=-1, pan=0.15, perf=dict(humanize=0.2), sends=[("Plate", -4)])
keys = s.track("Keys", "Grand piano", gain=-2, pan=-0.15, preset="piano_pop_comp", sends=[("Plate", -12)])
bass = s.track("Bass", "Finger bass", gain=-5, preset="finger_bass")
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-7, sends=[("Plate", -16)])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-14, ratio=1.8, attack_ms=25, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=5, ceiling_db=-1.0, release_ms=120))]

# --- fanfare --------------------------------------------------------------------
tpt.part.line(1, 1, "Bb4/1_3 D5/1_3 F5/1_3 Bb5/1.5 A5/.5 Bb5/1", vel=0.85)
tpt.part.line(2, 1, "G5/1 Bb5/1 A5/1 C6/1", vel=0.88)
bones.part.chord(1, 1, 4, "F3 Bb3 D4", 0.7)
bones.part.chord(2, 1, 2, "G3 Bb3 Eb4", 0.72)
bones.part.chord(2, 3, 2, "A3 C4 F4", 0.76)
timp.part.n(1, 1, 2, "Bb2", 0.85)
timp.part.n(2, 3, 1, "F2", 0.8)
timp.part.n(2, 4, 1, "F2", 0.85)
drums.part.bar(1, c="x.......", k="x.......")
drums.part.bar(2, step=0.25, s="........x.x.xxxx", k="x.......x.......")

# --- loop -------------------------------------------------------------------------
CH = [[("Bbmaj7", 4)], [("Gm7", 4)], [("Ebmaj7", 4)], [("F", 4)], [("Bbmaj7", 4)],
      [("Dm7", 2), ("G7", 2)], [("Cm7", 4)], [("F7", 4)]]
KEYS = {"Bbmaj7": "A3 D4 F4", "Gm7": "Bb3 D4 F4", "Ebmaj7": "G3 Bb3 D4", "F": "A3 C4 F4",
        "Dm7": "A3 C4 F4", "G7": "B3 D4 F4", "Cm7": "Bb3 Eb4 G4", "F7": "A3 Eb4 F4"}
ROOT = {"Bbmaj7": "Bb1", "Gm7": "G1", "Ebmaj7": "Eb2", "F": "F1", "Dm7": "D2", "G7": "G1", "Cm7": "C2", "F7": "F1"}
for i, chords in enumerate(CH):
    bar = 3 + i
    beat = 1
    for name, beats in chords:
        for off in range(0, beats, 2):
            keys.part.chord(bar, beat + off, 1.0, KEYS[name], 0.55)
            keys.part.chord(bar, beat + off + 1.5, 0.5, KEYS[name], 0.45)
        r = ROOT[name]
        if beats == 4:
            bass.part.line(bar, beat, f"{r}/1.5 {r}/.5 {r}/1 {r}/1", vel=0.75)
        else:
            bass.part.line(bar, beat, f"{r}/1.5 {r}/.5", vel=0.75)
        beat += beats
# a fifth on beat four keeps the bass from sitting on one note
for x in bass.part.notes:
    if x["beat"] == 4.0:
        x["pitch"] += 7
bones.part.chord(7, 1, 4, "F3 A3 D4", 0.45)
bones.part.chord(8, 1, 2, "F3 A3 C4", 0.45)
bones.part.chord(8, 3, 2, "F3 B3 D4", 0.45)
bones.part.chord(9, 1, 4, "G3 Bb3 Eb4", 0.48)
bones.part.chord(10, 1, 4, "A3 C4 Eb4", 0.5)

G = glock.part
G.line(3, 1, "D5/1 F5/1 A5/1.5 F5/.5", vel=0.7)
G.line(4, 1, "G5/1.5 F5/.5 D5/2", vel=0.66)
G.line(5, 1, "r/.5 Eb5/.5 G5/.5 Bb5/.5 D6/1.5 C6/.5", vel=0.7)
G.line(6, 1, "C6/2 A5/1 F5/1", vel=0.66)
G.line(7, 1, "D6/1 C6/.5 Bb5/.5 A5/1 F5/1", vel=0.7)
G.line(8, 1, "F5/1 A5/1 B5/1 D6/1", vel=0.68)
G.line(9, 1, "Eb6/1.5 D6/.5 C6/1 G5/1", vel=0.72)
G.line(10, 1, "A5/1 C6/1 Eb6/1 C6/1", vel=0.68)

for bar in range(3, 11):
    drums.part.bar(bar, k="x...x.x.", s="..x...x.", h="xoxoxoxo")
drums.part.notes = [x for x in drums.part.notes if not (x["bar"] == 10 and x["beat"] >= 4)]
drums.part.bar(10, step=0.25, s="............xgxx")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/result_loop.wav", loop=True)
    render(path, f"{out}/result_full.wav")
