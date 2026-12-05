"""Render bevytris character dialogue to a staging directory with speech.cpp."""

import argparse
import base64
import json
import math
import subprocess
import sys
import tempfile
import wave
from array import array
from pathlib import Path

DIALOGUE = Path(__file__).resolve().parents[1] / "assets/characters/dialogue.json"
MODEL = "irodori-tts:q8_0"
CREDIT = "Irodori-TTS / Aratako"


class SpeechRequestError(RuntimeError):
    def __init__(self, request_id, error):
        super().__init__(f"{request_id}: {error['message']}")
        self.code = error["code"]
        self.option = error["option"]


def request(worker, message):
    worker.stdin.write(json.dumps(message) + "\n")
    worker.stdin.flush()
    chunks = []
    for line in worker.stdout:
        reply = json.loads(line)
        if reply["type"] == "error":
            raise SpeechRequestError(message["id"], reply["error"])
        if reply["type"] in {"fatal", "cancelled"}:
            raise RuntimeError(f"{message['id']}: {reply}")
        if reply.get("id") != message["id"]:
            raise RuntimeError(f"Unexpected worker response: {reply}")
        if reply["type"] == "chunk":
            chunks.append(base64.b64decode(reply["pcm"]))
        if reply["type"] == "end":
            pcm = b"".join(chunks)
            if message["type"] == "synthesize" and (
                reply["stop"] != "complete" or len(pcm) != reply["samples"] * 2
            ):
                raise RuntimeError(f"Incomplete audio for {message['id']}: {reply}")
            return pcm
    raise RuntimeError(f"speech worker stopped while processing {message['id']}")


def write_wave(path, pcm, rate):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path.with_suffix(".tmp")), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        output.writeframes(pcm)
    path.with_suffix(".tmp").replace(path)


def lines_for(profile, counts):
    lines = dict(profile["lines"])
    lines.update({f"count_{n:02}": f"{reading}。" for n, reading in enumerate(counts, 1)})
    return lines


def prepare_clip(pcm, rate, limit):
    """Remove idle padding, level the audible part, and taper the cut edges."""
    samples = array("h")
    samples.frombytes(pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    hop = rate // 100
    levels = []
    for start in range(0, len(samples), hop):
        frame = samples[start : start + hop]
        levels.append(math.sqrt(sum(value * value for value in frame) / len(frame)))
    loudest = max(levels, default=0)
    if loudest < 350:
        raise ValueError("silent or very faint audio")
    active = [index for index, rms in enumerate(levels) if rms >= max(100, loudest / 32)]
    start = max(0, active[0] * hop - rate * 25 // 1000)
    end = min(len(samples), (active[-1] + 1) * hop + rate * 55 // 1000)
    if not 0.12 <= (end - start) / rate <= limit:
        raise ValueError(f"unexpected trimmed duration: {(end - start) / rate:.2f}s")
    samples = samples[start:end]
    peak = max(abs(value) for value in samples)
    voiced = [rms for rms in levels if rms >= loudest / 5]
    rms = math.sqrt(sum(value * value for value in voiced) / len(voiced))
    gain = min(4096 / rms, 28200 / peak, 6)
    fade_in = rate // 200
    fade_out = rate // 80
    for index, value in enumerate(samples):
        envelope = min(1, index / fade_in, (len(samples) - 1 - index) / fade_out)
        samples[index] = round(value * gain * envelope)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples.tobytes()


def render_clip(worker, character, cue, text, profile, rate, seed_offset):
    count = cue.startswith("count_")
    seed = profile["seed"] * 1000 + seed_offset + profile.get("retakes", {}).get(cue, 0) * 10000
    limit = 1.4 if count else 3.8
    options = {
        "type": "synthesize",
        "id": f"{character}-{cue}",
        "text": text,
        "voice": character,
        "instructions": profile["delivery"],
    }
    if count:
        # The duration predictor can stretch isolated digits to match a slow reference.
        morae = sum(character not in "ゃゅょ。" for character in text)
        default_seconds = (0.68 + 0.10 * max(0, morae - 2)) * 1.05 / profile["speed"]
        options["seconds"] = profile.get("count_seconds", {}).get(cue, default_seconds)
    elif profile.get("fixed_pacing"):
        # A compact duration prevents slow references from adding words around short cues.
        estimated_morae = sum(
            1.8 if "\u4e00" <= letter <= "\u9fff" else 1
            for letter in text
            if letter not in "ゃゅょャュョ。、！？ "
        )
        options["seconds"] = min(3.5, (0.5 + 0.12 * estimated_morae) / profile["speed"])
    else:
        options["speed"] = profile["speed"]
    for attempt in range(3):
        options["seed"] = seed + attempt * 10000
        try:
            pcm = request(worker, options)
        except SpeechRequestError as error:
            if error.code != "out_of_range" or error.option != "speed":
                raise
            # Very short interjections can fall below Irodori's 0.5s floor.
            del options["speed"]
            options["seconds"] = 0.68
            pcm = request(worker, options)
        try:
            return prepare_clip(pcm, rate, limit)
        except ValueError as error:
            print(f"{character}/{cue} (take {attempt + 1}): {error}", flush=True)
    raise RuntimeError(f"No usable take for {character}/{cue}")


def render(worker, output, cast, counts, cues, force):
    ready = json.loads(worker.stdout.readline() or "{}")
    if ready.get("type") != "ready" or ready.get("protocol") != 4:
        raise RuntimeError(f"speech worker did not start with protocol 4: {ready}")
    rate = ready["model"]["sample_rate"]
    print(f"speech.cpp {ready['version']}, {rate} Hz", flush=True)
    for character, profile in cast.items():
        reference = (output / "references" / character).with_suffix(".wav").resolve()
        if not reference.exists():
            audio = request(
                worker,
                {
                    "type": "synthesize",
                    "id": f"{character}-reference",
                    "text": profile["reference"],
                    "voice": "none",
                    "instructions": profile["voice"],
                    "seed": profile["seed"],
                    "steps": 40,
                },
            )
            write_wave(reference, audio, rate)
            print(f"{character}: generated voice reference", flush=True)
        request(
            worker,
            {"type": "add_voice", "id": f"{character}-add", "name": character, "path": str(reference)},
        )
        for number, (name, text) in enumerate(lines_for(profile, counts).items(), 1):
            if cues and name not in cues:
                continue
            path = output / character / "voices" / f"{name}.wav"
            if path.exists() and not force:
                continue
            spoken = profile.get("spoken", {}).get(name, text)
            voice = render_clip(worker, character, name, spoken, profile, rate, number)
            write_wave(path, voice, rate)
            print(f"{character}/{name}: {len(voice) / (rate * 2):.2f}s", flush=True)


def install(output, cast, counts):
    """Check every staged clip before replacing any of the shipped WAVs."""
    packs = []
    for character, profile in cast.items():
        pack = DIALOGUE.parent / character
        paths = [output / character / "voices" / f"{cue}.wav" for cue in lines_for(profile, counts)]
        for path in paths:
            with wave.open(str(path), "rb") as clip:
                if (
                    (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) != (1, 2, 48000)
                    or not 0.12 <= clip.getnframes() / 48000 <= 3.8
                    or clip.getcomptype() != "NONE"
                ):
                    raise ValueError(f"Invalid game voice clip: {path}")
        metadata_path = pack / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        # The normalized clips are louder than the previous shipped recordings.
        metadata.update(flavor=profile["flavor"], author=CREDIT, voice_gain=0.70)
        packs.append((pack, paths, metadata_path, metadata))
    for pack, paths, metadata_path, metadata in packs:
        for source in paths:
            target = pack / "voices" / source.name
            pending = target.with_suffix(".tmp")
            pending.write_bytes(source.read_bytes())
            pending.replace(target)
        pending = metadata_path.with_suffix(".tmp")
        pending.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        pending.replace(metadata_path)
        print(f"{pack.name}: installed {len(paths)} clips and updated metadata", flush=True)


def build(args, output, cast, counts):
    need_render = args.force or any(
        not (output / character / "voices" / f"{cue}.wav").exists()
        for character, profile in cast.items()
        for cue in (args.cue or lines_for(profile, counts))
    )
    if need_render:
        command = [args.speech, "worker", MODEL, "--steps", "20", "--no-warmup"]
        if args.device:
            command.extend(("--device", args.device))
        with subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"
        ) as worker:
            try:
                render(worker, output, cast, counts, set(args.cue), args.force)
            finally:
                worker.stdin.close()
        if worker.returncode:
            raise SystemExit(worker.returncode)
    if args.install:
        install(output, cast, counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speech", default="speech", help="speech.cpp executable")
    parser.add_argument("--device", help="speech.cpp device, as listed by speech devices")
    parser.add_argument("--output", type=Path, help="staging directory")
    parser.add_argument("--install", action="store_true", help="also replace the shipped WAVs")
    parser.add_argument("--character", action="append", default=[], help="one pack ID (repeatable)")
    parser.add_argument("--cue", action="append", default=[], help="one WAV stem (repeatable)")
    parser.add_argument("--force", action="store_true", help="replace existing staged clips")
    args = parser.parse_args()
    if args.output is None and not args.install:
        parser.error("provide --output for staging or --install to build and install")
    if args.install and args.cue:
        parser.error("--install requires a complete set of cues")
    dialogue = json.loads(DIALOGUE.read_text(encoding="utf-8"))
    cast = dialogue["cast"]
    if args.character:
        unknown = set(args.character) - cast.keys()
        if unknown:
            parser.error(f"unknown pack IDs: {', '.join(sorted(unknown))}")
        cast = {key: value for key, value in cast.items() if key in args.character}
    counts = dialogue["counts"]
    known_cues = {cue for profile in cast.values() for cue in lines_for(profile, counts)}
    unknown = set(args.cue) - known_cues
    if unknown:
        parser.error(f"unknown cues: {', '.join(sorted(unknown))}")
    if args.output is not None:
        build(args, args.output, cast, counts)
    else:
        with tempfile.TemporaryDirectory(prefix="bevytris-voices-") as output:
            build(args, Path(output), cast, counts)


if __name__ == "__main__":
    main()
