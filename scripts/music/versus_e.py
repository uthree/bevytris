"""Relay Rush: F-sharp minor breakbeat, 160 BPM, 32 bars."""

import sys

from lib import Song

song = Song("versus_e", 160, 32, "dance_electronic")
relay = ("i", "VI", "III", "VII", "i", "VI", "iv", "V")
breakdown = ("VI", "VII", "i", "i", "iv", "VI", "VII", "V")
for start, title, chords in (
    (1, "Relay", relay),
    (9, "Break", breakdown),
    (17, "Overtake", relay),
    (25, "Final lap", relay),
):
    song.section(start, 8, title, "F# minor", list(chords))

song.ret("Room", [
    ("auris.fx.reverb", {"room_size": 0.28, "damping": 0.64, "mix": 1.0, "pre_delay_ms": 12}),
    ("auris.fx.eq", {"hp_enabled": 1, "hp_freq": 250}),
], gain=-6)
lead = song.track("Lead", "Synth Pluck", gain=0, sends=[("Room", -6)]).part
stabs = song.track("Stabs", "SuperSaw", gain=-7, pan=-0.17, sends=[("Room", -11)],
                   fx=[("auris.fx.eq", {"hp_enabled": 1, "hp_freq": 220})]).part
bass = song.track("Bass", "Growl Bass", gain=1, preset="synth_bass_tight").part
drums = song.track("Drums", "EDM Kit", kind="drum", gain=-4).part
song.master_fx = [("auris.fx.limiter", {"input_db": 2, "ceiling_db": -1.2, "release_ms": 85})]

# A short repeated-note pickup leaps to C-sharp, then comes back down by step.
for bar, phrase in enumerate((
    "F#5/.5 F#5/.25 r/.25 A5/.5 C#6/1 r/.5 B5/.5 A5/.5",
    "F#5/1.5 E5/.5 C#5/.75 r/1.25",
    "E5/.5 E5/.25 r/.25 G#5/.5 B5/1 r/.5 C#6/.5 B5/.5",
    "G#5/1.5 F#5/.5 E5/1 r/1",
    "F#5/.5 F#5/.25 r/.25 A5/.5 C#6/1 r/.5 E6/.5 C#6/.5",
    "A5/1 E5/.5 F#5/.5 A5/1 r/1",
    "B5/.75 A5/.25 F#5/.5 D5/1 F#5/.5 A5/1",
    "G#5/.75 E#5/.25 C#5/1 r/2",
    "r/.5 C#5/1.5 A4/1 r/1",
    "B4/1.5 G#4/.5 B4/1 r/1",
    "r/.5 C#5/1 A4/.5 F#4/1 r/1",
    "r/2 F#4/.5 A4/.5 C#5/.5 E5/.5",
    "F#5/1.5 D5/.5 A4/1 r/1",
    "r/1 E5/1 F#5/.75 E5/.25 C#5/1",
    "B4/.5 B4/.25 r/.25 E5/.5 G#5/1 r/1.5",
    "G#5/.75 E#5/.25 C#5/1 r/1 F#5/.5 E#5/.5",
), 1):
    lead.line(bar, 1, phrase, vel=0.81, gate=0.84)
lead.copy_bars(1, 8, 17)
lead.copy_bars(1, 4, 25)
for bar, phrase in enumerate((
    "F#5/.5 F#5/.25 r/.25 A5/.5 C#6/.5 E6/.5 F#6/1.5",
    "E6/1 C#6/.5 A5/.5 F#5/1.5 r/.5",
    "D6/1 A5/.5 F#5/.5 B5/1.5 r/.5",
    "G#5/1 E#5/.5 C#5/.5 r/2",
), 29):
    lead.line(bar, 1, phrase, vel=0.83, gate=0.86)

voicings = {
    "i": ("F#2", "C#3", "A3 C#4 F#4"),
    "VI": ("D2", "A2", "A3 D4 F#4"),
    "III": ("A1", "E2", "A3 C#4 E4"),
    "VII": ("E2", "B2", "G#3 B3 E4"),
    "iv": ("B1", "F#2", "B3 D4 F#4"),
    "V": ("C#2", "G#2", "G#3 C#4 E#4"),
}
for bar, chord in enumerate(relay + breakdown + relay * 2, 1):
    root, fifth, voicing = voicings[chord]
    if 9 <= bar <= 12:
        stabs.chord(bar, 1.5, 2.75, voicing, 0.44)
        bass.line(bar, 1, f"{root}/2 r/2", vel=0.65)
        drums.bar(bar, k="X.......", h="..g...g.", vel=0.69)
        continue
    bass.line(bar, 1, f"{root}/.75 r/.25 {root}/.5 r/.5 r/.5 {fifth}/.5 {root}/.75 r/.25",
              vel=0.81, gate=0.89)
    for beat, length, velocity in ((1.75, 0.4, 0.65), (2.5, 0.35, 0.5), (4, 0.6, 0.62)):
        stabs.chord(bar, beat, length, voicing, velocity)
    drums.bar(bar, k="X.x..x..", s="..X...X.", h=".o.g.o..", oh=".......x", vel=0.86)
    if bar in (8, 16, 24, 32):
        drums.n(bar, 4.75, 0.2, 38, 0.51)
    if bar in (17, 25):
        drums.n(bar, 1, 0.5, 49, 0.61)

if __name__ == "__main__":
    print(song.build(sys.argv[1]))
