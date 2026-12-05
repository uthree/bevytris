"""TITLE "First Light" — the title screen and menus. D major, 72 BPM,
24-bar loop (80 s). Quiet ambient, no drums: a soft pad, guitar
harmonics turning over the chords, a sub bass, and a slow vibraphone tune
from bar 5.

Opening(1-8) -> Middle(9-16) -> Lift(17-24, the tune's highest note,
turning on A back into bar 1). One chord per two bars.
"""
from lib import Song

s = Song("title", 72, 24, "ambient")
PLAN = ["Dmaj9", "Gmaj9", "Bm9", "Em9", "Dmaj9", "Gmaj9", "F#m7", "Em9", "Gmaj9", "Dmaj9", "Em9", "A"]
RN = {"Dmaj9": "Imaj7", "Gmaj9": "IVmaj7", "Bm9": "vi7", "Em9": "ii7", "F#m7": "iii7", "A": "V"}
pairs = [RN[c] for c in PLAN for _ in range(2)]
s.section(1, 8, "Opening", "D major", pairs[:8])
s.section(9, 8, "Middle", "D major", pairs[8:16])
s.section(17, 8, "Lift", "D major", pairs[16:])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.88, damping=0.55, mix=1.0, pre_delay_ms=30)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=220))], gain=-3)
s.ret("Echo", [("auris.fx.delay", dict(sync=6, feedback=0.45, damping_hz=4000, mix=1.0, ping_pong=1)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=350))], gain=-9)

HUM = dict(humanize=0.35)
lead = s.track("Vibes", "Vibraphone", gain=4, pan=0.1, perf=HUM, sends=[("Hall", -4), ("Echo", -6)])
harm = s.track("Harmonics", "Guitar harmonics", gain=2, pan=-0.25, perf=HUM, sends=[("Hall", -4), ("Echo", -8)])
pad = s.track("Pad", "Synth Pad", gain=-14, sends=[("Hall", -6)], fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=180))])
sub = s.track("Sub", "Sub Bass", gain=1)
s.master_fx = [("auris.fx.limiter", dict(input_db=2, ceiling_db=-1.0, release_ms=300))]

PAD = {"Dmaj9": "F#3 A3 C#4 E4", "Gmaj9": "B3 D4 F#4 A4", "Bm9": "A3 D4 F#4",
       "Em9": "G3 B3 D4 F#4", "F#m7": "A3 C#4 E4", "A": "A3 C#4 E4"}
ROOT = {"Dmaj9": "D2", "Gmaj9": "G1", "Bm9": "B1", "Em9": "E2", "F#m7": "F#2", "A": "A1"}
# four upper tones per chord, turned over slowly: bar 1 on 1, 2& and 4, bar 2 on 2
TONES = {"Dmaj9": "A4 E5 F#5 C#5", "Gmaj9": "B4 F#5 A5 D5", "Bm9": "B4 F#5 A5 B5",
         "Em9": "E5 B5 F#5 D5", "F#m7": "C#5 A5 E5 F#5", "A": "A4 E5 C#6 E5"}
for i, ch in enumerate(PLAN):
    bar = 1 + 2 * i
    pad.part.chord(bar, 1, 8, PAD[ch], 0.42 if bar < 17 else 0.5)
    sub.part.n(bar, 1, 8, ROOT[ch], 0.5)
    t = TONES[ch].split()
    for (b, beat), p in zip([(bar, 1), (bar, 2.5), (bar, 4), (bar + 1, 2)], t):
        harm.part.n(b, beat, 1.5, p, 0.42)

# --- vibraphone (hand-written tune), from bar 5 -----------------------------------------
TUNE = [
    "r/1 F#5/2 D5/1", "C#5/4",
    "r/1 G5/1 F#5/1 E5/1", "B4/3 r/1",
    "r/1 A5/2 F#5/1", "E5/4",
    "r/1 B5/1 A5/1 F#5/1", "D5/3 r/1",
    "r/1 C#6/2 A5/1", "E5/2 F#5/2",
    "r/1 G5/2 F#5/1", "E5/3 r/1",
    "r/1 D6/2 B5/1", "A5/4",
    "r/1 F#5/1 A5/1 C#6/1", "A5/3 r/1",
    "r/1 G5/2 E5/1", "D5/2 B4/2",
    "r/1 C#5/2 E5/1", "A4/2 r/2",
]
for i, t in enumerate(TUNE):
    lead.part.line(5 + i, 1, t, vel=0.5 if i < 12 else 0.56)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/title_loop.wav", loop=True)
