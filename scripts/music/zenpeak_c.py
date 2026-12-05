"""ZEN PEAK C "Lighthouse" — the third piece for zen at top gravity.
Bb major, 96 BPM, 24-bar loop (60 s). Calm but moving: a marimba
ostinato in eighths, a soft pad and sub bass, a hammered-dulcimer tune,
and a light electronic beat from bar 9.

Float(1-8) -> Pulse(9-16) -> Rise(17-24, the tune climbs).
"""
from lib import Song

s = Song("zen_peak_c", 96, 24, "ambient")
LOOP4 = ["Bbmaj7", "Gm7", "Ebmaj7", "F"]
RISE = ["Ebmaj7", "F", "Dm7", "Gm7", "Ebmaj7", "F", "Ebmaj7", "F"]
PLAN = LOOP4 * 4 + RISE
RN = {"Bbmaj7": "Imaj7", "Gm7": "vi7", "Ebmaj7": "IVmaj7", "F": "V", "Dm7": "iii7"}
s.section(1, 8, "Float", "Bb major", [RN[c] for c in LOOP4 * 2])
s.section(9, 8, "Pulse", "Bb major", [RN[c] for c in LOOP4 * 2])
s.section(17, 8, "Rise", "Bb major", [RN[c] for c in RISE])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.8, damping=0.55, mix=1.0, pre_delay_ms=20)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=200))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=6, feedback=0.4, damping_hz=4500, mix=1.0, ping_pong=1)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-9)

lead = s.track("Lead", "Hammered dulcimer", gain=7, pan=0.1, perf=dict(humanize=0.25), sends=[("Hall", -5), ("Echo", -7)])
mar = s.track("Marimba", "Marimba", gain=-2, pan=-0.15, perf=dict(humanize=0.2), sends=[("Hall", -10)])
pad = s.track("Pad", "Synth Pad", gain=-12, sends=[("Hall", -6)], fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=180))])
sub = s.track("Sub", "Sub Bass", gain=0)
drums = s.track("Drums", "Electro Kit", kind="drum", gain=-4, sends=[("Hall", -16)],
                fx=[("auris.fx.compressor", dict(threshold_db=-16, ratio=2.5, attack_ms=15, release_ms=120))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=250, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=3, ceiling_db=-1.0, release_ms=200))]

OST = {"Bbmaj7": "Bb3 D4 A4", "Gm7": "G3 D4 F4", "Ebmaj7": "Eb4 G4 D5", "F": "F3 C4 A4", "Dm7": "D4 F4 C5"}
PAD = {"Bbmaj7": "F3 A3 D4", "Gm7": "F3 Bb3 D4", "Ebmaj7": "G3 Bb3 D4", "F": "F3 A3 C4", "Dm7": "F3 A3 C4"}
ROOT = {"Bbmaj7": "Bb1", "Gm7": "G1", "Ebmaj7": "Eb2", "F": "F1", "Dm7": "D2"}
for i, ch in enumerate(PLAN):
    bar = 1 + i
    lo, mid, top = OST[ch].split()
    for k, p in enumerate([lo, top, mid, top] * 2):
        mar.part.n(bar, 1 + k * 0.5, 0.5, p, 0.55 if k % 4 == 0 else 0.42)
    pad.part.chord(bar, 1, 4, PAD[ch], 0.45 if bar < 17 else 0.55)
    r = ROOT[ch]
    if bar <= 8:
        sub.part.n(bar, 1, 4, r, 0.55)
    else:
        sub.part.line(bar, 1, f"{r}/1.5 {r}/1.5 {r}/1", vel=0.6)

A = [
    "D5/1 F5/1 A5/1.5 G5/.5",
    "F5/3 r/1",
    "G5/1 Bb5/1 D6/1.5 C6/.5",
    "A5/3 r/1",
    "D5/1 F5/1 Bb5/1.5 A5/.5",
    "G5/1 F5/1 D5/2",
    "Eb5/1 G5/1 Bb5/1 D6/1",
    "C6/2 A5/2",
]
A2 = A[:7] + ["C6/1 A5/1 F5/2"]
RISE_TUNE = [
    "G5/1.5 Bb5/.5 D6/1 Eb6/1",
    "C6/2 F6/2",
    "F6/1 D6/1 A5/2",
    "Bb5/1.5 C6/.5 D6/2",
    "Eb6/1 G6/1 F6/1 D6/1",
    "C6/3 r/1",
    "Bb5/1 G5/1 Eb5/1 G5/1",
    "A5/2 C6/2",
]
for start, phrase, vel in ((1, A, 0.55), (9, A2, 0.6), (17, RISE_TUNE, 0.66)):
    for i, t in enumerate(phrase):
        lead.part.line(start + i, 1, t, vel=vel)

D = drums.part
for b in range(9, 25):
    D.bar(b, k="x.....x." if b < 17 else "x..x..x.", cl="....x...", oh=".x.x.x.x", vel=0.75)
for b in (16, 24):
    D.bar(b, step=0.25, s="............g.o.", vel=0.7)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_peak_c_loop.wav", loop=True)
