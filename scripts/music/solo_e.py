"""Blue Hour Walk: clarinet over a gentle Latin groove, C major, 120 BPM, 24 bars."""

import sys

from lib import Song

song = Song("solo_e", 120, 24, "latin")
theme = ("Imaj7", "vi7", "ii7", "V7", "iii7", "vi7", "ii7", "V7")
middle = ("IVmaj7", "iii7", "vi7", "III7", "vi7", "IVmaj7", "ii7", "V7")
for start, title, chords in (
    (1, "Evening walk", theme),
    (9, "Side street", middle),
    (17, "Back on the avenue", theme),
):
    song.section(start, 8, title, "C major", list(chords))

song.ret("Room", [
    ("auris.fx.reverb", {"room_size": 0.36, "damping": 0.63, "mix": 1.0, "pre_delay_ms": 18}),
    ("auris.fx.eq", {"hp_enabled": 1, "hp_freq": 250}),
], gain=-7)
lead = song.track("Lead", "Soft clarinet", gain=-14, pan=0.12, sends=[("Room", -6)]).part
guitar = song.track("Guitar", "Nylon guitar", gain=1, pan=-0.27, sends=[("Room", -10)]).part
bass = song.track("Bass", "Upright bass", gain=-2, preset="finger_bass").part
drums = song.track("Drums", "Natural drum kit", kind="drum", gain=-7).part
song.master_fx = [("auris.fx.limiter", {"input_db": 3, "ceiling_db": -1.4, "release_ms": 135})]

# An up-fourth pickup relaxes into a descending answer in the next bar.
for bar, phrase in enumerate((
    "r/.5 E5/.5 A5/1 G5/.5 E5/1.5",
    "C5/1 E5/.5 G5/.5 E5/1 r/1",
    "r/.5 F5/.5 C6/1 A5/.5 F5/1.5",
    "D5/1 F5/.5 E5/.5 D5/1 B4/.5 r/.5",
    "r/.5 E5/.5 A5/1 B5/.5 G5/1.5",
    "C6/1 E5/.5 G5/.5 A5/1 r/1",
    "r/.5 F5/.5 E5/.5 D5/1 A4/1 r/.5",
    "B4/.5 D5/.5 F5/.5 D5/.5 r/2",
    "A4/1 C5/1 E5/1 F5/1",
    "G5/1.5 E5/.5 D5/1 r/1",
    "r/.5 C5/.5 E5/.5 G5/.5 A5/1.5 r/.5",
    "G#5/1.5 F5/.5 E5/1 B4/1",
    "C5/1 r/.5 E5/.5 A5/1 C6/1",
    "D6/1.5 C6/.5 A5/1 G5/1",
    "F5/1 A5/.5 C6/.5 D5/1 F5/1",
    "E5/.5 D5/.5 B4/1 r/2",
), 1):
    lead.line(bar, 1, phrase, vel=0.68, gate=0.9)
lead.copy_bars(1, 6, 17)
lead.line(23, 1, "r/.5 F5/.5 A5/.5 C6/1 A5/1 F5/.5", vel=0.7, gate=0.9)
lead.line(24, 1, "E5/.5 D5/.5 B4/1 r/2", vel=0.66, gate=0.9)

voicings = {
    "Imaj7": ("C2", "G2", "G3 B3 E4"),
    "vi7": ("A1", "E2", "G3 C4 E4"),
    "ii7": ("D2", "A2", "A3 C4 F4"),
    "V7": ("G2", "D3", "B3 F4 A4"),
    "iii7": ("E2", "B2", "G3 B3 D4"),
    "IVmaj7": ("F2", "C3", "A3 C4 E4"),
    "III7": ("E2", "B2", "G#3 B3 D4"),
}
for bar, chord in enumerate(theme + middle + theme, 1):
    root, fifth, voicing = voicings[chord]
    first = 1.5 if bar % 2 else 1.75
    guitar.chord(bar, first, 0.8, voicing, 0.57)
    guitar.chord(bar, 2.75, 0.45, voicing, 0.47)
    if bar not in (8, 16, 24):
        guitar.chord(bar, 4.25, 0.55, voicing, 0.53)
    bass.line(bar, 1, f"{root}/1.5 r/.5 {fifth}/1.5 r/.5", vel=0.72, gate=0.95)
    if 9 <= bar <= 12:
        drums.bar(bar, rim=".....g..", h=".g...g..", vel=0.56)
    else:
        drums.bar(bar, k="o...g...", rim="...o..g.", h=".g.o.g.o", vel=0.7)

if __name__ == "__main__":
    print(song.build(sys.argv[1]))
