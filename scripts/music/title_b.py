"""TITLE B "Pocket Arcade" — the second menu piece. C major, 132 BPM,
16-bar loop (29.1 s). Chiptune: a square-wave tune over a fast arpeggio,
an octave-jumping bass and a small electronic kit.

A(1-8) -> B(9-16, turning on G back into bar 1).
"""
from lib import Song, P

s = Song("title_b", 132, 16, "chiptune")
s.section(1, 8, "A", "C major", ["I", "vi", "IV", "V", "I", "vi", "ii7", "V"])
s.section(9, 8, "B", "C major", ["IV", "V", "iii", "vi", "IV", "V", "I", "V"])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.3, damping=0.6, mix=1.0, pre_delay_ms=8)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-8)
s.ret("Echo", [("auris.fx.delay", dict(sync=5, feedback=0.25, damping_hz=6000, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=400))], gain=-10)

lead = s.track("Lead", "Chiptune", gain=-1, pan=0.05, sends=[("Echo", -4), ("Room", -10)])
arp = s.track("Arp", "Chiptune", gain=-1, pan=-0.3, sends=[("Room", -10)],
              fx=[("auris.fx.eq", dict(hp_enabled=1, hp_freq=250, lp_enabled=1, lp_freq=6000))])
bass = s.track("Bass", "Synth Bass", gain=-2, preset="synth_bass_tight")
drums = s.track("Drums", "Electro Kit", kind="drum", gain=-5, sends=[("Room", -14)])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-14, ratio=1.8, attack_ms=20, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=4, ceiling_db=-1.0, release_ms=100))]

PLAN = ["C", "Am", "F", "G", "C", "Am", "Dm7", "G", "F", "G", "Em", "Am", "F", "G", "C", "G"]
ARP = {"C": "C4 E4 G4 C5", "Am": "A3 C4 E4 A4", "F": "A3 C4 F4 A4", "G": "B3 D4 G4 B4",
       "Dm7": "A3 C4 D4 F4", "Em": "B3 E4 G4 B4"}
ROOT = {"C": "C2", "Am": "A1", "F": "F1", "G": "G1", "Dm7": "D2", "Em": "E2"}
ORDER = [0, 1, 2, 3, 2, 1, 2, 3]
for i, ch in enumerate(PLAN):
    bar = 1 + i
    notes = ARP[ch].split()
    for k in range(16):
        arp.part.n(bar, 1 + k * 0.25, 0.2, notes[ORDER[k % 8]], 0.6 if k % 4 == 0 else 0.45)
    r = P(ROOT[ch])
    for k in range(8):
        bass.part.n(bar, 1 + k * 0.5, 0.4, r + (12 if k % 2 else 0), 0.85 if k % 2 == 0 else 0.7)

# --- lead (hand-written tune) ----------------------------------------------------------
L = lead.part
A1 = "E5/.5 G5/.5 C6/.5 G5/.5 E5/.5 G5/.5 C6/1"
TUNE = [
    A1,
    "B5/.5 A5/.5 E5/1 A5/.5 B5/.5 C6/1",
    "A5/.5 F5/.5 C5/.5 F5/.5 A5/.5 C6/.5 F6/1",
    "E6/.5 D6/.5 B5/1 G5/1 r/1",
    A1,
    "B5/.5 A5/.5 E5/1 C6/.5 D6/.5 E6/1",
    "F6/.5 E6/.5 D6/.5 C6/.5 A5/1 F5/1",
    "G5/1 B5/.5 D6/.5 G6/1 r/1",
    "A5/1.5 G5/.5 F5/1 C6/1",
    "B5/1.5 A5/.5 G5/1 D6/1",
    "E6/1 D6/.5 B5/.5 G5/1 B5/1",
    "C6/2 A5/1 E5/1",
    "F5/.5 A5/.5 C6/.5 F6/.5 E6/1 C6/1",
    "D6/.5 B5/.5 G5/.5 B5/.5 D6/1 G6/1",
    "E6/1.5 D6/.5 C6/1 G5/1",
    "D6/.5 C6/.5 B5/.5 A5/.5 G5/.5 F5/.5 D5/1",
]
for i, t in enumerate(TUNE):
    L.line(1 + i, 1, t, vel=0.8 if i < 8 else 0.85, gate=0.9)

# --- drums ----------------------------------------------------------------------------
D = drums.part
for b in range(1, 17):
    D.bar(b, k="x...x.x." if b % 2 else "x...x...", s="..x...x.", oh=".x.x.x.x",
          c="x......." if b in (1, 9) else "........")
for b in (8, 16):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4 and x["pitch"] == 38)]
    D.bar(b, step=0.25, s="............xxXX")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/title_b_loop.wav", loop=True)
