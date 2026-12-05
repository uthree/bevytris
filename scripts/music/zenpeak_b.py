"""ZEN PEAK B "Orbit" — the second piece for zen at top gravity. E major,
100 BPM, 24-bar loop (57.6 s). Still calm, but moving: a music-box tune
over a sixteenth-note pluck, soft strings and a sub bass; the beat comes
in at bar 9.

Float(1-8) -> Pulse(9-16, beat in) -> Rise(17-24, the tune climbs).
"""
from lib import Song, P

s = Song("zen_peak_b", 100, 24, "ambient")
LOOP4 = ["Imaj7", "vi7", "IVmaj7", "V"]
s.section(1, 8, "Float", "E major", LOOP4 * 2)
s.section(9, 8, "Pulse", "E major", LOOP4 * 2)
s.section(17, 8, "Rise", "E major", ["IVmaj7", "V", "iii7", "vi7", "IVmaj7", "V", "IVmaj7", "V"])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.8, damping=0.55, mix=1.0, pre_delay_ms=20)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=200))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=6, feedback=0.4, damping_hz=4500, mix=1.0, ping_pong=1)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-8)

lead = s.track("Lead", "Music box", gain=-1, pan=0.1, perf=dict(humanize=0.2), sends=[("Hall", -4), ("Echo", -6)])
arp = s.track("Arp", "Synth Pluck", gain=-4, pan=-0.15, preset="synth_bass_tight", sends=[("Echo", -6), ("Hall", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=220))])
pad = s.track("Pad", "PWM Strings", gain=-10, sends=[("Hall", -6)], fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=180))])
sub = s.track("Sub", "Sub Bass", gain=2)
drums = s.track("Drums", "Electro Kit", kind="drum", gain=-2, sends=[("Hall", -16)],
                fx=[("auris.fx.compressor", dict(threshold_db=-16, ratio=2.5, attack_ms=15, release_ms=120))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=250, knee_db=10)),
               ("auris.fx.limiter", dict(input_db=4, ceiling_db=-1.0, release_ms=200))]

PLAN = ["Emaj7", "C#m7", "Amaj7", "B"] * 4 + ["Amaj7", "B", "G#m7", "C#m7", "Amaj7", "B", "Amaj7", "B"]
ARP = {"Emaj7": "E4 G#4 B4 D#5", "C#m7": "C#4 E4 G#4 B4", "Amaj7": "A3 C#4 E4 G#4",
       "B": "B3 D#4 F#4 B4", "G#m7": "G#3 B3 D#4 F#4"}
PAD = {"Emaj7": "G#3 B3 D#4", "C#m7": "G#3 B3 E4", "Amaj7": "G#3 C#4 E4", "B": "F#3 B3 D#4", "G#m7": "F#3 B3 D#4"}
ROOT = {"Emaj7": "E1", "C#m7": "C#2", "Amaj7": "A1", "B": "B1", "G#m7": "G#1"}
ORDER = [0, 1, 2, 3, 2, 1, 2, 3]
for i, ch in enumerate(PLAN):
    bar = 1 + i
    notes = ARP[ch].split()
    for k in range(16):
        arp.part.n(bar, 1 + k * 0.25, 0.22, notes[ORDER[k % 8]], 0.62 if k % 4 == 0 else 0.42)
    pad.part.chord(bar, 1, 4, PAD[ch], 0.45 if bar < 17 else 0.55)
    if bar <= 8:
        sub.part.n(bar, 1, 4, ROOT[ch], 0.55)
    else:
        # with the beat: root on 1, again on 2& and 4
        r = ROOT[ch]
        sub.part.line(bar, 1, f"{r}/1.5 {r}/1.5 {r}/1", vel=0.6)

# --- music box (hand-written tune) -----------------------------------------------------
L = lead.part
MOTIF = "G#5/.5 B5/.5 E6/1 D#6/1 B5/1"
A = [
    MOTIF,
    "C#6/3 r/1",
    "A5/.5 C#6/.5 E6/1 C#6/1 G#5/1",
    "F#5/3 r/1",
    MOTIF,
    "C#6/1 B5/1 G#5/2",
    "A5/.5 B5/.5 C#6/1 E6/1 C#6/1",
    "D#6/2 B5/2",
]
A2 = A[:7] + ["F#5/2 A5/1 B5/1"]
RISE = [
    "C#6/1.5 B5/.5 A5/1 E6/1",
    "D#6/2 F#6/2",
    "D#6/1 B5/1 G#5/2",
    "E6/1.5 D#6/.5 C#6/1 B5/1",
    "A5/.5 C#6/.5 E6/1 G#6/2",
    "F#6/2 D#6/2",
    "E6/1 C#6/1 A5/1 G#5/1",
    "F#5/2 B5/1 D#6/1",
]
for start, phrase, vel in ((1, A, 0.55), (9, A2, 0.6), (17, RISE, 0.66)):
    for i, t in enumerate(phrase):
        L.line(start + i, 1, t, vel=vel)

# --- drums: half-time from bar 9 ---------------------------------------------------------
D = drums.part
for b in range(9, 25):
    D.bar(b, k="x.....x." if b < 17 else "x..x..x.", cl="....x...", oh=".x.x.x.x", vel=0.75)
for b in (16, 24):
    D.bar(b, step=0.25, s="............g.o.", vel=0.7)
D.bar(9, c="x.......", vel=0.6)
D.bar(17, c="x.......", vel=0.6)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_peak_b_loop.wav", loop=True)
