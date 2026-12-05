"""RESULT B "Encore" — the second result piece. F major, 132 BPM, swung.
Bars 1-2 are a one-time trumpet-and-trombone fanfare; bars 3-10 are the
loop (14.5 s): a small jazz combo with a vibraphone tune, comping piano,
a walking bass and a ride cymbal.
"""
from lib import Song

s = Song("result_b", 132, 10, "jazz", loop=(3, 8))
s.section(1, 2, "Fanfare", "F major", ["I", "IV V7"])
s.section(3, 8, "Loop", "F major", ["Imaj7", "VI7", "ii7", "V7", "iii7 VI7", "ii7 V7", "Imaj7", "ii7 V7"])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.4, damping=0.55, mix=1.0, pre_delay_ms=15)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-5)

SW = dict(swing_percent=62, swing_grid="eighth")
tpt = s.track("Trumpet", "Trumpet", gain=-2, perf=dict(SW, humanize=0.2), sends=[("Room", -6)])
bone = s.track("Brass", "Trombone", gain=-4, pan=-0.2, perf=dict(SW, humanize=0.2), sends=[("Room", -6)])
vibes = s.track("Vibes", "Vibraphone", gain=0, pan=0.15, perf=dict(SW, humanize=0.3), sends=[("Room", -6)])
keys = s.track("Keys", "Grand piano", gain=1, pan=-0.15, perf=dict(SW, humanize=0.3), sends=[("Room", -12)])
bass = s.track("Bass", "Upright bass", gain=-2, preset="finger_bass", perf=dict(SW, humanize=0.2))
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-8, perf=dict(SW, humanize=0.3), sends=[("Room", -14)])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-14, ratio=1.8, attack_ms=25, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=3, ceiling_db=-1.0, release_ms=120))]

# --- fanfare ----------------------------------------------------------------------------
tpt.part.line(1, 1, "C5/.5 F5/.5 A5/.5 C6/1.5 A5/.5 C6/.5", vel=0.85)
tpt.part.line(2, 1, "Bb5/.5 A5/.5 G5/.5 F5/.5 E5/.5 G5/.5 C6/1", vel=0.88)
bone.part.chord(1, 1, 4, "F3 A3 C4", 0.72)
bone.part.chord(2, 1, 2, "F3 Bb3 D4", 0.72)
bone.part.chord(2, 3, 2, "E3 G3 Bb3", 0.76)
bass.part.line(1, 1, "F2/1 r/3", vel=0.85)
bass.part.line(2, 1, "Bb1/2 C2/2", vel=0.8)
drums.part.bar(1, c="x.......", k="x.......")
drums.part.bar(2, step=0.25, s="........x.x.xxxx", k="x.......x.......")

# --- loop: chords --------------------------------------------------------------------------
CH = [[("Fmaj7", 4)], [("D7", 4)], [("Gm7", 4)], [("C7", 4)],
      [("Am7", 2), ("D7", 2)], [("Gm7", 2), ("C7", 2)], [("Fmaj7", 4)], [("Gm7", 2), ("C7", 2)]]
KEYS = {"Fmaj7": "A3 C4 E4", "D7": "F#3 C4 E4", "Gm7": "F3 Bb3 D4", "C7": "E3 Bb3 D4", "Am7": "G3 C4 E4"}
for i, chords in enumerate(CH):
    bar = 3 + i
    beat = 1
    for name, beats in chords:
        # Charleston comping: on the beat, then the and of the next
        keys.part.chord(bar, beat, 0.75, KEYS[name], 0.55)
        keys.part.chord(bar, beat + 1.5, 0.5, KEYS[name], 0.48)
        beat += beats

# --- walking bass ----------------------------------------------------------------------------
WALK = [
    "F2 A2 C3 E3", "D2 F#2 A2 C3", "G2 F2 D2 Bb1", "C2 E2 G2 Bb2",
    "A2 C3 D3 F#2", "G2 Bb2 C3 E2", "F2 A2 C3 A2", "G2 D2 C2 E2",
]
for i, w in enumerate(WALK):
    bass.part.line(3 + i, 1, " ".join(f"{p}/1" for p in w.split()), vel=0.75, gate=0.9)

# --- vibraphone (hand-written tune) ----------------------------------------------------------
TUNE = [
    "r/.5 C5/.5 F5/.5 A5/.5 C6/1 A5/1",
    "F#5/1.5 E5/.5 D5/1 C5/1",
    "Bb4/.5 D5/.5 F5/.5 A5/.5 G5/1 F5/1",
    "E5/1.5 D5/.5 C5/1 Bb4/1",
    "A4/.5 C5/.5 E5/.5 G5/.5 F#5/1 A5/1",
    "Bb5/1 A5/.5 G5/.5 E5/1 C5/1",
    "A5/1.5 C6/.5 E6/1 C6/1",
    "D6/1 Bb5/1 G5/.5 E5/.5 C5/1",
]
for i, t in enumerate(TUNE):
    vibes.part.line(3 + i, 1, t, vel=0.7)
# the trombone pads the last two bars of the loop
bone.part.chord(9, 1, 4, "F3 A3 E4", 0.45)
bone.part.chord(10, 1, 2, "F3 Bb3 D4", 0.45)
bone.part.chord(10, 3, 2, "E3 Bb3 D4", 0.48)

# --- drums: ride, hi-hat foot on 2 and 4, a feathered kick ----------------------------------
D = drums.part
for b in range(3, 11):
    D.bar(b, r="x.xxx.xx", ph="..x...x.", vel=0.7)
    D.bar(b, k="x...x...", vel=0.35)
D.bar(6, s=".......g", vel=0.6)
D.bar(10, step=0.25, s="............g.x.", vel=0.7)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/result_b_loop.wav", loop=True)
