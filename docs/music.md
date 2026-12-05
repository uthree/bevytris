# Music

The game ships twenty-one pieces: six for versus, five for single play and
sprint, three each for zen and zen at top gravity, and two each for the menus
and the result screen. Each is an Ogg Vorbis file in `assets/music/`.

| File | Plays in | Title | Style |
| --- | --- | --- | --- |
| `title` | title screen and menus | First Light | quiet ambient (pad, guitar harmonics, vibraphone), D major, 72 BPM, 24-bar loop |
| `title_b` | title screen and menus | Snowfield | quiet ambient (muted-mallet ostinato, strings, piano), F major, 84 BPM, 24-bar loop |
| `solo` | single play and sprint | Quiet Columns | lo-fi hip-hop, F major, 80 BPM, swung, 24-bar loop |
| `solo_b` | single play and sprint | Window Seat | bossa nova, G major, 124 BPM, 32-bar loop |
| `solo_c` | single play and sprint | Corner Café | neo-soul (flute, warm guitar, finger bass), Eb major, 84 BPM, swung, 24-bar loop |
| `solo_d` | single play and sprint | Glass Garden | marimba and felt piano over a soft beat, D major, 96 BPM, 24-bar loop |
| `solo_e` | single play and sprint | Blue Hour Walk | soft clarinet and nylon guitar over a Latin groove, C major, 120 BPM, 24-bar loop |
| `zen` | zen | Still Water | ambient, Eb major, 64 BPM, 32-bar loop |
| `zen_b` | zen | Paper Lanterns | ambient (strings, harp, whistle), A major, 60 BPM, 32-bar loop |
| `zen_c` | zen | Morning Mist | ambient (choir, harp harmonics, cor anglais), F major, 58 BPM, 24-bar loop |
| `zen_peak` | zen once gravity tops out | Weightless | ambient with a soft pulse, Db major, 92 BPM, 24-bar loop |
| `zen_peak_b` | zen once gravity tops out | Orbit | music box over a pluck arpeggio, E major, 100 BPM, 24-bar loop |
| `zen_peak_c` | zen once gravity tops out | Lighthouse | marimba ostinato and hammered dulcimer over a light beat, Bb major, 96 BPM, 24-bar loop |
| `versus` | every match against an opponent | Overdrive Duel | rock, E minor, 168 BPM, 36-bar loop |
| `versus_b` | every match against an opponent | Red Zone | electronic, D minor, 150 BPM, 32-bar loop |
| `versus_c` | every match against an opponent | Iron Banner | orchestral (string ostinato, horn, trumpet, timpani), G minor, 160 BPM, 32-bar loop |
| `versus_d` | every match against an opponent | Full Throttle | fast anime rock (synth lead, power chords, piano), A major, 176 BPM, 32-bar loop |
| `versus_e` | every match against an opponent | Relay Rush | breakbeat with synth pluck and growl bass, F# minor, 160 BPM, 32-bar loop |
| `versus_f` | every match against an opponent | Crossfire Circuit | syncopated trumpet, piano and funk bass, B minor, 144 BPM, 32-bar loop |
| `result` | the result screen | Afterglow | two-bar brass fanfare, then an 8-bar loop in Bb major |
| `result_b` | the result screen | Encore | two-bar fanfare, then an 8-bar swing loop in F major |

## Playback

Each time the game enters a scene it picks one of that scene's pieces at
random. A scene with three or more never picks the piece it played last
time. Staying in the scene keeps the piece: a restart, or moving between
menus, does not reshuffle. The listening room (MUSIC) lists every piece
and plays the one chosen there. The list follows the selection when it
is taller than the window.

`src/music.rs` decodes every file on its own thread at startup and plays
them through one endless stream. The stream jumps from the loop end back
to the loop start, so the result fanfare plays once and the rest loops.
A change of piece starts the new one at once and fades the old one out
under it over 0.8 s.

The track list in `src/music.rs` holds the titles and the result fanfares'
intro lengths in stereo frames. The game takes each loop's end from the
decoded audio.

`BEVYTRIS_MUSIC_DEBUG=1` shows which piece is playing, where in the file
the playhead is, and the loop region.

## Rebuilding the pieces

The scores are Python files in `scripts/music/`, one per piece. Every
melody, bass line, voicing and drum pattern is written out by hand in them;
`lib.py` only serializes the notes, sets up the sounds, effects and mix, and
saves an Auris Studio project. Building needs Auris Studio's `auris` and
`auris-mcp` executables (set `AURIS` and `AURIS_MCP` if they are not on
`PATH`) and `ffmpeg` with libvorbis.

```sh
cd scripts/music
python versus.py /tmp/bevytris-music      # likewise every other score file
python export.py /tmp/bevytris-music ../../assets/music
```

`export.py` renders each project's loop region as a warmed cycle (the first
sample already carries the previous pass's reverb tail, so the loop has no
seam), joins the result fanfare in front of its loop with a 10 ms
crossfade, and encodes Vorbis at quality 4. It checks that the intro and
cycle add up to the exported length. If a fanfare's length changes, update
its intro frame count in `src/music.rs` to the loop start printed by `export.py`.

The projects are left in the output folder (`<name>/<name>.auris`) and can
be opened in Auris Studio for editing; rebuild from the scripts so the
scores stay the source of truth.

## Loudness

Each piece is mastered for its scene rather than to one level. Measured on
the shipped Ogg files (integrated loudness, sample peak): versus -15.6 LUFS /
-1.8 dBFS, versus_b -14.7 / -1.7, versus_c -15.5 / -1.0, versus_d -15.0 /
-1.1, result -15.4 / -1.0, result_b -15.9 / -3.1, title -19.6 / -6.9,
title_b -18.8 / -1.0, solo -17.6 / -0.8, solo_b -16.6 / -3.0, solo_c -17.0 /
-0.8, zen peak -17.7 / -2.1, zen_peak_b -17.3 / -1.3, zen_peak_c -18.3 /
-2.5, zen -18.3 / -3.7, zen_b -18.3 / -5.2, zen_c -18.4 / -4.0. The renders are limited to -1 dBTP;
Vorbis encoding lets a few peaks rise by up to 0.3 dB.

The four newest Ogg files measure as follows (integrated loudness and true
peak):

| File | Integrated loudness | True peak |
| --- | ---: | ---: |
| `solo_d` | -17.1 LUFS | -1.2 dBTP |
| `solo_e` | -17.3 LUFS | -3.8 dBTP |
| `versus_e` | -16.1 LUFS | -0.8 dBTP |
| `versus_f` | -14.8 LUFS | -0.8 dBTP |

## Sound effects

The sound effects in `assets/sfx/` are made the same way as the music, in
its palette: soft muted-mallet clicks for moving and locking pieces,
vibraphone and glockenspiel bells for line clears and rewards, kalimba for
the menus and the combo ladder, timpani and sub bass for impacts, and a
short trumpet-and-horn call for a win. Tonal effects are in C major.

`scripts/music/sfx.py` writes every effect as a short score in its own
two-bar slot of one Auris project, and the danger alarm as a separate
one-bar heartbeat loop. `sfx_export.py` renders the project, cuts each slot
to its length with a short fade, mixes to mono, peak-normalizes to -1 dBFS
and writes a low-passed twin into `muffled/` for the zone:

```sh
cd scripts/music
python sfx_export.py /tmp/bevytris-sfx ../../assets/sfx
```

Because every file is peak-normalized, the balance between effects lives in
the gain table of `src/audio.rs`.
