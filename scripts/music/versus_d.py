"""VERSUS D "Full Throttle" — the fourth battle theme. A major, 176 BPM,
32-bar loop (43.6 s). Bright and fast in the anime-rock way: power chords,
eighth-note bass, piano in the chorus and a synth lead that climbs into a
chorus on the IV-V-iii-vi progression.

Intro(1-4, the riff) -> Verse(5-12) -> Pre(13-16) -> Chorus(17-24)
-> Chorus 2(25-32, turning on E back into the riff).
"""
from lib import Song, P

s = Song("versus_d", 176, 32, "anime_vocaloid")
INTRO = ["D", "E", "F#m", "E"]
VERSE = ["A", "E", "F#m", "D", "A", "E", "D", "E"]
PRE = ["Bm", "C#m", "D", "E"]
CHO = ["D", "E", "C#m", "F#m", "D", "E", "A", "A"]
CHO2 = ["D", "E", "C#m", "F#m", "D", "E", "F#m", "E"]
PLAN = INTRO + VERSE + PRE + CHO + CHO2
RN = {"A": "I", "Bm": "ii", "C#m": "iii", "D": "IV", "E": "V", "F#m": "vi"}
s.section(1, 4, "Intro", "A major", [RN[c] for c in INTRO])
s.section(5, 8, "Verse", "A major", [RN[c] for c in VERSE])
s.section(13, 4, "Pre-chorus", "A major", [RN[c] for c in PRE])
s.section(17, 8, "Chorus", "A major", [RN[c] for c in CHO])
s.section(25, 8, "Chorus 2", "A major", [RN[c] for c in CHO2])

s.ret("Room", [("auris.fx.reverb", dict(room_size=0.45, damping=0.55, mix=1.0, pre_delay_ms=12)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-4)
s.ret("Echo", [("auris.fx.delay", dict(sync=5, feedback=0.25, damping_hz=5000, mix=1.0)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-9)

hp = lambda f: ("auris.fx.eq", dict(hp_enabled=1, hp_freq=f))
amp = ("auris.fx.guitar_amp", dict(drive_db=18, cabinet=2, bass_db=0, mid_db=0, treble_db=0, output_db=-8))
lead = s.track("Lead", "Synth Lead", gain=-2, sends=[("Echo", -6), ("Room", -10)], fx=[hp(180)])
gtr = s.track("Guitar", "Electric Guitar", gain=-10, pan=-0.5, preset="rock_rhythm_guitar", fx=[amp, hp(100)],
              sends=[("Room", -14)])
piano = s.track("Piano", "Bright piano", gain=-3, pan=0.35, sends=[("Room", -10)], fx=[hp(150)])
bass = s.track("Bass", "Pick bass", gain=-1, preset="finger_bass")
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-4, sends=[("Room", -12)],
                fx=[("auris.fx.eq", dict(hs_enabled=1, hs_freq=5000, hs_gain=-5)),
                    ("auris.fx.compressor", dict(threshold_db=-16, ratio=3.5, attack_ms=15, release_ms=120, makeup_db=2))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-12, ratio=2, attack_ms=20, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=2.5, ceiling_db=-1.0, release_ms=80))]

ROOT = {"A": "A2", "Bm": "B2", "C#m": "C#3", "D": "D3", "E": "E2", "F#m": "F#2"}
PIANO = {"A": "C#4 E4 A4", "Bm": "D4 F#4 B4", "C#m": "C#4 E4 G#4", "D": "D4 F#4 A4",
         "E": "B3 E4 G#4", "F#m": "C#4 F#4 A4"}
for i, ch in enumerate(PLAN):
    bar = 1 + i
    lo = P(ROOT[ch])
    power = [lo, lo + 7, lo + 12]
    chorus = bar >= 17
    for k in range(8):
        vel = (0.85 if chorus else 0.62) * (1.0 if k % 2 == 0 else 0.88)
        for p in power:
            gtr.part.n(bar, 1 + k * 0.5, 0.45, p, vel)
        bass.part.n(bar, 1 + k * 0.5, 0.45, lo - 12, 0.85 if k % 2 == 0 else 0.72)
    if chorus or 13 <= bar <= 16:
        # piano pushes the chorus: on the beat and the and of 2 and 4
        for beat, ln in ((1, 1), (2.5, 0.5), (3, 1), (4.5, 0.5)):
            piano.part.chord(bar, beat, ln, PIANO[ch], 0.7 if beat in (1, 3) else 0.6)

# --- lead (hand-written tune) ----------------------------------------------------------
L = lead.part
TUNE = {
    1: "A5/.5 F#5/.5 A5/.5 B5/.5 C#6/1 A5/1",
    2: "B5/.5 G#5/.5 B5/.5 C#6/.5 E6/1 B5/1",
    3: "C#6/.5 A5/.5 C#6/.5 E6/.5 F#6/1.5 E6/.5",
    4: "E6/1 B5/1 G#5/1 E5/1",
    5: "r/.5 E5/.5 E5/.5 C#5/.5 E5/1 A5/1",
    6: "G#5/1.5 F#5/.5 E5/2",
    7: "r/.5 C#5/.5 C#5/.5 E5/.5 F#5/1 A5/1",
    8: "F#5/1.5 E5/.5 D5/1 C#5/1",
    9: "r/.5 E5/.5 E5/.5 C#5/.5 E5/1 B5/1",
    10: "G#5/1.5 A5/.5 B5/2",
    11: "A5/1 F#5/1 D5/1 F#5/1",
    12: "E5/3 r/1",
    13: "D5/1 F#5/1 B5/1.5 A5/.5",
    14: "G#5/1 E5/1 C#6/1.5 B5/.5",
    15: "A5/1 F#5/1 D6/1.5 C#6/.5",
    16: "B5/1 C#6/1 D6/1 E6/1",
    17: "F#6/1.5 E6/.5 D6/1 A5/1",
    18: "B5/1.5 C#6/.5 E6/2",
    19: "E6/1 G#5/1 C#6/1 E6/1",
    20: "F#6/1.5 E6/.5 C#6/2",
    21: "D6/1 F#6/1 A6/1.5 F#6/.5",
    22: "G#6/1.5 F#6/.5 E6/2",
    23: "E6/1 C#6/1 A5/2",
    24: "r/2 E5/.5 F#5/.5 A5/.5 C#6/.5",
}
for bar in range(25, 31):
    TUNE[bar] = TUNE[bar - 8]
TUNE[31] = "C#6/1 E6/1 F#6/2"
TUNE[32] = "E6/1.5 D6/.5 B5/1 G#5/1"
for bar, t in TUNE.items():
    vel = 0.85 if bar < 17 else 0.92
    L.line(bar, 1, t, vel=vel)

# --- drums: driving, with the cymbals kept low ----------------------------------------------
D = drums.part
for b in range(1, 33):
    if b <= 12:
        D.bar(b, k="x...x.x.", s="..x...x.")
    elif b <= 16:
        D.bar(b, k="x.x.x.x.", s="..x...x.")
    else:
        D.bar(b, k="x..xx.x.", s="..x...x.")
    D.bar(b, h="x.x.x.x." if b < 17 else "xoxoxoxo", vel=0.45)
for b in (1, 17, 25):
    D.n(b, 1, 1, 49, 0.5)
for b in (4, 12, 16, 24, 32):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4)]
    D.bar(b, step=0.25, s="............xxXX" if b != 16 else "........xxxxXXXX")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/versus_d_loop.wav", loop=True)
