"""VERSUS C "Iron Banner" — the third battle theme. G minor, 160 BPM,
32-bar loop (48 s). Orchestral: a driving string ostinato in 3+3+2,
chugging cellos, timpani, a horn tune and a trumpet hook over a kit that
keeps its cymbals down.

Ostinato(1-4) -> A(5-12, horn) -> B(13-20, trumpet hook) -> Bridge(21-24,
strings and toms) -> Final(25-32, the hook with choir).
"""
from lib import Song, P

s = Song("versus_c", 160, 32, "orchestral")
OST = ["Gm", "Gm", "Eb", "F"]
A = ["Gm", "Eb", "F", "Gm", "Cm", "Eb", "D", "D"]
B = ["Eb", "F", "Gm", "Bb", "Eb", "F", "D", "D"]
BR = ["Cm", "Cm", "D", "D"]
PLAN = OST + A + B + BR + B
RN = {"Gm": "i", "Eb": "bVI", "F": "bVII", "Bb": "bIII", "Cm": "iv", "D": "V"}
s.section(1, 4, "Ostinato", "G minor", [RN[c] for c in OST])
s.section(5, 8, "A", "G minor", [RN[c] for c in A])
s.section(13, 8, "B", "G minor", [RN[c] for c in B])
s.section(21, 4, "Bridge", "G minor", [RN[c] for c in BR])
s.section(25, 8, "Final", "G minor", [RN[c] for c in B])

s.ret("Hall", [("auris.fx.reverb", dict(room_size=0.7, damping=0.5, mix=1.0, pre_delay_ms=20)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=250))], gain=-4)

hp = lambda f: ("auris.fx.eq", dict(hp_enabled=1, hp_freq=f))
horn = s.track("Lead", "French horn", gain=-3, pan=-0.1, perf=dict(humanize=0.2), sends=[("Hall", -6)])
tpt = s.track("Trumpet", "Trumpet", gain=-5, pan=0.1, perf=dict(humanize=0.2), sends=[("Hall", -6)])
strings = s.track("Strings", "String section", gain=0, sends=[("Hall", -8)], fx=[hp(120)])
choir = s.track("Choir", "Mixed choir", gain=-10, sends=[("Hall", -4)], fx=[hp(150)])
cello = s.track("Bass", "Cello", gain=0, sends=[("Hall", -12)])
timp = s.track("Timpani", "Timpani", gain=-2, sends=[("Hall", -8)])
drums = s.track("Drums", "Natural drum kit", kind="drum", gain=-4, sends=[("Hall", -14)],
                fx=[("auris.fx.eq", dict(hs_enabled=1, hs_freq=5000, hs_gain=-5)),
                    ("auris.fx.compressor", dict(threshold_db=-16, ratio=3, attack_ms=15, release_ms=120, makeup_db=2))])
s.master_fx = [("auris.fx.compressor", dict(threshold_db=-12, ratio=2, attack_ms=20, release_ms=150, knee_db=8)),
               ("auris.fx.limiter", dict(input_db=2.5, ceiling_db=-1.0, release_ms=80))]

# root, fifth, third for the ostinato; roots for the cellos and timpani
TONE = {"Gm": ("G3", "D4", "Bb3"), "Eb": ("Eb3", "Bb3", "G3"), "F": ("F3", "C4", "A3"),
        "Bb": ("Bb3", "F4", "D4"), "Cm": ("C4", "G4", "Eb4"), "D": ("D4", "A4", "F#4")}
LOW = {"Gm": "G2", "Eb": "Eb2", "F": "F2", "Bb": "Bb2", "Cm": "C2", "D": "D2"}
TIMP = {"Gm": "G2", "Eb": "Eb2", "F": "F2", "Bb": "Bb2", "Cm": "C2", "D": "D2"}
CHOIR = {"Gm": "Bb3 D4 G4", "Eb": "Bb3 Eb4 G4", "F": "A3 C4 F4", "Bb": "Bb3 D4 F4", "D": "A3 D4 F#4"}

for i, ch in enumerate(PLAN):
    bar = 1 + i
    r, f, t = TONE[ch]
    # 3+3+2: the accents fall on 1, 2& and 4
    for k, p in enumerate([r, r, f, r, t, r, f, r]):
        strings.part.n(bar, 1 + k * 0.5, 0.45, p, 0.8 if k in (0, 3, 6) else 0.55)
    lo = LOW[ch]
    if 21 <= bar <= 24:
        cello.part.n(bar, 1, 4, lo, 0.7)
    else:
        cello.part.line(bar, 1, f"{lo}/1.5 {lo}/1.5 {lo}/1", vel=0.8)
    if bar >= 25:
        choir.part.chord(bar, 1, 4, CHOIR[ch], 0.6)
    if bar % 2 == 1 or bar in (12, 20, 32):
        timp.part.n(bar, 1, 1, TIMP[ch], 0.85)
# timpani pick-ups into the hook and the final
for bar in (12, 24):
    timp.part.line(bar, 3, "D2/.5 D2/.5 D2/.5 D2/.5", vel=0.8)

# --- horn (hand-written tune) ----------------------------------------------------------
H = horn.part
for i, t in enumerate([
    "D4/1.5 G4/.5 A4/1 Bb4/1",
    "C5/1.5 Bb4/.5 G4/2",
    "A4/1.5 C5/.5 F5/1 Eb5/1",
    "D5/3 r/1",
    "Eb5/1.5 D5/.5 C5/1 G4/1",
    "Bb4/1.5 C5/.5 Eb5/1 G5/1",
    "F#5/2 D5/1 A4/1",
    "F#4/1 A4/1 D5/2",
]):
    H.line(5 + i, 1, t, vel=0.8)
# bridge: long notes over the strings
for i, t in enumerate(["G4/4", "Eb4/4", "F#4/4", "A4/4"]):
    H.line(21 + i, 1, t, vel=0.7)

# --- trumpet hook --------------------------------------------------------------------------
HOOK = [
    "G5/1 Bb5/1 Eb6/1.5 D6/.5",
    "C6/1 A5/1 F5/2",
    "Bb5/.5 C6/.5 D6/1.5 Bb5/.5 G5/1",
    "F5/1 Bb5/1 D6/2",
    "G5/1 Bb5/1 Eb6/1.5 F6/.5",
    "Eb6/1 D6/1 C6/1 A5/1",
    "D6/1.5 C6/.5 A5/1 F#5/1",
]
T = tpt.part
for start, last in ((13, "F#5/2 A5/2"), (25, "D6/2 r/2")):
    for i, t in enumerate(HOOK):
        T.line(start + i, 1, t, vel=0.88 if start == 13 else 0.92)
    T.line(start + 7, 1, last, vel=0.9)
# the horn doubles the final hook an octave down
for x in list(T.notes):
    if x["bar"] >= 25:
        H.n(x["bar"], x["beat"], x["length_beats"], x["pitch"] - 12, x["velocity"] * 0.8)

# --- drums: kick and snare carry it; one soft crash per section ----------------------------
D = drums.part
for b in range(1, 33):
    if b <= 4:
        D.bar(b, k="x..x..x.")
    elif b <= 12:
        D.bar(b, k="x..x..x.", s="....x...")
    elif 21 <= b <= 24:
        D.bar(b, step=0.5, t2="x..x..x.", t3="....x...", vel=0.8)
    else:
        D.bar(b, k="x..x..x.", s="..x...x.")
        D.bar(b, h="x.x.x.x.", vel=0.45)
for b in (1, 13, 25):
    D.n(b, 1, 1, 49, 0.5)
for b in (12, 20, 32):
    D.notes = [x for x in D.notes if not (x["bar"] == b and x["beat"] >= 4)]
    D.bar(b, step=0.25, s="............xxXX")

if __name__ == "__main__":
    import sys
    from lib import render
    out = sys.argv[1]
    path = s.build(out)
    render(path, f"{out}/versus_c_loop.wav", loop=True)
