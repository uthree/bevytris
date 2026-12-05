"""Crossfire Circuit: syncopated brass and funk bass, B minor, 144 BPM, 32 bars."""

import sys

from lib import Song

song = Song("versus_f", 144, 32, "rnb_neo_soul")
head = ("i7", "i7", "VImaj7", "V7", "i7", "iv7", "VImaj7", "V7")
lift = ("IIImaj7", "VII", "iv7", "i7", "VImaj7", "iv7", "V7", "V7")
for start, title, chords in (
    (1, "Call and response", head),
    (9, "Breakout", lift),
    (17, "Return", head),
    (25, "Closing exchange", head),
):
    song.section(start, 8, title, "B minor", list(chords))

song.ret("Room", [
    ("auris.fx.reverb", {"room_size": 0.31, "damping": 0.61, "mix": 1.0, "pre_delay_ms": 12}),
    ("auris.fx.eq", {"hp_enabled": 1, "hp_freq": 250}),
], gain=-6)
horn = song.track("Trumpet", "Trumpet", gain=0, pan=0.12, sends=[("Room", -7)]).part
keys = song.track("Keys", "Bright piano", gain=0, pan=-0.24, sends=[("Room", -12)]).part
bass = song.track("Bass", "Finger bass", gain=0, preset="finger_bass").part
drums = song.track("Drums", "Dry drum kit", kind="drum", gain=-3).part
song.master_fx = [("auris.fx.limiter", {"input_db": 4, "ceiling_db": -1.2, "release_ms": 90})]

# The three-hit brass call leaves a beat for the piano's answer.
for bar, phrase in enumerate((
    "r/.5 F#5/.5 A5/.5 B5/.75 r/1.75",
    "r/1 A5/.5 F#5/.5 E5/.75 D5/.5 r/.75",
    "r/.5 E5/.5 F#5/.5 A5/.75 r/1.75",
    "G5/.5 F#5/.5 E5/.5 C#5/1 r/1.5",
    "r/.5 F#5/.5 A5/.5 B5/.75 r/.75 D6/.5 B5/.5",
    "A5/1 F#5/.5 E5/1 r/1.5",
    "r/.5 F#5/.5 A5/.5 D6/1 C#6/.5 A5/1",
    "G5/.5 E5/.5 C#5/.5 A#4/1 r/1.5",
    "r/.5 A5/.5 B5/.5 C#6/1.5 r/1",
    "B5/.75 A5/.25 G5/1 E5/1 r/1",
    "r/1 E5/.5 G5/.5 B5/1 r/1",
    "A5/1 F#5/1 D5/1 r/1",
    "r/.5 A5/.5 D6/.5 E6/1 D6/.5 A5/1",
    "G5/.75 E5/.25 B5/.5 G5/1 r/1.5",
    "r/.5 F#5/.5 G5/.5 A#5/1.5 C#6/.5 E6/.5",
    "F#6/1 D6/.5 C#6/.5 A#5/.75 r/1.25",
), 1):
    horn.line(bar, 1, phrase, vel=0.78, gate=0.82)
horn.copy_bars(1, 8, 17)
horn.copy_bars(5, 3, 25)
horn.line(28, 1, "A#5/.5 G5/.5 F#5/1 r/2", vel=0.73, gate=0.8)
horn.copy_bars(1, 3, 29)
horn.line(32, 1, "G5/.5 F#5/.5 E5/.5 C#5/.5 A#4/.75 r/1.25", vel=0.78, gate=0.8)

parts = {
    "i7": ("B1/.75 r/.25 F#2/.5 B2/.5 A2/.5 F#2/.5 D2/.5 F#2/.5", "A3 D4 F#4"),
    "VImaj7": ("G2/.75 r/.25 D3/.5 B2/.5 F#2/.5 G2/.5 B2/.5 D3/.5", "B3 D4 F#4"),
    "V7": ("F#2/.75 r/.25 C#3/.5 F#2/.5 E2/.5 F#2/.5 A#2/.5 C#3/.5", "A#3 C#4 E4"),
    "iv7": ("E2/.75 r/.25 B2/.5 E3/.5 D3/.5 B2/.5 G2/.5 D3/.5", "G3 B3 D4"),
    "IIImaj7": ("D2/1 A2/.5 C#3/.5 D3/1 A2/.5 F#2/.5", "A3 C#4 F#4"),
    "VII": ("A1/1 E2/.5 A2/.5 B2/.5 C#3/.5 E2/1", "A3 C#4 E4"),
}
for bar, chord in enumerate(head + lift + head * 2, 1):
    riff, voicing = parts[chord]
    bass.line(bar, 1, riff, vel=0.78, gate=0.83)
    for beat, length, velocity in ((1.25, 0.25, 0.53), (2.75, 0.25, 0.62), (4, 0.5, 0.67)):
        keys.chord(bar, beat, length, voicing, velocity)
    if bar in (4, 8, 12, 16, 20, 24, 28, 32):
        drums.bar(bar, step=0.25, k="X..x..x.X.......", s="....X......gX.gg",
                  h="o.g.o.g.o.g.o...", vel=0.83)
    else:
        drums.bar(bar, step=0.25, k="X..x....X.x...x.", s="....X..g....X...",
                  h="o.g.o.g.o.g.o.g.", vel=0.84)
    if 9 <= bar <= 16:
        drums.n(bar, 3.75, 0.25, 46, 0.49)

if __name__ == "__main__":
    print(song.build(sys.argv[1]))
