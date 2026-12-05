"""VERSUS B "Red Zone" — the second battle theme. D minor, 150 BPM,
32-bar loop (51.2 s). Electronic: four on the floor, supersaw stabs and a
leaping synth hook.

Groove(1-8) -> Build(9-12, snare roll) -> Drop(13-28, the hook)
-> Break(29-32, pad and arpeggio, turning on A back into bar 1).
"""
from lib import Song, P

s = Song("versus_b", 150, 32, "dance_electronic")
LOOP4 = ["i", "bVI", "bIII", "bVII"]
s.section(1, 8, "Groove", "D minor", LOOP4 * 2)
s.section(9, 4, "Build", "D minor", ["iv", "bVI", "bVII", "V"])
s.section(13, 16, "Drop", "D minor", LOOP4 * 4)
s.section(29, 4, "Break", "D minor", ["bVI", "bVII", "i", "V"])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.5, damping=0.5, mix=1.0, pre_delay_ms=15)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=5, feedback=0.3, damping_hz=5000, mix=1.0, ping_pong=1)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-8)

hp = lambda f: ("auris.fx.eq", dict(hp_enabled=1, hp_freq=f))
lead = s.track("Lead", "Synth Lead", gain=-2, sends=[("Echo", -6), ("Room", -10)], fx=[hp(180)])
stabs = s.track("Stabs", "SuperSaw", gain=-1, pan=0.1, sends=[("Room", -8)], fx=[hp(200)])
arp = s.track("Arp", "Synth Pluck", gain=-6, pan=-0.25, preset="synth_bass_tight", sends=[("Echo", -8)], fx=[hp(250)])
pad = s.track("Pad", "Synth Pad", gain=-13, sends=[("Room", -6)], fx=[hp(200)])
bass = s.track("Bass", "Growl Bass", gain=3, preset="synth_bass_tight", fx=[hp(30)])
drums = s.track("Drums", "EDM Kit", kind="drum", gain=-3, sends=[("Room", -14)],
                fx=[("auris.fx.compressor", dict(threshold_db=-14, ratio=3, attack_ms=10, release_ms=100, makeup_db=2))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-12, ratio=2, attack_ms=20, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=2.5, ceiling_db=-1.0, release_ms=80))]

# one chord name per bar
GROOVE = ["Dm", "Bb", "F", "C"] * 2
BUILD = ["Gm", "Bb", "C", "A"]
DROP = ["Dm", "Bb", "F", "C"] * 4
BREAK = ["Bb", "C", "Dm", "A"]
PLAN = GROOVE + BUILD + DROP + BREAK

ROOT = {"Dm": "D2", "Bb": "Bb1", "F": "F2", "C": "C2", "Gm": "G2", "A": "A1"}
STAB = {"Dm": "D4 F4 A4", "Bb": "D4 F4 Bb4", "F": "C4 F4 A4", "C": "C4 E4 G4", "Gm": "D4 G4 Bb4", "A": "C#4 E4 A4"}
ARP = {"Dm": "D4 F4 A4 D5", "Bb": "Bb3 D4 F4 Bb4", "F": "C4 F4 A4 C5", "C": "C4 E4 G4 C5",
       "Gm": "Bb3 D4 G4 Bb4", "A": "A3 C#4 E4 A4"}
PAD = {"Gm": "G3 Bb3 D4", "Bb": "F3 Bb3 D4", "C": "G3 C4 E4", "A": "A3 C#4 E4", "Dm": "A3 D4 F4"}

# --- bass -------------------------------------------------------------------
for i, ch in enumerate(PLAN):
    bar = 1 + i
    r = P(ROOT[ch])
    if 13 <= bar <= 28:
        # rolling sixteenths between the kicks; the octave on the last one
        for beat in range(4):
            for k, p in ((1, r), (2, r), (3, r + 12)):
                bass.part.n(bar, 1 + beat + k * 0.25, 0.22, p, 0.85 if k == 1 else 0.7)
    elif 29 <= bar <= 30:
        bass.part.n(bar, 1, 4, r, 0.7)
    else:
        # off-beat eighths against the four-on-the-floor kick
        for beat in range(4):
            bass.part.n(bar, 1.5 + beat, 0.45, r, 0.85)

# --- stabs: a syncopated sixteenth figure (1, 1a, 2&, 3&, 4e) -------------------
STEPS = [0, 3, 6, 10, 13]
for i, ch in enumerate(PLAN):
    bar = 1 + i
    if bar <= 8 or 13 <= bar <= 28:
        for k in STEPS:
            stabs.part.chord(bar, 1 + k * 0.25, 0.2, STAB[ch], 0.75 if k in (0, 6) else 0.62)

# --- arpeggio in the second half of the groove, the build and the break ---------
ORDER = [0, 1, 2, 3, 2, 1, 2, 3]
for i, ch in enumerate(PLAN):
    bar = 1 + i
    if 5 <= bar <= 12 or bar >= 29:
        notes = ARP[ch].split()
        for k in range(16):
            arp.part.n(bar, 1 + k * 0.25, 0.22, notes[ORDER[k % 8]], 0.7 if k % 4 == 0 else 0.5)

# --- pad under the build and the break ---------------------------------------------
for bar, ch in list(zip(range(9, 13), BUILD)) + list(zip(range(29, 33), BREAK)):
    pad.part.chord(bar, 1, 4, PAD[ch], 0.55 if bar < 29 else 0.6)

# --- lead (hand-written hook) ------------------------------------------------------
L = lead.part
HOOK = [
    "A5/.75 F5/.75 D5/.5 A5/.5 C6/.5 A5/1",
    "Bb5/.75 F5/.75 D5/.5 Bb5/.5 D6/.5 C6/1",
    "A5/.75 F5/.75 C5/.5 F5/.5 A5/.5 G5/1",
]
for start in (13, 17, 25):
    for i, t in enumerate(HOOK):
        L.line(start + i, 1, t, vel=0.9)
L.line(16, 1, "G5/.75 E5/.75 C5/.5 E5/.5 G5/.5 C6/.5 D6/.5", vel=0.9)
L.line(20, 1, "E5/.75 G5/.75 C6/.5 E6/2", vel=0.92)
# third time up: the hook moves an octave of tension higher
L.line(21, 1, "D6/.75 C6/.75 A5/.5 D6/.5 F6/.5 E6/1", vel=0.95)
L.line(22, 1, "D6/.75 Bb5/.75 F5/.5 Bb5/.5 D6/.5 F6/1", vel=0.95)
L.line(23, 1, "C6/.75 A5/.75 F5/.5 A5/.5 C6/.5 A5/.5 G5/.5", vel=0.95)
L.line(24, 1, "G5/1.5 C6/.5 E6/1 G6/1", vel=0.98)
L.line(28, 1, "G5/.75 E5/.75 C5/.5 E5/.5 D5/1.5", vel=0.9)
# break: long notes over the pad
L.line(29, 1, "F5/3 D5/1", vel=0.75)
L.line(30, 1, "E5/3 G5/1", vel=0.75)
L.line(31, 1, "F5/2 A5/2", vel=0.8)
L.line(32, 1, "C#6/2 E6/1 A5/1", vel=0.85)

# --- drums --------------------------------------------------------------------------
D = drums.part
FLOOR = "x.x.x.x."
for b in range(1, 5):
    D.bar(b, k=FLOOR, oh=".x.x.x.x", cl="..x...x.", c="x......." if b == 1 else "........")
for b in range(5, 9):
    D.bar(b, k=FLOOR, oh=".x.x.x.x", cl="..x...x.", s="..x...x.")
# build: the snare roll doubles every bar, the kick drops out at the top
for b in (9, 10, 11):
    D.bar(b, k=FLOOR)
D.bar(9, s="x.x.x.x.", vel=0.7)
D.bar(10, s="xxxxxxxx", vel=0.8)
D.bar(11, step=0.25, s="xxxxxxxxxxxxxxxx", vel=0.88)
D.bar(12, step=0.25, s="xxxxxxxxXXXXXXX.", cl="........xxxxXXX.")
for b in range(13, 29):
    D.bar(b, k=FLOOR, oh=".x.x.x.x", cl="..x...x.", s="..x...x.",
          c="x......." if b in (13, 17, 21, 25) else "........")
for b in (16, 20, 24, 28):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4 and x["pitch"] in (38, 39))]
    D.bar(b, step=0.25, s="............xxXX")
# break: no kick for two bars, then it comes back with a roll into bar 1
D.bar(29, cl="......x.", c="x.......")
D.bar(30, cl="......x.", oh=".x.x.x.x")
D.bar(31, k=FLOOR, oh=".x.x.x.x", cl="..x...x.")
D.bar(32, step=0.25, k="x...x...x...x...", s="........xxxxXXXX")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    print(path)
    render(path, f"{out}/versus_b_loop.wav", loop=True)
