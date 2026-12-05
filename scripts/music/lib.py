"""Serialize hand-authored scores into Auris projects, then render them.

Every pitch, onset, length and velocity in the score files is written by
hand; this module only turns the compact notation into edit_notes calls,
sets up tracks, sounds, effects and mix, and renders.
"""
import json, os, re, shutil, subprocess, sys
from mcp import Client

ROOT = os.path.dirname(os.path.abspath(__file__))
AURIS = os.environ.get("AURIS", "auris")
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def P(name):
    """'C4' -> 60, 'F#3' -> 54, 'Bb2' -> 46; ints pass through."""
    if isinstance(name, int):
        return name
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name)
    if not m:
        raise ValueError(name)
    n = NOTE[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]
    return 12 * (int(m[3]) + 1) + n


def pos(bar, beat, add):
    """Advance (bar, beat) by `add` beats in 4/4."""
    b = (beat - 1) + add
    return bar + int(b // 4), 1 + (b % 4)


class Part:
    def __init__(self):
        self.notes = []

    def n(self, bar, beat, length, pitch, vel=0.75):
        self.notes.append(dict(bar=bar, beat=round(beat, 4), length_beats=round(length, 4),
                               pitch=P(pitch), velocity=round(vel, 3)))
        return self

    def line(self, bar, beat, text, vel=0.75, gate=1.0):
        """Sequential tokens 'pitch/len[@vel]'; 'r/len' is a rest.
        Pitch may be a chord 'C4+E4+G4'. len in beats ('.5', '1.5', '1/3')."""
        for tok in text.split():
            p, rest = tok.split("/", 1)
            v = vel
            if "@" in rest:
                rest, vv = rest.split("@")
                v = float(vv)
            if "_" in rest:  # a/b written as a_b to avoid clashing with '/'
                a, b = rest.split("_")
                ln = float(a) / float(b)
            else:
                ln = float(rest)
            if p != "r":
                for q in p.split("+"):
                    self.n(bar, beat, ln * gate, q, v)
            bar, beat = pos(bar, beat, ln)
        return bar, beat

    def chord(self, bar, beat, length, pitches, vel=0.6):
        for q in pitches.split() if isinstance(pitches, str) else pitches:
            self.n(bar, beat, length, q, vel)
        return self

    def grid(self, bar, pattern, pitch, step=0.5, vel=None, length=None):
        """pattern chars: X=1.0 x=.85 o=.6 g=.35 (ghost) '.'=rest, '|' ignored."""
        levels = {"X": 1.0, "x": 0.85, "o": 0.6, "g": 0.35}
        i = 0
        for ch in pattern.replace("|", "").replace(" ", ""):
            if ch in levels:
                b, bt = pos(bar, 1, i * step)
                self.n(b, bt, length or step, pitch, (vel or 1.0) * levels[ch])
            i += 1
        return self

    def shift(self, octaves):
        for x in self.notes:
            x["pitch"] += 12 * octaves
        return self

    def copy_bars(self, src, bars, dst):
        """Copy the notes in [src, src+bars) to start at dst."""
        for x in list(self.notes):
            if src <= x["bar"] < src + bars:
                y = dict(x)
                y["bar"] = x["bar"] - src + dst
                self.notes.append(y)
        return self


DRUM = dict(k=36, rim=37, s=38, cl=39, h=42, ph=44, oh=46, t3=41, t2=45, t1=48, c=49, r=51, c2=57, rb=53, tom=47)


class Drums(Part):
    def bar(self, bar, step=0.5, vel=1.0, **lanes):
        for k, pat in lanes.items():
            self.grid(bar, pat, DRUM[k], step=step, vel=vel, length=step)
        return self


class Track:
    def __init__(self, name, sound, lib="Auris", kind="instrument", gain=0.0, pan=0.0,
                 fx=(), preset=None, perf=None, sends=()):
        self.name, self.sound, self.lib, self.kind = name, sound, lib, kind
        self.gain, self.pan, self.fx = gain, pan, list(fx)
        self.preset, self.perf, self.sends = preset, perf, list(sends)
        self.part = Drums() if kind == "drum" else Part()


class Song:
    def __init__(self, name, tempo, bars, genre, usage="loop_bgm", loop=None):
        self.name, self.tempo, self.bars = name, tempo, bars
        self.genre, self.usage = genre, usage
        self.loop = loop or (1, bars)  # (start_bar, bars)
        self.harmony = []  # (start_bar, bars, key, chords, section)
        self.tracks = []
        self.returns = []  # (name, [(fx, params)], gain)
        self.master_fx = []

    def track(self, *a, **k):
        t = Track(*a, **k)
        self.tracks.append(t)
        return t

    def section(self, start, bars, label, key, chords):
        self.harmony.append((start, bars, key, chords, label))

    def ret(self, name, fx, gain=0.0):
        self.returns.append((name, fx, gain))

    # ------------------------------------------------------------------
    def build(self, outdir):
        proj_dir = os.path.join(outdir, self.name)
        if os.path.exists(proj_dir):
            shutil.rmtree(proj_dir)
        c = Client()
        self.c = c
        r = c.call("create_project", {"output": os.path.join(outdir, self.name + ".auris").replace("\\", "/"),
                                     "tempo": self.tempo, "meter": "4/4"})
        P_ = r["project"]
        self.path = P_
        chk(c.call("edit_timeline", {"project": P_, "operation": {"kind": "set_style", "genre": self.genre, "usage": self.usage}}))
        for start, bars, key, chords, label in self.harmony:
            chk(c.call("edit_harmony", {"project": P_, "start_bar": start, "bars": bars, "key": key,
                                        "chords": chords, "section": label}))
        specs = []
        for t in self.tracks:
            kind = "bus" if t.kind == "bus" else t.kind
            specs.append({"name": t.name, "kind": kind,
                          "clip": {"start_bar": 1, "bars": self.bars, "name": t.name}})
        for n, _, _ in self.returns:
            specs.append({"name": n, "kind": "bus"})
        r = chk(c.call("setup_tracks", {"project": P_, "request_id": "init", "tracks": specs}))
        ids = {x["name"]: x for x in r["tracks"]}
        # the default empty track
        chk(c.call("remove_track", {"project": P_, "track": 1}))
        for t in self.tracks:
            t.id = int(str(ids[t.name]["track"]).split(":")[-1])
            t.clip = ids[t.name]["clip_id"]
        for t in self.tracks:
            if t.sound:
                chk(c.call("set_instrument", {"project": P_, "track": t.id, "sound_id": self.sid(t.sound, t.lib)}), t.name)
        self.ret_ids = {n: int(str(ids[n]["track"]).split(":")[-1]) for n, _, _ in self.returns}
        # notes
        rev = c.call("read_notes", {"project": P_, "clips": [{"clip": self.tracks[0].clip}]})["revision"]
        edits = [{"kind": "replace", "clip": t.clip, "notes": t.part.notes} for t in self.tracks if t.part.notes]
        for i in range(0, len(edits), 16):
            r = chk(c.call("edit_notes", {"project": P_, "expected_revision": rev,
                                          "input": {"kind": "inline", "edits": edits[i:i + 16]}}))
            rev = r["revision"]
        # performance
        for t in self.tracks:
            if t.preset is None and t.part.notes:
                # every written part gets a starting feel: the preset Auris suggests for it
                sug = c.call("performance_presets", {"project": P_, "operation": {"kind": "list", "clip": t.clip}})
                t.preset = sug.get("suggested_preset") if isinstance(sug, dict) else None
                print(f"  {t.name}: suggested preset {t.preset}")
            if t.preset:
                chk(c.call("performance_presets", {"project": P_, "operation": {"kind": "apply", "clip": t.clip, "preset": t.preset}}), t.name)
            if t.perf:
                chk(c.call("set_performance", {"project": P_, "clip": t.clip, "settings": t.perf}), t.name)
        # returns
        for n, fx, gain in self.returns:
            node = f"track:{self.ret_ids[n]}"
            for e, params in fx:
                self.add_fx(node, e, params)
            chk(c.call("mixer_graph", {"project": P_, "operation": {"action": "set_strip", "node": node, "gain_db": gain}}))
        # tracks
        for t in self.tracks:
            node = f"track:{t.id}"
            if t.gain > 12:  # faders stop at +12 dB; the rest goes on a gain insert
                self.add_fx(node, "auris.fx.gain", {"gain_db": t.gain - 12})
                t.gain = 12
            for e, params in t.fx:
                self.add_fx(node, e, params)
            chk(c.call("mixer_graph", {"project": P_, "operation": {"action": "set_strip", "node": node,
                                                                     "gain_db": t.gain, "pan": t.pan}}))
            for rn, g in t.sends:
                chk(c.call("mixer_graph", {"project": P_, "operation": {"action": "add_output", "source": node,
                                                                         "target": f"track:{self.ret_ids[rn]}", "gain_db": g, "pre_fader": False}}))
        for e, params in self.master_fx:
            self.add_fx("track:master", e, params)
        chk(c.call("set_loop", {"project": P_, "start_bar": self.loop[0], "bars": self.loop[1]}))
        return P_

    def add_fx(self, node, effect, params):
        r = chk(self.c.call("mixer_graph", {"project": self.path, "operation": {"action": "add_effect", "effect": effect, "input": node}}))
        e = r["result"]["effect"]
        for k, v in params.items():
            chk(self.c.call("mixer_graph", {"project": self.path, "operation": {"action": "set_parameter", "node": e, "param": k, "value": v}}), (effect, k))
        return e

    def sid(self, name, lib):
        if name is None:
            return None
        r = self.c.call("search_instruments", {"project": self.path, "request": {"name": name, "library": lib, "limit": 20}})
        for s in r.get("sounds", []):
            if s["name"].lower() == name.lower():
                return s["id"]
        raise RuntimeError(f"no sound {name!r} in {lib}: {[s['name'] for s in r.get('sounds', [])]}")


def chk(r, ctx=""):
    if isinstance(r, dict) and (r.get("isError") or r.get("rpc_error")):
        raise RuntimeError(f"{ctx}: {json.dumps(r, ensure_ascii=False)[:1500]}")
    return r


def render(path, out, loop=False):
    args = [AURIS, "render", path, "-o", out, "--force"]
    if loop:
        args.append("--loop")
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = (p.stdout + p.stderr).strip().split("rendering 100%")[-1]
    print(tail.strip()[-400:])
    if p.returncode:
        raise RuntimeError(tail)
