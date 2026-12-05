"""ZEN B "Paper Lanterns" — the second zen piece. A major, 60 BPM, 32-bar
loop (128 s). Ambient, no pulse: soft strings, cello roots, a harp that
answers itself in the first half, and a whistle tune in the second.

Drift(1-16, harp) -> Glow(17-32, whistle over the harp's rolled chords).
"""
from lib import Song

s = Song("zen_b", 60, 32, "ambient")
# one chord per two bars
FIRST = ["Amaj9", "F#m9", "Dmaj9", "E9", "Amaj9", "C#m7", "Dmaj9", "E9"]
SECOND = ["Dmaj9", "C#m7", "Bm9", "E9", "Dmaj9", "C#m7", "Bm9", "E9"]
RN = {"Amaj9": "Imaj7", "F#m9": "vi7", "Dmaj9": "IVmaj7", "E9": "V7", "C#m7": "iii7", "Bm9": "ii7"}


def pairs(plan):
    return [RN[c] for c in plan for _ in range(2)]


s.section(1, 16, "Drift", "A major", pairs(FIRST))
s.section(17, 16, "Glow", "A major", pairs(SECOND))

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.9, damping=0.55, mix=1.0, pre_delay_ms=35)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=200))], gain=-3)
s.ret("Tape", [("auris.fx.tape", dict(time=750, feedback=0.5, wow=0.35, flutter=0.2, age=0.4, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=350, lp_enabled=1, lp_freq=5000))], gain=-8)

HUM = dict(humanize=0.35)
lead = s.track("Lead", "Soft whistle", gain=-2, pan=0.1, perf=HUM, sends=[("Hall", -3), ("Tape", -6)])
harp = s.track("Harp", "Concert harp", gain=0, pan=-0.2, perf=HUM, sends=[("Hall", -4), ("Tape", -8)])
strings = s.track("Strings", "Sul tasto", gain=-11, sends=[("Hall", -5)],
                  fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=150))])
cello = s.track("Bass", "Cello", gain=-3, sends=[("Hall", -8)])
s.master_fx = [("auris.fx.limiter", dict(input_db=5, ceiling_db=-1.0, release_ms=300))]

PAD = {"Amaj9": "C#4 E4 G#4 B4", "F#m9": "A3 C#4 E4 G#4", "Dmaj9": "F#3 A3 C#4 E4",
       "E9": "G#3 B3 D4 F#4", "C#m7": "G#3 B3 C#4 E4", "Bm9": "A3 D4 F#4 B4"}
ROOT = {"Amaj9": "A2", "F#m9": "F#2", "Dmaj9": "D2", "E9": "E2", "C#m7": "C#3", "Bm9": "B2"}
for i, ch in enumerate(FIRST + SECOND):
    bar = 1 + 2 * i
    strings.part.chord(bar, 1, 8, PAD[ch], 0.4 if bar < 17 else 0.5)
    cello.part.n(bar, 1, 8, ROOT[ch], 0.45)

# --- harp: one figure per chord in the first half --------------------------------------
H = harp.part
FIG = [
    "A4/.5 C#5/.5 E5/.5 B5/2.5",
    "F#4/.5 A4/.5 C#5/.5 G#5/2.5",
    "D4/.5 F#4/.5 A4/.5 E5/1 C#5/1.5",
    "E4/.5 G#4/.5 B4/.5 F#5/2.5",
    "A4/.5 E5/.5 G#5/.5 C#6/2.5",
    "C#5/.5 E5/.5 G#5/.5 B5/1 G#5/1.5",
    "D5/.5 F#5/.5 A5/.5 C#6/2.5",
    "B4/.5 D5/.5 F#5/.5 G#5/1 B5/1.5",
]
for i, t in enumerate(FIG):
    # the second bar of each pair stays open, for the reverb
    H.line(1 + 2 * i, 1, t, vel=0.5)
# second half: a slow rolled chord under the whistle
ROLL = {"Dmaj9": "D3 A3 F#4", "C#m7": "C#3 G#3 E4", "Bm9": "B2 F#3 D4", "E9": "E3 B3 G#4"}
for i, ch in enumerate(SECOND):
    bar = 17 + 2 * i
    for k, p in enumerate(ROLL[ch].split()):
        H.n(bar, 1 + k * 0.25, 4 - k * 0.25, p, 0.4)

# --- whistle (hand-written tune) -------------------------------------------------------
L = lead.part
TUNE = [
    "r/1 F#5/2 E5/1", "C#5/4",
    "r/1 E5/1 G#5/1 B5/1", "G#5/3 r/1",
    "r/1 F#5/2 D5/1", "C#5/2 B4/2",
    "r/1 B4/1 D5/1 F#5/1", "E5/4",
    "r/1 A5/2 F#5/1", "E5/2 C#5/2",
    "r/1 G#5/1 B5/1 C#6/1", "B5/3 r/1",
    "r/1 A5/1 F#5/1 D5/1", "C#5/2 E5/2",
    "r/1 D5/2 B4/1", "G#4/2 r/2",
]
for i, t in enumerate(TUNE):
    L.line(17 + i, 1, t, vel=0.5 if i < 8 else 0.55)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_b_loop.wav", loop=True)
