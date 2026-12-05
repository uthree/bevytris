"""TITLE B "Snowfield" — the second menu piece. F major, 84 BPM, 24-bar
loop (68.6 s). Quiet and minimal: a soft muted-mallet ostinato in eighths,
a string pad and a contrabass under it, and a few piano notes from bar 9.

Ostinato(1-8) -> Piano(9-16) -> Piano 2(17-24, turning on C back into
bar 1). One chord per two bars.
"""
from lib import Song

s = Song("title_b", 84, 24, "ambient")
PLAN = ["Fmaj7", "Dm7", "Bbmaj7", "Gm7", "Fmaj7", "Am7", "Bbmaj7", "Gm7", "Dm7", "Am7", "Bbmaj7", "C"]
RN = {"Fmaj7": "Imaj7", "Dm7": "vi7", "Bbmaj7": "IVmaj7", "Gm7": "ii7", "Am7": "iii7", "C": "V"}
pairs = [RN[c] for c in PLAN for _ in range(2)]
s.section(1, 8, "Ostinato", "F major", pairs[:8])
s.section(9, 8, "Piano", "F major", pairs[8:16])
s.section(17, 8, "Piano 2", "F major", pairs[16:])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.8, damping=0.6, mix=1.0, pre_delay_ms=25)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=220))], gain=-3)

HUM = dict(humanize=0.3)
mallet = s.track("Mallet", "Muted mallet", gain=0, pan=-0.15, perf=HUM, sends=[("Hall", -6)])
strings = s.track("Strings", "String section", gain=-7, sends=[("Hall", -5)],
                  fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=150))])
bass = s.track("Bass", "Contrabass", gain=-2, sends=[("Hall", -10)])
piano = s.track("Piano", "Grand piano", gain=8, pan=0.15, perf=HUM, sends=[("Hall", -3)])
s.master_fx = [("auris.fx.limiter", dict(input_db=4, ceiling_db=-1.0, release_ms=300))]

# the ostinato: low, top, middle, top, as eighths
OST = {"Fmaj7": "F4 A4 E5", "Dm7": "D4 F4 C5", "Bbmaj7": "Bb3 D4 A4", "Gm7": "G3 Bb3 F4",
       "Am7": "A3 C4 G4", "C": "C4 E4 G4"}
PAD = {"Fmaj7": "A3 C4 E4", "Dm7": "F3 A3 C4", "Bbmaj7": "D3 F3 A3", "Gm7": "F3 Bb3 D4",
       "Am7": "G3 C4 E4", "C": "G3 C4 E4"}
ROOT = {"Fmaj7": "F2", "Dm7": "D2", "Bbmaj7": "Bb1", "Gm7": "G1", "Am7": "A1", "C": "C2"}
for i, ch in enumerate(PLAN):
    bar = 1 + 2 * i
    lo, mid, top = OST[ch].split()
    for k, p in enumerate([lo, top, mid, top] * 4):
        b, beat = (bar, 1 + k * 0.5) if k < 8 else (bar + 1, 1 + (k - 8) * 0.5)
        mallet.part.n(b, beat, 0.5, p, 0.5 if k % 4 == 0 else 0.38)
    strings.part.chord(bar, 1, 8, PAD[ch], 0.4 if bar < 9 else 0.48)
    bass.part.n(bar, 1, 8, ROOT[ch], 0.45)

# --- piano (hand-written tune), from bar 9 -----------------------------------------------
TUNE = [
    "r/2 F5/1 A5/1", "C6/4",
    "r/2 E5/1 G5/1", "C6/2 A5/2",
    "r/2 D6/1 C6/1", "A5/3 r/1",
    "r/2 Bb5/1 A5/1", "F5/2 G5/2",
    "r/2 A5/1 G5/1", "E5/4",
    "r/2 C6/1 G5/1", "E5/4",
    "r/2 F5/1 D6/1", "C6/3 r/1",
    "r/2 G5/1 E5/1", "C5/2 r/2",
]
for i, t in enumerate(TUNE):
    piano.part.line(9 + i, 1, t, vel=0.55 if i < 8 else 0.6)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/title_b_loop.wav", loop=True)
