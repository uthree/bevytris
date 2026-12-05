"""Glass Garden: marimba and felt piano over a soft beat, D major, 96 BPM, 24 bars."""

import sys

from lib import Song

song = Song("solo_d", 96, 24, "hip_hop_lofi")
theme = ("Imaj7", "iii7", "IVmaj7", "ii7", "vi7", "IVmaj7", "ii7", "V7")
middle = ("vi7", "iii7", "IVmaj7", "Imaj7", "ii7", "IVmaj7", "Imaj7", "V7")
for start, title, chords in (
    (1, "Glass garden", theme),
    (9, "Under the canopy", middle),
    (17, "Open air", theme),
):
    song.section(start, 8, title, "D major", list(chords))

song.ret("Room", [
    ("auris.fx.reverb", {"room_size": 0.38, "damping": 0.68, "mix": 1.0, "pre_delay_ms": 12}),
    ("auris.fx.eq", {"hp_enabled": 1, "hp_freq": 250}),
], gain=-7)
lead = song.track("Lead", "Marimba", gain=2, pan=0.14, sends=[("Room", -6)]).part
keys = song.track("Keys", "Felt piano", gain=5, pan=-0.2, sends=[("Room", -9)],
                  preset="electric_piano_soul").part
bass = song.track("Bass", "Upright bass", gain=-2, preset="finger_bass").part
drums = song.track("Drums", "Dry drum kit", kind="drum", gain=-5,
                   fx=[("auris.fx.eq", {"lp_enabled": 1, "lp_freq": 7400})]).part
song.master_fx = [("auris.fx.limiter", {"input_db": 4, "ceiling_db": -1.4, "release_ms": 130})]

# The two short notes pick up into a held A. The answer rests on F-sharp.
for bar, phrase in enumerate((
    "r/.5 E5/.5 F#5/.5 A5/1.5 r/1",
    "G#5/.5 F#5/1 E5/.5 C#5/1 r/1",
    "r/.5 F#5/.5 A5/.5 B5/1.5 A5/.5 F#5/.5",
    "E5/1.5 G5/.5 F#5/1 r/1",
    "r/1 C#5/.5 E5/.5 F#5/1.5 r/.5",
    "A5/1 B5/.5 A5/.5 F#5/1 r/1",
    "r/.5 G5/.5 A5/.5 B5/.5 E5/1 r/1",
    "r/.5 G5/.5 E5/.5 C#5/1.5 r/1",
    "r/1 E5/.5 D5/.5 C#5/1.5 r/.5",
    "r/2 A4/1 C#5/1",
    "D5/1.5 F#5/.5 A5/1 r/1",
    "F#5/1 D5/1 E5/.5 F#5/.5 r/1",
    "r/1 E5/.5 F#5/.5 G5/1.5 r/.5",
    "r/1 A5/.5 G5/.5 F#5/1 D5/1",
    "r/.5 C#5/.5 E5/.5 F#5/1.5 A5/1",
    "G5/1 E5/.5 C#5/.5 r/2",
), 1):
    lead.line(bar, 1, phrase, vel=0.68, gate=0.87)
lead.copy_bars(1, 6, 17)
lead.line(23, 1, "r/.5 G5/.5 A5/.5 D6/1.5 B5/.5 A5/.5", vel=0.7, gate=0.88)
lead.line(24, 1, "G5/1 E5/.5 C#5/.5 r/2", vel=0.65, gate=0.87)

voicings = {
    "Imaj7": ("D2", "A2", "F#3 A3 C#4 E4"),
    "iii7": ("F#2", "C#3", "E3 A3 C#4 F#4"),
    "IVmaj7": ("G2", "D3", "F#3 B3 D4 A4"),
    "ii7": ("E2", "B2", "G3 B3 D4 F#4"),
    "vi7": ("B1", "F#2", "D3 A3 C#4 F#4"),
    "V7": ("A1", "E2", "G3 C#4 E4 B4"),
}
for bar, chord in enumerate(theme + middle + theme, 1):
    root, fifth, voicing = voicings[chord]
    keys.chord(bar, 1, 2.5, voicing, 0.54)
    keys.chord(bar, 3.75, 0.9, voicing, 0.42)
    if bar in (9, 10, 11, 12):
        bass.line(bar, 1, f"{root}/2.5 r/1.5", vel=0.7)
        continue
    bass.line(bar, 1, f"{root}/1.75 r/.75 {fifth}/.75 {root}/.75", vel=0.73, gate=0.87)
    drums.bar(bar, k="X....o..", rim="..o...x.", h=".g.g.g.o", vel=0.67)

if __name__ == "__main__":
    print(song.build(sys.argv[1]))
