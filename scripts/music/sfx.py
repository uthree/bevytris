"""Sound effects and system sounds, written as short scores.

Every effect gets its own two-bar slot (4 s at 120 BPM) in one Auris
project; `sfx_export.py` renders the project once and cuts each slot out.
The danger alarm is a separate one-bar loop rendered as a warmed cycle.

The palette follows the soundtrack: soft wooden clicks for moving pieces,
vibraphone and glockenspiel bells for clears and rewards, kalimba for the
menus and the combo ladder, timpani and sub bass for impacts, and a small
brass call for a win. Tonal effects sit in C major.
"""
from lib import Song

BEAT = 0.5  # seconds per beat at 120 BPM

# name -> (length in seconds, builder). Builders get (tracks, bar) and write
# notes at beats counted from the slot's first beat (1 = the slot start).
SFX = {}


def sfx(name, length):
    def wrap(f):
        SFX[name] = (length, f)
        return f
    return wrap


s = Song("sfx", 120, 2, "ambient", usage="cue")
s.ret("Room", [("auris.fx.reverb", dict(room_size=0.45, damping=0.6, mix=1.0, pre_delay_ms=10)),
               ("auris.fx.eq", dict(hp_enabled=1, hp_freq=300))], gain=-6)
tick = s.track("Tick", "Muted mallet", gain=0, sends=[("Room", -18)])
kit = s.track("Kit", "Natural drum kit", kind="drum", gain=-2, sends=[("Room", -16)])
vibes = s.track("Vibes", "Vibraphone", gain=0, sends=[("Room", -8)])
glock = s.track("Glock", "Glockenspiel", gain=-6, sends=[("Room", -8)])
kal = s.track("Kalimba", "Kalimba", gain=0, sends=[("Room", -12)])
pluck = s.track("Pluck", "Synth Pluck", gain=-4, sends=[("Room", -14)])
harp = s.track("Harp", "Concert harp", gain=0, sends=[("Room", -8)])
timp = s.track("Timpani", "Timpani", gain=0, sends=[("Room", -10)])
sub = s.track("Sub", "Sub Bass", gain=0)
horn = s.track("Horn", "French horn", gain=-2, sends=[("Room", -8)])
tpt = s.track("Trumpet", "Trumpet", gain=-4, sends=[("Room", -8)])
for t in s.tracks:
    t.preset = ""  # notes play exactly as written: no performance stage

# --- moving pieces ------------------------------------------------------------------------


@sfx("move", 0.06)
def _(b):
    tick.part.n(b, 1, 0.08, "C7", 0.45)


@sfx("rotate", 0.1)
def _(b):
    tick.part.n(b, 1, 0.1, "G6", 0.6)


@sfx("rotate_fail", 0.12)
def _(b):
    tick.part.n(b, 1, 0.12, "C5", 0.55)
    kit.part.n(b, 1, 0.1, 37, 0.35)


@sfx("soft_drop", 0.05)
def _(b):
    kit.part.n(b, 1, 0.08, 42, 0.45)


@sfx("hard_drop", 0.3)
def _(b):
    kit.part.n(b, 1, 0.25, 36, 0.95)
    kit.part.n(b, 1, 0.25, 41, 0.6)
    tick.part.n(b, 1, 0.2, "C4", 0.7)


@sfx("lock", 0.12)
def _(b):
    tick.part.n(b, 1, 0.15, "G4", 0.55)
    kit.part.n(b, 1, 0.1, 37, 0.3)


@sfx("hold", 0.2)
def _(b):
    pluck.part.line(b, 1, "G5/.125 C6/.25", vel=0.6)


@sfx("hold_fail", 0.12)
def _(b):
    pluck.part.n(b, 1, 0.15, "C4", 0.55)
    tick.part.n(b, 1, 0.12, "C4", 0.45)

# --- clears and rewards -----------------------------------------------------------------------


def bell(b, beat, length, pitch, vel):
    vibes.part.n(b, beat, length, pitch, vel)
    glock.part.n(b, beat, length, pitch, vel * 0.7)


@sfx("clear_note", 0.6)
def _(b):
    bell(b, 1, 1, "C6", 0.75)


@sfx("phrase_tetris", 1.5)
def _(b):
    for i, p in enumerate(["C5", "E5", "G5"]):
        bell(b, 1 + i * 0.25, 0.25, p, 0.7 + 0.05 * i)
    for p in ("C6", "E6", "G6"):
        bell(b, 1.75, 1.5, p, 0.8)


@sfx("tspin", 0.45)
def _(b):
    glock.part.line(b, 1, "G6/.125 D7/.5", vel=0.6)


@sfx("phrase_tspin", 0.9)
def _(b):
    for i, p in enumerate(["A5", "D6", "E6"]):
        bell(b, 1 + i * 1 / 6, 1 / 6, p, 0.72)
    bell(b, 1.5, 0.75, "A6", 0.8)


@sfx("phrase_perfect", 1.8)
def _(b):
    run = ["C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6", "G6", "A6"]
    for i, p in enumerate(run):
        harp.part.n(b, 1 + i * 0.125, 0.5, p, 0.55 + 0.03 * i)
    for p in ("C6", "E6", "G6", "C7"):
        bell(b, 2.25, 2, p, 0.8)
    sub.part.n(b, 2.25, 2, "C2", 0.6)


@sfx("zone_ready", 0.8)
def _(b):
    bell(b, 1, 0.5, "C6", 0.75)
    bell(b, 1.25, 0.75, "G6", 0.8)


@sfx("zone_boom", 2.0)
def _(b):
    sub.part.n(b, 1, 3, "C1", 0.95)
    timp.part.n(b, 1, 2, "C2", 0.95)
    kit.part.n(b, 1, 1, 36, 1.0)
    kit.part.n(b, 1, 2, 49, 0.5)


@sfx("b2b", 0.6)
def _(b):
    bell(b, 1, 0.125, "G5", 0.7)
    bell(b, 1.125, 0.5, "C6", 0.8)
    bell(b, 1.125, 0.5, "E6", 0.7)


@sfx("combo", 0.18)
def _(b):
    kal.part.n(b, 1, 0.3, "C6", 0.8)


@sfx("level_up", 1.1)
def _(b):
    for i, p in enumerate(["C5", "E5", "G5", "C6"]):
        kal.part.n(b, 1 + i * 0.125, 0.25, p, 0.7)
        harp.part.n(b, 1 + i * 0.125, 0.25, p, 0.5)
    bell(b, 1.5, 1, "E6", 0.75)
    bell(b, 1.5, 1, "G6", 0.7)

# --- garbage --------------------------------------------------------------------------------


@sfx("garbage_warn", 0.5)
def _(b):
    for beat in (1, 1.375):
        tick.part.n(b, beat, 0.2, "Bb3", 0.7)
        pluck.part.n(b, beat, 0.2, "E4", 0.45)
        kit.part.n(b, beat, 0.2, 45, 0.5)


@sfx("garbage_rise", 0.7)
def _(b):
    timp.part.n(b, 1, 0.8, "G2", 0.85)
    kit.part.n(b, 1, 0.4, 36, 0.8)
    kit.part.n(b, 1, 0.4, 41, 0.6)

# --- match flow --------------------------------------------------------------------------------


@sfx("countdown", 0.2)
def _(b):
    bell(b, 1, 0.3, "G5", 0.65)


@sfx("go", 0.7)
def _(b):
    for p in ("C6", "E6", "G6"):
        bell(b, 1, 0.75, p, 0.8)
    kit.part.n(b, 1, 0.5, 49, 0.35)


@sfx("game_over", 0.8)
def _(b):
    for i, p in enumerate(["G5", "E5", "C5"]):
        bell(b, 1 + i * 0.25, 0.25, p, 0.7 - 0.05 * i)
    bell(b, 1.75, 0.75, "G4", 0.55)


@sfx("defeat", 2.2)
def _(b):
    timp.part.n(b, 1, 3, "C2", 0.95)
    sub.part.n(b, 1, 4, "C1", 0.85)
    vibes.part.n(b, 1.5, 3, "C4", 0.5)
    vibes.part.n(b, 1.5, 3, "Eb4", 0.45)


@sfx("win", 1.0)
def _(b):
    tpt.part.line(b, 1, "G4/.125 C5/.125 E5/.125 G5/.75", vel=0.8)
    horn.part.chord(b, 1.375, 0.75, "C4 E4 G4", 0.7)

# --- menus ----------------------------------------------------------------------------------


@sfx("menu_move", 0.06)
def _(b):
    tick.part.n(b, 1, 0.08, "A6", 0.4)


@sfx("menu_select", 0.45)
def _(b):
    kal.part.line(b, 1, "E6/.125 A6/.5", vel=0.7)


@sfx("menu_back", 0.3)
def _(b):
    kal.part.line(b, 1, "A5/.125 E5/.25", vel=0.6)


ORDER = list(SFX)
s.bars = 2 * len(ORDER) + 1
for i, name in enumerate(ORDER):
    SFX[name][1](1 + 2 * i)
s.section(1, s.bars, "Cues", "C major", ["I"] * s.bars)

# --- the danger alarm: a one-bar heartbeat loop ---------------------------------------------------
alarm = Song("sfx_alarm", 150, 1, "ambient", usage="cue")
alarm.section(1, 1, "Alarm", "A minor", ["i"])
alarm.ret("Room", [("auris.fx.reverb", dict(room_size=0.4, damping=0.6, mix=1.0, pre_delay_ms=10))], gain=-8)
a_kit = alarm.track("Kit", "Natural drum kit", kind="drum", gain=0, sends=[("Room", -14)])
a_pluck = alarm.track("Pluck", "Synth Pluck", gain=-6, sends=[("Room", -8)])
for t in alarm.tracks:
    t.preset = ""
for beat in (1, 3):
    # lub-dub
    a_kit.part.n(1, beat, 0.4, 36, 0.9)
    a_kit.part.n(1, beat + 0.375, 0.4, 36, 0.65)
    a_pluck.part.n(1, beat, 0.4, "A4", 0.55)
    a_pluck.part.n(1, beat + 0.375, 0.4, "E4", 0.45)
