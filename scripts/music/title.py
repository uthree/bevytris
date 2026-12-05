"""TITLE — menus and the title screen. D major, 104 BPM, 16-bar loop (~37 s).
Light city-pop: sevenths throughout, a flute melody that lands on the
extensions, cutting guitar and a melodic bass.

A (1-8)  IVmaj7 iii7 | ii7 V7 | Imaj7 ...
B (9-16) a III7 into vi, a I7 into IV, the borrowed iv7, and ii-V back to bar 1
"""
from lib import Song

s = Song("title", 104, 16, "city_pop")
s.section(1, 8, "A", "D major", ["IVmaj7", "iii7", "ii7 V7", "Imaj7", "IVmaj7", "iii7 VI7", "ii7 V7", "Imaj7"])
s.section(9, 8, "B", "D major", ["IVmaj7", "III7", "vi7", "I7", "IVmaj7", "iv7", "iii7 VI7", "ii7 V7"])

s.ret("Plate", [("auris.fx.plate", dict(decay=2.2, damping=0.5, mix=1.0, predelay=20)),
                ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-6)
s.ret("Echo", [("auris.fx.delay", dict(sync=6, feedback=0.3, damping_hz=5000, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=400))], gain=-10)

flute = s.track("Flute", "Flute", gain=0, pan=0.05, perf=dict(humanize=0.25),
                sends=[("Plate", -6), ("Echo", -8)])
keys = s.track("Keys", "Grand piano", gain=1, pan=-0.2, preset="piano_pop_comp", sends=[("Plate", -12)],
               fx=[("auris.fx.chorus", dict(rate_hz=0.6, depth_ms=2, mix=0.25)),
                   ("auris.fx.eq", dict(hp_enabled=1, hp_freq=110))])
gtr = s.track("Guitar", "Clean electric guitar", gain=2, pan=0.45, preset="funk_cutting_guitar",
              sends=[("Plate", -14)],
              fx=[("auris.fx.guitar_amp", dict(drive_db=3, cabinet=1, treble_db=2, output_db=-6)),
                  ("auris.fx.chorus", dict(rate_hz=0.9, depth_ms=2.5, mix=0.4)),
                  ("auris.fx.eq", dict(hp_enabled=1, hp_freq=150))])
bass = s.track("Bass", "Finger bass", gain=-4, preset="funk_bass",
               fx=[("auris.fx.compressor", dict(threshold_db=-20, ratio=3, attack_ms=12, release_ms=100, makeup_db=3))])
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-7, sends=[("Plate", -16)])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-14, ratio=1.8, attack_ms=25, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=4, ceiling_db=-1.0, release_ms=120))]

# chords: (name, beats) per bar
BARS = [[("Gmaj7", 4)], [("F#m7", 4)], [("Em7", 2), ("A7", 2)], [("Dmaj7", 4)],
        [("Gmaj7", 4)], [("F#m7", 2), ("B7", 2)], [("Em7", 2), ("A7", 2)], [("Dmaj7", 4)],
        [("Gmaj7", 4)], [("F#7", 4)], [("Bm7", 4)], [("D7", 4)],
        [("Gmaj7", 4)], [("Gm7", 4)], [("F#m7", 2), ("B7", 2)], [("Em7", 2), ("A7", 2)]]
KEYS = {"Gmaj7": "F#3 A3 B3 D4", "F#m7": "E3 A3 C#4 F#4", "Em7": "D3 G3 B3 E4", "A7": "C#3 G3 B3 E4",
        "Dmaj7": "C#3 E3 F#3 A3", "B7": "D#3 A3 C#4 F#4", "F#7": "E3 A#3 C#4 F#4", "Bm7": "D3 F#3 A3 C#4",
        "D7": "C3 F#3 A3 D4", "Gm7": "F3 Bb3 D4 G4"}
GTR = {"Gmaj7": "B3 D4 F#4", "F#m7": "A3 C#4 E4", "Em7": "G3 B3 D4", "A7": "G3 C#4 E4", "Dmaj7": "A3 C#4 F#4",
       "B7": "A3 D#4 F#4", "F#7": "A#3 C#4 E4", "Bm7": "A3 D4 F#4", "D7": "A3 C4 F#4", "Gm7": "Bb3 D4 F4"}
ROOT = {"Gmaj7": "G1", "F#m7": "F#1", "Em7": "E1", "A7": "A1", "Dmaj7": "D2", "B7": "B1", "F#7": "F#1",
        "Bm7": "B1", "D7": "D2", "Gm7": "G1"}

for i, chords in enumerate(BARS):
    bar = 1 + i
    beat = 1
    for name, beats in chords:
        for off in range(0, beats, 2):
            keys.part.chord(bar, beat + off, 0.75, KEYS[name], 0.55)
            keys.part.chord(bar, beat + off + 1.5, 0.5, KEYS[name], 0.45)
            for o in (0.5, 1.5):
                gtr.part.chord(bar, beat + off + o, 0.25, GTR[name], 0.6 if o == 0.5 else 0.5)
        root = ROOT[name]
        if beats == 4:
            bass.part.line(bar, beat, f"{root}/.75 r/.25 {root}/.5 {root}/.5 r/.5 {root}/.25 r/.25 {root}/.5 {root}/.5",
                           vel=0.78)
        else:
            bass.part.line(bar, beat, f"{root}/.75 r/.25 {root}/.5 {root}/.5", vel=0.78)
        beat += beats
# octave pops inside the bass line on beat 2 of each four-beat chord
for x in bass.part.notes:
    if x["beat"] == 2.0:
        x["pitch"] += 12
        x["velocity"] = 0.7
    if x["beat"] == 4.5:
        x["pitch"] += 7

F = flute.part
F.line(1, 1, "r/1 F#5/.5 A5/1 F#5/.5 E5/.5 D5/.5", vel=0.7)
F.line(2, 1, "E5/1.5 C#5/.5 r/2", vel=0.65)
F.line(3, 1, "r/.5 B4/.5 D5/.5 E5/.5 G5/1 F#5/.5 E5/.5", vel=0.68)
F.line(4, 1, "F#5/1.5 E5/.5 C#5/2", vel=0.66)
F.line(5, 1, "r/1 F#5/.5 A5/1 B5/.5 A5/.5 F#5/.5", vel=0.7)
F.line(6, 1, "A5/1.5 E5/.5 D#5/1 F#5/1", vel=0.68)
F.line(7, 1, "G5/1 F#5/.5 E5/.5 C#5/1 E5/1", vel=0.68)
F.line(8, 1, "D5/3 r/1", vel=0.64)
F.line(9, 1, "r/.5 D5/.5 F#5/.5 A5/.5 B5/1 A5/1", vel=0.72)
F.line(10, 1, "A#5/1.5 F#5/.5 E5/1 C#5/1", vel=0.7)
F.line(11, 1, "D5/1 F#5/1 A5/1 C#6/1", vel=0.74)
F.line(12, 1, "D6/1.5 C6/.5 A5/1 F#5/1", vel=0.76)
F.line(13, 1, "B5/2 A5/.5 F#5/.5 D5/1", vel=0.72)
F.line(14, 1, "Bb5/1.5 A5/.5 G5/1 F5/1", vel=0.7)
F.line(15, 1, "A5/1 E5/1 D#5/1 F#5/1", vel=0.7)
F.line(16, 1, "E5/1.5 D5/.5 C#5/1 r/1", vel=0.66)

D = drums.part
for bar in range(1, 17):
    D.bar(bar, step=0.25, k="x.....x...x.....", s="....x..g....x...", h="xoxoxoxoxoxoxoxo",
          c="x..............." if bar in (1, 9) else "................")
    if bar in (8, 16):
        D.notes = [x for x in D.notes if not (x["bar"] == bar and x["beat"] >= 4)]
        D.bar(bar, step=0.25, s="............xgxx", h="............x...")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/title_loop.wav", loop=True)
