"""ZEN C "Morning Mist" — the third zen piece. F major, 58 BPM, 24-bar
loop (99.3 s). Ambient, no pulse: a soft choir holds the chords, harp
harmonics turn them over, a contrabass sits under them, and a cor anglais
sings from bar 9.

Rest(1-8) -> Song(9-24). One chord per two bars.
"""
from lib import Song

s = Song("zen_c", 58, 24, "ambient")
PLAN = ["Fmaj7", "Am7", "Bbmaj7", "Gm7", "Fmaj7", "Dm7", "Bbmaj7", "C", "Dm7", "Am7", "Bbmaj7", "C"]
RN = {"Fmaj7": "Imaj7", "Am7": "iii7", "Bbmaj7": "IVmaj7", "Gm7": "ii7", "Dm7": "vi7", "C": "V"}
pairs = [RN[c] for c in PLAN for _ in range(2)]
s.section(1, 8, "Rest", "F major", pairs[:8])
s.section(9, 16, "Song", "F major", pairs[8:])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.9, damping=0.55, mix=1.0, pre_delay_ms=35)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=200))], gain=-3)

HUM = dict(humanize=0.35)
lead = s.track("Lead", "Cor anglais", gain=-1, pan=0.1, perf=HUM, sends=[("Hall", -4)])
harp = s.track("Harp", "Harp harmonics", gain=7, pan=-0.2, perf=HUM, sends=[("Hall", -4)])
choir = s.track("Choir", "Mixed choir", gain=-8, sends=[("Hall", -4)], fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=150))])
bass = s.track("Bass", "Contrabass", gain=-4, sends=[("Hall", -8)])
s.master_fx = [("auris.fx.limiter", dict(input_db=4.5, ceiling_db=-1.0, release_ms=300))]

CHOIR = {"Fmaj7": "A3 C4 E4", "Am7": "G3 C4 E4", "Bbmaj7": "A3 D4 F4", "Gm7": "F3 Bb3 D4",
         "Dm7": "F3 A3 C4", "C": "G3 C4 E4"}
ROOT = {"Fmaj7": "F2", "Am7": "A1", "Bbmaj7": "Bb1", "Gm7": "G1", "Dm7": "D2", "C": "C2"}
TONES = {"Fmaj7": "C5 F5 A5", "Am7": "C5 E5 A5", "Bbmaj7": "D5 F5 A5", "Gm7": "D5 G5 Bb5",
         "Dm7": "D5 F5 A5", "C": "C5 E5 G5"}
for i, ch in enumerate(PLAN):
    bar = 1 + 2 * i
    choir.part.chord(bar, 1, 8, CHOIR[ch], 0.42 if bar < 9 else 0.5)
    bass.part.n(bar, 1, 8, ROOT[ch], 0.42)
    for (b, beat), p in zip([(bar, 1), (bar, 2.5), (bar + 1, 1)], TONES[ch].split()):
        harp.part.n(b, beat, 1.5, p, 0.45)

TUNE = [
    "r/1 A4/2 C5/1", "E5/4",
    "r/1 F5/2 E5/1", "D5/4",
    "r/1 F5/2 D5/1", "C5/2 A4/2",
    "r/1 G4/2 Bb4/1", "C5/3 r/1",
    "r/1 D5/2 F5/1", "A5/4",
    "r/1 G5/2 E5/1", "C5/4",
    "r/1 D5/2 F5/1", "A5/2 F5/2",
    "r/1 E5/2 D5/1", "C5/2 r/2",
]
for i, t in enumerate(TUNE):
    lead.part.line(9 + i, 1, t, vel=0.5 if i < 8 else 0.55)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_c_loop.wav", loop=True)
