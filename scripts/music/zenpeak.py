"""ZEN PEAK — the rest of a zen run once gravity has topped out. Still calm,
but with a pulse: Db major, 92 BPM, 24-bar loop (~63 s).

A (1-8)   arpeggio, pad and sub only
B (9-16)  a soft four-on-the-floor and the kalimba theme
C (17-24) the kick steps out for four bars while the theme climbs
"""
from lib import Song

s = Song("zen_peak", 92, 24, "ambient")
PAIRS = ["Imaj7", "Imaj7", "vi7", "vi7", "IVmaj7", "IVmaj7", "V", "V"]
s.section(1, 8, "Float", "Db major", PAIRS)
s.section(9, 8, "Pulse", "Db major", PAIRS)
s.section(17, 8, "Rise", "Db major", ["IVmaj7", "IVmaj7", "V", "V", "vi7", "vi7", "V", "V"])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.82, damping=0.55, mix=1.0, pre_delay_ms=20)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=6, feedback=0.45, damping_hz=4500, mix=1.0, ping_pong=1)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=400))], gain=-8)

arp = s.track("Arp", "Synth Pluck", gain=-1, pan=-0.1, preset="synth_bass_tight", sends=[("Echo", -4), ("Hall", -8)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=200, hs_gain=-3))])
pad = s.track("Pad", "Synth Pad", gain=-9, sends=[("Hall", -6)],
              fx=[("auris.fx.chorus", dict(rate_hz=0.2, depth_ms=3, mix=0.4)),
                  ("auris.fx.eq", dict(hp_enabled=1, hp_freq=150))])
sub = s.track("Sub", "Sub Bass", gain=2)
mel = s.track("Kalimba", "Kalimba", gain=1, pan=0.15, perf=dict(humanize=0.25),
              sends=[("Echo", -6), ("Hall", -4)])
drums = s.track("Drums", "Electro Kit", kind="drum", gain=-7, sends=[("Hall", -16)],
                fx=[("auris.fx.eq", dict(lp_enabled=1, lp_freq=9000))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=250, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=3, ceiling_db=-1.0, release_ms=200))]

ARP = {"Db": "Db4 F4 Ab4 C5", "Bbm": "Db4 F4 Bb4 C5", "Gb": "Db4 F4 Gb4 Bb4", "Ab": "Eb4 Ab4 Bb4 C5"}
PAD = {"Db": "F3 Ab3 C4 Eb4", "Bbm": "F3 Ab3 Db4 Eb4", "Gb": "F3 Bb3 Db4 Eb4", "Ab": "Eb3 Ab3 Bb3 C4"}
ROOT = {"Db": "Db2", "Bbm": "Bb1", "Gb": "Gb1", "Ab": "Ab1"}
PLAN = ["Db", "Bbm", "Gb", "Ab"] * 2 + ["Gb", "Ab", "Bbm", "Ab"]
ORDER = [0, 1, 2, 3, 2, 3, 1, 2]
for i, ch in enumerate(PLAN):
    bar = 1 + 2 * i
    notes = ARP[ch].split()
    for b in range(2):
        for k in range(8):
            accent = 0.62 if k in (0, 3, 6) else 0.46
            arp.part.n(bar + b, 1 + k * 0.5, 0.4, notes[ORDER[k]], accent)
    pad.part.chord(bar, 1, 8, PAD[ch], 0.48)
    for b in range(2):
        sub.part.n(bar + b, 1, 1.5, ROOT[ch], 0.6)
        sub.part.n(bar + b, 3, 1.5, ROOT[ch], 0.5)

M = mel.part
M.line(9, 1, "F5/1 Ab5/1 Db6/1.5 C6/.5 Ab5/3 r/1", vel=0.66)
M.line(11, 1, "F5/1 Ab5/1 Bb5/1.5 Ab5/.5 F5/3 r/1", vel=0.62)
M.line(13, 1, "r/.5 Db5/.5 F5/1 Ab5/1 Bb5/1 Ab5/1.5 F5/.5 Db5/2", vel=0.62)
M.line(15, 1, "Eb5/1 F5/1 Ab5/1 C6/1 Bb5/2 Ab5/1 r/1", vel=0.64)
M.line(17, 1, "Bb5/1.5 Ab5/.5 F5/1 Db5/1 Db5/2 r/2", vel=0.64)
M.line(19, 1, "C6/1.5 Bb5/.5 Ab5/1 Eb5/1 F5/3 r/1", vel=0.66)
M.line(21, 1, "Db6/1.5 C6/.5 Bb5/1 F5/1 Ab5/2 F5/2", vel=0.7)
M.line(23, 1, "Eb5/1 F5/1 Ab5/1 Bb5/1 C6/2 r/2", vel=0.66)

D = drums.part
for bar in range(1, 25):
    if bar <= 6:
        continue
    if bar in (7, 8):
        D.bar(bar, h=".o.o.o.o")  # hats only lead the beat in
        continue
    if 17 <= bar <= 20:
        D.bar(bar, h=".o.o.o.o", rim="..g...g.")
        continue
    D.bar(bar, k="o.o.o.o.", h=".o.o.o.o", cl="..o...o.")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_peak_loop.wav", loop=True)
