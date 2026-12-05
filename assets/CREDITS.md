# Third-party asset credits

## Music

The seventeen pieces in `assets/music/` were composed for this project and
rendered with Auris Studio from the scores in `scripts/music/`. They are
covered by the repository's own license. (From 0.4.0 to 0.7.0 the BGM was
generated at runtime by an algorithmic composer instead.)

## Sound effects (`assets/sfx/`)

The sound effects were made for this project the same way: written as
short scores in `scripts/music/sfx.py`, rendered with Auris Studio and cut
by `scripts/music/sfx_export.py`. They are covered by the repository's own
license. `assets/sfx/muffled/*.wav` are low-passed copies played while the
zone super move stops time.

(Earlier releases used CC0 music by **Juhani Junkala** (SubspaceAudio) and
**SketchyLogic** from OpenGameArt, removed in 0.4.0, and CC0 sound effects
by **Juhani Junkala** and **Kenney**, replaced after 0.7.0.)

## Images (`assets/images/`)

**"Space Background"** by **Westbeam**

- Source: https://opengameart.org/content/space-background-1
- License: **CC0 / WTFPL** (author: "No GPL or CC-License. Published under
  the terms of the WTFPL.")
- File: `space_bg.png` (original `back_3.png`, unchanged)

## Font (`assets/fonts/`)

**Misaki Font (美咲フォント)** — 8x8 Japanese pixel font

- © 2002-2021 **Num Kadoma** (門真なむ)
- Source: https://littlelimit.net/misaki.htm
- File: `misaki_gothic_2nd.ttf` (美咲ゴシック第2, unchanged; embedded into
  the binary at build time and used as the game-wide default font)
- License (from the distribution): "These fonts are free software.
  Unlimited permission is granted to use, copy, and distribute them,
  with or without modification, either commercially or noncommercially.
  THESE FONTS ARE PROVIDED 'AS IS' WITHOUT WARRANTY."

Bevy's bundled default font (a **Fira Mono** subset © Mozilla Foundation,
**SIL OFL 1.1**) remains embedded in the engine as a fallback.

## Character packs (`assets/characters/`)

Six original character packs ship with the game. Each pack's `SOURCE.md`
records how its art and voices were made, and its `metadata.json` gives
the voice credit shown in the picker.

### Voices — Irodori-TTS

The voices were designed from written descriptions with the
[Irodori-TTS v4.1 Small][irodori] model by Aratako, using the Q8_0 GGUF
conversion and [speech.cpp][speechcpp]. Each character's reference voice
was generated from text with the same model. The game distributes the WAVs.

[Dialogue and voice descriptions](characters/dialogue.json) accompany the packs.

[irodori]: https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small
[speechcpp]: https://github.com/nyosegawa/speech.cpp

### Art

The art was generated for the project with ChatGPT and carries this
repository's licence.

The two placeholder packs that used to sit here, `alice` and `bob`, are
gone: they existed so the loading and layout code had something to point at
before real characters existed, and there are six real ones now. The
hostile fixtures that tested the loader's defences outlived them and live
in `scripts/make_broken_characters.sh`.

## Everything else

Particle/glow textures and other visuals, plus the synthesized
zone-activation boom (`sfx/zone_boom.wav`), are generated procedurally by
code from this repository and carry the repository license.
