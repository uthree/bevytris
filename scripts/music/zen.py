"""ZEN — ambient loop for zen mode. Eb major (lydian colour), 64 BPM,
32-bar loop (120 s). Chords move every two bars and never cadence on a
dominant; a pad holds the ground, a piano leaves fragments in the first
half and soft bells answer in the second.
"""
from lib import Song

s = Song("zen", 64, 32, "ambient")
s.section(1, 16, "Drift", "Eb major",
          ["Imaj7", "Imaj7", "IVmaj7", "IVmaj7", "vi7", "vi7", "IVmaj7", "IVmaj7",
           "Imaj7", "Imaj7", "ii7", "ii7", "IVmaj7", "IVmaj7", "V", "V"])
s.section(17, 16, "Glow", "Eb major",
          ["vi7", "vi7", "IVmaj7", "IVmaj7", "Imaj7", "Imaj7", "iii7", "iii7",
           "IVmaj7", "IVmaj7", "ii7", "ii7", "IVmaj7", "IVmaj7", "V", "V"])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.9, damping=0.6, mix=1.0, pre_delay_ms=30)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=220))], gain=-3)
s.ret("Tape", [("auris.fx.tape", dict(time=700, feedback=0.55, wow=0.35, flutter=0.2, age=0.4, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=350, lp_enabled=1, lp_freq=6000))], gain=-8)

pad = s.track("Pad", "Synth Pad", gain=-8, sends=[("Hall", -6)],
              fx=[("auris.fx.chorus", dict(rate_hz=0.15, depth_ms=4, mix=0.5)),
                  ("auris.fx.eq", dict(hp_enabled=1, hp_freq=120, hs_gain=-4))])
sub = s.track("Sub", "Sub Bass", gain=0)
piano = s.track("Piano", "Felt piano", gain=14, pan=-0.15, preset="piano_ballad", perf=dict(humanize=0.4),
                sends=[("Hall", -3), ("Tape", -6)])
bell = s.track("Bell", "Soft bell", gain=5, pan=0.2, perf=dict(humanize=0.4), sends=[("Hall", -2), ("Tape", -4)])
bowl = s.track("Bowl", "Singing bowl", gain=-2, sends=[("Hall", -6)])
s.master_fx = [("auris.fx.limiter", dict(input_db=3, ceiling_db=-1.0, release_ms=300))]

PAD = {"Ebmaj9": "G3 Bb3 D4 F4", "Abmaj9": "G3 Bb3 C4 Eb4", "Cm11": "G3 Bb3 Eb4 F4",
       "Fm9": "Ab3 C4 Eb4 G4", "Gm7": "G3 Bb3 D4 F4", "Bb9sus": "F3 Bb3 C4 D4"}
ROOT = {"Ebmaj9": "Eb2", "Abmaj9": "Ab1", "Cm11": "C2", "Fm9": "F1", "Gm7": "G1", "Bb9sus": "Bb1"}
PLAN = ["Ebmaj9", "Abmaj9", "Cm11", "Abmaj9", "Ebmaj9", "Fm9", "Abmaj9", "Bb9sus",
        "Cm11", "Abmaj9", "Ebmaj9", "Gm7", "Abmaj9", "Fm9", "Abmaj9", "Bb9sus"]
for i, ch in enumerate(PLAN):
    bar = 1 + 2 * i
    pad.part.chord(bar, 1, 8, PAD[ch], 0.5 if i % 8 else 0.58)
    sub.part.n(bar, 1, 8, ROOT[ch], 0.5)

P_ = piano.part
P_.line(5, 3, "G5/2 Eb5/3 r/1", vel=0.42)
P_.line(7, 2, "C5/1 Bb4/2", vel=0.38)
P_.line(9, 3, "F5/1 G5/1 Bb5/4", vel=0.44)
P_.line(11, 2, "Ab5/1 G5/2 F5/4", vel=0.4)
P_.line(13, 3, "Eb5/1 C5/1 Bb4/3", vel=0.4)
P_.line(15, 2, "F5/1 C5/2", vel=0.36)
P_.line(26, 2, "G4/1 Bb4/2", vel=0.34)
P_.line(30, 2, "Eb5/1 D5/2", vel=0.34)

B = bell.part
B.line(17, 3, "Eb6/2 D6/2", vel=0.5)
B.line(19, 2, "C6/1 Bb5/2", vel=0.45)
B.line(21, 1, "G5/2 Bb5/2 F5/4", vel=0.5)
B.line(23, 3, "D6/1 Bb5/1 F5/4", vel=0.46)
B.line(25, 2, "Eb6/1 C6/2", vel=0.5)
B.line(27, 1, "Ab5/2 G5/2 r/2 Eb5/2", vel=0.45)
B.line(29, 2, "C6/1 Bb5/1 G5/1", vel=0.46)
B.line(31, 1, "F5/3", vel=0.42)

bowl.part.n(1, 1, 12, "Bb3", 0.55)
bowl.part.n(17, 1, 12, "G3", 0.45)

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/zen_loop.wav", loop=True)
