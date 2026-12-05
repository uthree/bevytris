//! BGM: pieces written for each kind of scene, played
//! as seamless loops. Each time the game enters a scene it picks one of
//! that scene's pieces at random.
//!
//! Each piece is an Ogg Vorbis file in `assets/music`. The source scores
//! used to build the audio live in `scripts/music`.
//!
//! Playback is one never-ending stream ([`MusicStream`]) whose decoder
//! owns the current piece and any piece still fading out. The decoder
//! jumps from the loop end straight back to the loop start, so a piece
//! with an intro (the result fanfare) plays it once and then loops the
//! rest. Rodio's own looping could do neither: it restarts from the top,
//! and the stream must keep running across piece changes for the
//! crossfade.
//!
//! The decoder is spawned with [`PlaybackSettings::ONCE`]; the existing
//! [`Bgm`] marker keeps the volume slider, the zone duck and pause
//! working at the sink level.

use std::collections::HashMap;
use std::sync::Arc;
use std::sync::Mutex;
use std::sync::atomic::{AtomicU8, AtomicU32, AtomicU64, Ordering};

use bevy::asset::Asset;
use bevy::audio::{
    AddAudioSource, AudioSource, ChannelCount, Decodable, SampleRate, Source, Volume,
};
use bevy::prelude::*;
use bevy::reflect::TypePath;

use crate::audio::{Bgm, spawn_bgm_toast};
use crate::config::GameSettings;
use crate::session::ZenPeak;
use crate::state::{AppState, GameMode, PlayState};

/// The rate every piece is rendered at, and the rate of the stream.
pub const SAMPLE_RATE: u32 = 48_000;

/// How long an outgoing piece takes to fade away under the new one.
const FADE_OUT_SECS: f32 = 0.8;
/// A new piece starts almost at once; the short ramp only hides the click.
const FADE_IN_SECS: f32 = 0.03;

/// A kind of place in the game, each with its own pieces.
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
pub enum Scene {
    /// The title screen and every menu.
    Title,
    /// Single play and sprint: something to stay in.
    Solo,
    /// Zen: ambient, no pulse.
    Zen,
    /// Zen after gravity tops out: still calm, with a pulse.
    ZenPeak,
    /// Every match against an opponent.
    Versus,
    /// The result screen: a fanfare, then a bright loop.
    Result,
}

/// One piece of music: an index into [`PIECES`].
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
pub struct Track(u8);

struct Piece {
    stem: &'static str,
    title: &'static str,
    scene: Scene,
    /// Frames to play once before repeating the rest of the file.
    intro_frames: usize,
}

impl Piece {
    const fn new(stem: &'static str, title: &'static str, scene: Scene, intro_frames: usize) -> Self {
        Self {
            stem,
            title,
            scene,
            intro_frames,
        }
    }
}

/// Every piece, in the order the listening room lists them.
const PIECES: [Piece; 21] = [
    Piece::new("title", "First Light", Scene::Title, 0),
    Piece::new("title_b", "Snowfield", Scene::Title, 0),
    Piece::new("solo", "Quiet Columns", Scene::Solo, 0),
    Piece::new("solo_b", "Window Seat", Scene::Solo, 0),
    Piece::new("solo_c", "Corner Café", Scene::Solo, 0),
    Piece::new("solo_d", "Glass Garden", Scene::Solo, 0),
    Piece::new("solo_e", "Blue Hour Walk", Scene::Solo, 0),
    Piece::new("zen", "Still Water", Scene::Zen, 0),
    Piece::new("zen_b", "Paper Lanterns", Scene::Zen, 0),
    Piece::new("zen_c", "Morning Mist", Scene::Zen, 0),
    Piece::new("zen_peak", "Weightless", Scene::ZenPeak, 0),
    Piece::new("zen_peak_b", "Orbit", Scene::ZenPeak, 0),
    Piece::new("zen_peak_c", "Lighthouse", Scene::ZenPeak, 0),
    Piece::new("versus", "Overdrive Duel", Scene::Versus, 0),
    Piece::new("versus_b", "Red Zone", Scene::Versus, 0),
    Piece::new("versus_c", "Iron Banner", Scene::Versus, 0),
    Piece::new("versus_d", "Full Throttle", Scene::Versus, 0),
    Piece::new("versus_e", "Relay Rush", Scene::Versus, 0),
    Piece::new("versus_f", "Crossfire Circuit", Scene::Versus, 0),
    Piece::new("result", "Afterglow", Scene::Result, 192_000),
    Piece::new("result_b", "Encore", Scene::Result, 174_545),
];

impl Track {
    pub const ALL: [Track; PIECES.len()] = {
        let mut all = [Track(0); PIECES.len()];
        let mut i = 0;
        while i < all.len() {
            all[i] = Track(i as u8);
            i += 1;
        }
        all
    };

    fn piece(self) -> &'static Piece {
        &PIECES[self.0 as usize]
    }

    pub fn scene(self) -> Scene {
        self.piece().scene
    }

    fn stem(self) -> &'static str {
        self.piece().stem
    }

    pub fn title(self) -> &'static str {
        self.piece().title
    }

    fn index(self) -> u8 {
        self.0
    }

    fn from_index(i: u8) -> Option<Track> {
        Track::ALL.get(i as usize).copied()
    }

    /// The pieces that play in `scene`.
    pub fn of(scene: Scene) -> impl Iterator<Item = Track> {
        Track::ALL.into_iter().filter(move |t| t.scene() == scene)
    }

    /// One of `scene`'s pieces, chosen by `roll`. When the scene has
    /// three or more, `last` (the piece it played the time before) is left
    /// out, so the same piece never comes twice in a row.
    fn pick(scene: Scene, roll: u32, last: Option<Track>) -> Track {
        let mut pieces: Vec<Track> = Track::of(scene).collect();
        if pieces.len() >= 3 {
            pieces.retain(|t| Some(*t) != last);
        }
        pieces[roll as usize % pieces.len()]
    }
}

impl std::fmt::Debug for Track {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(self.stem())
    }
}

/// Decoded audio, interleaved stereo at [`SAMPLE_RATE`].
pub struct Pcm {
    samples: Vec<f32>,
    loop_start: usize,
}

impl Pcm {
    fn new(samples: Vec<f32>, track: Track) -> Option<Pcm> {
        let frames = samples.len() / 2;
        if frames == 0 {
            warn!("music: {track:?} decoded to an empty file");
            return None;
        }
        let intro = track.piece().intro_frames;
        let loop_start = if intro < frames {
            intro
        } else {
            warn!("music: {track:?} is shorter than its intro; looping the full file");
            0
        };
        Some(Pcm {
            samples,
            loop_start,
        })
    }

    fn frames(&self) -> usize {
        self.samples.len() / 2
    }

    fn file_frame(&self, played: u64) -> u64 {
        let start = self.loop_start as u64;
        let end = self.frames() as u64;
        if played < end {
            played
        } else {
            start + (played - start) % (end - start)
        }
    }
}

/// Decode a whole file into interleaved stereo.
#[cfg(any(not(target_arch = "wasm32"), test))]
fn decode(source: &AudioSource) -> Vec<f32> {
    let decoder = source.decoder();
    let channels = decoder.channels().get() as usize;
    let rate = decoder.sample_rate().get();
    if rate != SAMPLE_RATE {
        warn!("music: a piece is {rate} Hz; it will play at the wrong speed");
    }
    let raw: Vec<f32> = decoder.collect();
    match channels {
        2 => raw,
        1 => raw.iter().flat_map(|s| [*s, *s]).collect(),
        n => raw
            .chunks(n)
            .flat_map(|frame| [frame[0], frame[1.min(n - 1)]])
            .collect(),
    }
}

// ---------------------------------------------------------------------------
// The thread boundary
// ---------------------------------------------------------------------------

const NOTHING: u8 = u8::MAX;

pub struct PlaybackPosition {
    pub track: Track,
    pub played: u64,
    pub frame: u64,
    pub loop_start: u64,
    pub loop_end: u64,
}

/// Everything the main thread and the audio thread say to each other.
/// The audio thread only ever `try_lock`s, so it never blocks.
pub struct Link {
    /// Main thread writes the piece it wants; `None` is silence.
    want: Mutex<Option<Track>>,
    /// Decoded pieces, filled in by decoder threads as files arrive.
    library: Mutex<HashMap<Track, Arc<Pcm>>>,
    /// The piece actually sounding, as [`Track::index`], or [`NOTHING`].
    playing: AtomicU8,
    /// Frames of the sounding piece played since it started.
    played: AtomicU64,
    /// Instantaneous output level, for the backdrop.
    energy: AtomicU32,
}

impl Link {
    fn new() -> Self {
        Link {
            want: Mutex::new(None),
            library: Mutex::new(HashMap::new()),
            playing: AtomicU8::new(NOTHING),
            played: AtomicU64::new(0),
            energy: AtomicU32::new(0),
        }
    }

    /// The piece sounding now and how far into it the stream is.
    pub fn now(&self) -> Option<(Track, u64)> {
        let track = Track::from_index(self.playing.load(Ordering::Relaxed))?;
        Some((track, self.played.load(Ordering::Relaxed)))
    }

    pub fn position(&self) -> Option<PlaybackPosition> {
        let (track, played) = self.now()?;
        let library = self.library.lock().ok()?;
        let pcm = library.get(&track)?;
        Some(PlaybackPosition {
            track,
            played,
            frame: pcm.file_frame(played),
            loop_start: pcm.loop_start as u64,
            loop_end: pcm.frames() as u64,
        })
    }

    pub fn energy(&self) -> f32 {
        f32::from_bits(self.energy.load(Ordering::Relaxed))
    }

    fn insert(&self, track: Track, pcm: Pcm) {
        if let Ok(mut lib) = self.library.lock() {
            lib.insert(track, Arc::new(pcm));
        }
    }
}

// ---------------------------------------------------------------------------
// The streaming audio source
// ---------------------------------------------------------------------------

/// The asset `bevy_audio` plays. It carries no samples; its decoder reads
/// whatever piece the [`Link`] asks for.
#[derive(Asset, TypePath)]
pub struct MusicStream {
    link: Arc<Link>,
}

struct Voice {
    track: Track,
    pcm: Arc<Pcm>,
    /// Next frame of the file to play.
    at: usize,
    played: u64,
    gain: f32,
    /// Gain change per frame: positive while fading in, negative while
    /// fading out.
    ramp: f32,
}

impl Voice {
    fn start(track: Track, pcm: Arc<Pcm>) -> Voice {
        Voice {
            track,
            pcm,
            at: 0,
            played: 0,
            gain: 0.0,
            ramp: 1.0 / (FADE_IN_SECS * SAMPLE_RATE as f32),
        }
    }

    fn fade_out(&mut self) {
        self.ramp = -1.0 / (FADE_OUT_SECS * SAMPLE_RATE as f32);
    }

    fn next(&mut self) -> (f32, f32) {
        if self.at >= self.pcm.frames() {
            self.at = self.pcm.loop_start;
        }
        let i = self.at * 2;
        let (l, r) = (self.pcm.samples[i], self.pcm.samples[i + 1]);
        self.at += 1;
        self.played += 1;
        self.gain = (self.gain + self.ramp).clamp(0.0, 1.0);
        (l * self.gain, r * self.gain)
    }

    fn silent(&self) -> bool {
        self.ramp < 0.0 && self.gain <= 0.0
    }
}

pub struct MusicDecoder {
    link: Arc<Link>,
    current: Option<Voice>,
    fading: Vec<Voice>,
    /// Frames until the next look at what the main thread wants.
    poll: u32,
    envelope: f32,
    pending_right: Option<f32>,
}

/// How often the decoder checks for a new request: about every 5 ms.
const POLL_FRAMES: u32 = 256;

impl MusicDecoder {
    fn new(link: Arc<Link>) -> Self {
        MusicDecoder {
            link,
            current: None,
            fading: Vec::new(),
            poll: 0,
            envelope: 0.0,
            pending_right: None,
        }
    }

    /// Switch pieces if asked to and the new one has been decoded. A piece
    /// that is still decoding is simply waited for; the old one keeps
    /// playing until then.
    fn follow(&mut self) {
        let Ok(want) = self.link.want.try_lock().map(|w| *w) else {
            return;
        };
        if self.current.as_ref().map(|v| v.track) == want {
            return;
        }
        let next = match want {
            None => None,
            Some(track) => {
                let Ok(lib) = self.link.library.try_lock() else {
                    return;
                };
                match lib.get(&track) {
                    Some(pcm) => Some(Voice::start(track, pcm.clone())),
                    None => return,
                }
            }
        };
        if let Some(mut old) = self.current.take() {
            old.fade_out();
            self.fading.push(old);
        }
        self.current = next;
    }

    fn next_frame(&mut self) -> (f32, f32) {
        if self.poll == 0 {
            self.poll = POLL_FRAMES;
            self.follow();
            self.fading.retain(|v| !v.silent());
        }
        self.poll -= 1;

        let (mut l, mut r) = (0.0, 0.0);
        if let Some(v) = &mut self.current {
            (l, r) = v.next();
            self.link.played.store(v.played, Ordering::Relaxed);
            self.link.playing.store(v.track.index(), Ordering::Relaxed);
        } else {
            self.link.playing.store(NOTHING, Ordering::Relaxed);
        }
        for v in &mut self.fading {
            let (fl, fr) = v.next();
            l += fl;
            r += fr;
        }
        let level = 0.5 * (l.abs() + r.abs());
        // Fast attack, slow release: a level meter, not a waveform.
        let k = if level > self.envelope { 0.01 } else { 0.0002 };
        self.envelope += (level - self.envelope) * k;
        self.link
            .energy
            .store((self.envelope * 3.0).to_bits(), Ordering::Relaxed);
        (l, r)
    }
}

impl Iterator for MusicDecoder {
    type Item = f32;

    fn next(&mut self) -> Option<f32> {
        if let Some(r) = self.pending_right.take() {
            return Some(r);
        }
        let (l, r) = self.next_frame();
        self.pending_right = Some(r);
        Some(l)
    }
}

impl Source for MusicDecoder {
    fn current_span_len(&self) -> Option<usize> {
        None
    }
    fn channels(&self) -> ChannelCount {
        ChannelCount::new(2).expect("stereo")
    }
    fn sample_rate(&self) -> SampleRate {
        SampleRate::new(SAMPLE_RATE).expect("nonzero sample rate")
    }
    fn total_duration(&self) -> Option<std::time::Duration> {
        // Never ends: a finite answer would let PlaybackSettings::LOOP
        // wrap us in rodio's buffering repeat.
        None
    }
}

impl Decodable for MusicStream {
    type Decoder = MusicDecoder;

    fn decoder(&self) -> Self::Decoder {
        MusicDecoder::new(self.link.clone())
    }
}

// ---------------------------------------------------------------------------
// Game side
// ---------------------------------------------------------------------------

/// The main-thread half: which piece belongs here.
#[derive(Resource)]
pub struct MusicEngine {
    pub link: Arc<Link>,
    want: Option<Track>,
    /// The scene `want` was picked for; `None` in the listening room,
    /// where the choice is the player's.
    scene: Option<Scene>,
    /// The piece each scene played last, so the next visit picks another.
    last: HashMap<Scene, Track>,
    /// Set when the new piece should be named in the corner.
    announce: bool,
}

impl MusicEngine {
    /// What is actually sounding, once it is the piece last asked for.
    /// `None` while a switch is still in flight, which is exactly when
    /// naming it would be wrong.
    pub fn now_playing(&self) -> Option<Track> {
        let (track, _) = self.link.now()?;
        (Some(track) == self.want).then_some(track)
    }
}

/// The listening room's choice. Only consulted while
/// [`AppState::Jukebox`] is active.
#[derive(Resource, Clone, Copy)]
pub struct Jukebox {
    pub track: Track,
}

impl Default for Jukebox {
    fn default() -> Self {
        Jukebox {
            track: Track::pick(Scene::Versus, 0, None),
        }
    }
}

/// `BEVYTRIS_MUSIC_DEBUG=1` puts a readout of the player on screen.
#[derive(Resource, Clone, Copy)]
pub struct MusicDebug(pub bool);

#[derive(Component)]
struct MusicDebugText;

/// The files, until each has been loaded and handed to a decoder thread.
#[cfg(not(target_arch = "wasm32"))]
#[derive(Resource, Default)]
struct PendingFiles(Vec<(Track, Handle<AudioSource>)>);

pub struct MusicPlugin;

impl Plugin for MusicPlugin {
    fn build(&self, app: &mut App) {
        let link = Arc::new(Link::new());
        app.init_resource::<Jukebox>();
        app.insert_resource(MusicEngine {
            link: link.clone(),
            want: None,
            scene: None,
            last: HashMap::new(),
            announce: false,
        });
        app.insert_resource(PendingStream(Some(MusicStream { link })));
        let debug = matches!(
            std::env::var("BEVYTRIS_MUSIC_DEBUG").as_deref(),
            Ok("1") | Ok("true")
        );
        app.insert_resource(MusicDebug(debug));
        app.add_audio_source::<MusicStream>()
            .add_systems(Startup, start_stream)
            .add_systems(
                Update,
                (
                    decode_loaded,
                    (choose_track, announce_track, music_debug).chain(),
                ),
            );
        #[cfg(not(target_arch = "wasm32"))]
        app.init_resource::<PendingFiles>()
            .add_systems(Startup, load_files);
    }
}

/// Holds the asset until [`start_stream`] can reach `Assets<T>`.
#[derive(Resource)]
struct PendingStream(Option<MusicStream>);

#[cfg(not(target_arch = "wasm32"))]
fn load_files(asset_server: Res<AssetServer>, mut pending: ResMut<PendingFiles>) {
    // The title piece first: it is the one heard while the rest decode.
    pending.0 = Track::ALL
        .iter()
        .map(|t| (*t, asset_server.load(format!("music/{}.ogg", t.stem()))))
        .collect();
}

/// Hand every file that has finished loading to its own thread to
/// decode; a few seconds of Vorbis would stall a frame if decoded here.
#[cfg(not(target_arch = "wasm32"))]
fn decode_loaded(
    mut pending: ResMut<PendingFiles>,
    sources: Res<Assets<AudioSource>>,
    engine: Res<MusicEngine>,
) {
    if pending.0.is_empty() {
        return;
    }
    pending.0.retain(|(track, handle)| {
        let Some(source) = sources.get(handle) else {
            return true;
        };
        let source = source.clone();
        let track = *track;
        let link = engine.link.clone();
        std::thread::Builder::new()
            .name(format!("music-{}", track.stem()))
            .spawn(move || {
                if let Some(pcm) = Pcm::new(decode(&source), track) {
                    link.insert(track, pcm);
                }
            })
            .expect("spawn music decoder");
        false
    });
}

#[cfg(target_arch = "wasm32")]
struct WebDecode {
    track: Track,
    handle: Handle<AudioSource>,
    decoder: Option<<AudioSource as Decodable>::Decoder>,
    samples: Vec<f32>,
}

#[cfg(target_arch = "wasm32")]
fn decode_loaded(
    mut pending: Local<Option<WebDecode>>,
    assets: Res<AssetServer>,
    sources: Res<Assets<AudioSource>>,
    engine: Res<MusicEngine>,
) {
    use bevy::platform::time::Instant;

    let Some(track) = engine.want else { return };
    if engine
        .link
        .library
        .lock()
        .is_ok_and(|lib| lib.contains_key(&track))
    {
        *pending = None;
        return;
    }
    if pending.as_ref().is_none_or(|job| job.track != track) {
        *pending = Some(WebDecode {
            track,
            handle: assets.load(format!("music/{}.ogg", track.stem())),
            decoder: None,
            samples: Vec::new(),
        });
    }
    let Some(job) = pending.as_mut() else { return };
    let Some(source) = sources.get(&job.handle) else {
        return;
    };
    let decoder = job.decoder.get_or_insert_with(|| source.decoder());
    let channels = decoder.channels().get();
    let start = Instant::now();
    // The browser runs decoding on the same thread as rendering and input.
    // Yield between chunks, and keep only the new and currently playing PCM.
    loop {
        for _ in 0..2048 {
            let Some(left) = decoder.next() else {
                if let Some(pcm) = Pcm::new(std::mem::take(&mut job.samples), track) {
                    if let Ok(mut library) = engine.link.library.lock() {
                        let playing = engine.link.now().map(|(track, _)| track);
                        library.retain(|t, _| Some(*t) == playing);
                    }
                    engine.link.insert(track, pcm);
                }
                *pending = None;
                return;
            };
            let right = if channels == 1 {
                left
            } else {
                decoder.next().unwrap_or(left)
            };
            for _ in 2..channels {
                decoder.next();
            }
            job.samples.extend([left, right]);
        }
        if start.elapsed() >= std::time::Duration::from_millis(4) {
            return;
        }
    }
}

fn start_stream(
    mut commands: Commands,
    mut pending: ResMut<PendingStream>,
    mut assets: ResMut<Assets<MusicStream>>,
    settings: Res<GameSettings>,
) {
    let Some(stream) = pending.0.take() else {
        return;
    };
    let handle = assets.add(stream);
    commands.spawn((
        // Tuple form: `AudioPlayer::new` exists only for AudioSource.
        AudioPlayer(handle),
        // The spawn volume has to be right: `apply_bgm_volume` only
        // touches the sink when the duck factor or the settings change.
        PlaybackSettings::ONCE.with_volume(Volume::Linear(settings.bgm_linear())),
        Bgm,
    ));
}

/// Which scene a given place in the game belongs to; `None` is the
/// listening room. `PlayState` only exists inside `Playing`, hence the
/// `Option`.
fn scene_for(
    app: AppState,
    play: Option<PlayState>,
    mode: GameMode,
    zen_peak: bool,
) -> Option<Scene> {
    Some(match app {
        AppState::Jukebox => return None,
        AppState::Playing | AppState::Restarting => {
            if play == Some(PlayState::Finished) {
                Scene::Result
            } else if mode == GameMode::Zen {
                // A zen run that reached terminal gravity has earned a
                // different piece to spend the rest of itself in.
                if zen_peak { Scene::ZenPeak } else { Scene::Zen }
            } else if matches!(mode, GameMode::Single | GameMode::Sprint) {
                Scene::Solo
            } else {
                Scene::Versus
            }
        }
        _ => Scene::Title,
    })
}

/// The piece to switch to, or `None` to keep the current one. Staying in
/// a scene keeps its piece: a restart, or moving between menus, does not
/// reshuffle. Entering one rolls for a piece afresh, avoiding `last`.
fn next_track(
    current: Option<Scene>,
    scene: Option<Scene>,
    jukebox: Track,
    roll: u32,
    last: Option<Track>,
) -> Option<Track> {
    match scene {
        None => Some(jukebox),
        Some(scene) if current == Some(scene) => None,
        Some(scene) => Some(Track::pick(scene, roll, last)),
    }
}

fn choose_track(
    app_state: Res<State<AppState>>,
    play_state: Option<Res<State<PlayState>>>,
    mode: Res<GameMode>,
    jukebox: Res<Jukebox>,
    zen_peak: Res<ZenPeak>,
    mut engine: ResMut<MusicEngine>,
) {
    let scene = scene_for(
        *app_state.get(),
        play_state.map(|s| *s.get()),
        *mode,
        zen_peak.0,
    );
    let last = scene.and_then(|s| engine.last.get(&s).copied());
    let Some(track) = next_track(engine.scene, scene, jukebox.track, rand::random(), last) else {
        return;
    };
    engine.scene = scene;
    if let Some(scene) = scene {
        engine.last.insert(scene, track);
    }
    if engine.want == Some(track) {
        return;
    }
    info!("music: {:?} -> {track:?}", engine.want);
    engine.want = Some(track);
    // Menus change too often to name; the pieces you play to are named.
    engine.announce = !matches!(track.scene(), Scene::Title | Scene::Result);
    if let Ok(mut want) = engine.link.want.lock() {
        *want = Some(track);
    }
}

/// Name the piece in the corner once it is actually sounding.
fn announce_track(mut commands: Commands, mut engine: ResMut<MusicEngine>) {
    if !engine.announce {
        return;
    }
    let Some(track) = engine.now_playing() else {
        return;
    };
    engine.announce = false;
    spawn_bgm_toast(&mut commands, track.title());
}

fn music_debug(
    mut commands: Commands,
    debug: Res<MusicDebug>,
    engine: Res<MusicEngine>,
    mut text: Query<&mut Text, With<MusicDebugText>>,
) {
    if !debug.0 {
        return;
    }
    let body = match engine.link.position() {
        Some(PlaybackPosition {
            track,
            played,
            frame,
            loop_start,
            loop_end,
        }) => {
            format!(
                "{track:?} \"{}\" | want {:?}\n\
                 played {:.1}s  file {:.1}s  loop {:.1}-{:.1}s\n\
                 energy {:.2}",
                track.title(),
                engine.want,
                played as f32 / SAMPLE_RATE as f32,
                frame as f32 / SAMPLE_RATE as f32,
                loop_start as f32 / SAMPLE_RATE as f32,
                loop_end as f32 / SAMPLE_RATE as f32,
                engine.link.energy(),
            )
        }
        None => format!("silent | want {:?} (still decoding?)", engine.want),
    };
    if let Ok(mut t) = text.single_mut() {
        t.0 = body;
        return;
    }
    commands.spawn((
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(10.0),
            top: Val::Px(10.0),
            ..default()
        },
        Text::new(body),
        TextFont {
            font_size: FontSize::Px(15.0),
            ..default()
        },
        TextColor(Color::srgba(0.7, 1.0, 0.8, 0.9)),
        GlobalZIndex(40),
        Pickable::IGNORE,
        MusicDebugText,
    ));
}

#[cfg(test)]
mod tests {
    use super::*;

    const A: Track = Track(0);
    const B: Track = Track(1);
    const C: Track = Track(2);

    /// A fake piece: `intro` frames of 0.1, then a loop of 0.5.
    fn pcm(intro: usize, body: usize) -> Arc<Pcm> {
        let mut samples = vec![0.1; intro * 2];
        samples.extend(std::iter::repeat_n(0.5, body * 2));
        Arc::new(Pcm {
            samples,
            loop_start: intro,
        })
    }

    fn decoder_with(tracks: &[(Track, Arc<Pcm>)]) -> (Arc<Link>, MusicDecoder) {
        let link = Arc::new(Link::new());
        for (t, p) in tracks {
            link.library.lock().unwrap().insert(*t, p.clone());
        }
        let d = MusicDecoder::new(link.clone());
        (link, d)
    }

    fn run(d: &mut MusicDecoder, frames: usize) -> Vec<(f32, f32)> {
        (0..frames).map(|_| d.next_frame()).collect()
    }

    #[test]
    fn every_screen_maps_to_the_right_scene() {
        use AppState::*;
        for mode in [
            GameMode::Single,
            GameMode::Sprint,
            GameMode::Zen,
            GameMode::VsCpu { stage: 15 },
            GameMode::ZoneBattle { stage: 15 },
            GameMode::Custom,
        ] {
            for app in [
                Title,
                Settings,
                SoloSelect,
                StageSelect,
                ZoneSelect,
                CustomSetup,
                CharacterSelect,
            ] {
                assert_eq!(
                    scene_for(app, None, mode, false),
                    Some(Scene::Title),
                    "{app:?} should stay on menu music"
                );
            }
            assert_eq!(scene_for(Jukebox, None, mode, false), None);
            for play in [
                PlayState::Countdown,
                PlayState::Running,
                PlayState::Paused,
                PlayState::RoundOver,
            ] {
                let want = match mode {
                    GameMode::Zen => Scene::Zen,
                    GameMode::Single | GameMode::Sprint => Scene::Solo,
                    _ => Scene::Versus,
                };
                assert_eq!(
                    scene_for(Playing, Some(play), mode, false),
                    Some(want),
                    "{mode:?}"
                );
                let peaked = if mode == GameMode::Zen {
                    Scene::ZenPeak
                } else {
                    want
                };
                assert_eq!(
                    scene_for(Playing, Some(play), mode, true),
                    Some(peaked),
                    "{mode:?} at peak"
                );
            }
            assert_eq!(
                scene_for(Playing, Some(PlayState::Finished), mode, false),
                Some(Scene::Result)
            );
            // A restart bounces through Restarting with no PlayState; the
            // music must not fall back to the menu for that frame.
            assert_ne!(scene_for(Restarting, None, mode, false), Some(Scene::Title));
        }
    }

    #[test]
    fn every_scene_has_its_pieces_and_a_roll_reaches_them_all() {
        for scene in [
            Scene::Title,
            Scene::Solo,
            Scene::Zen,
            Scene::ZenPeak,
            Scene::Versus,
            Scene::Result,
        ] {
            let pieces: Vec<Track> = Track::of(scene).collect();
            let want = match scene {
                Scene::Versus => 6,
                Scene::Solo => 5,
                Scene::Zen | Scene::ZenPeak => 3,
                Scene::Title | Scene::Result => 2,
            };
            assert_eq!(pieces.len(), want, "{scene:?}");
            let rolled: Vec<Track> = (0..8).map(|r| Track::pick(scene, r, None)).collect();
            for p in &pieces {
                assert!(rolled.contains(p), "{scene:?} never rolls {p:?}");
            }
            assert!(rolled.iter().all(|t| t.scene() == scene));
        }
        let stems: std::collections::HashSet<_> = Track::ALL.iter().map(|t| t.stem()).collect();
        assert_eq!(stems.len(), Track::ALL.len(), "a piece is listed twice");
    }

    #[test]
    fn a_scene_keeps_its_piece_until_it_is_left() {
        let jukebox = Track::ALL[3];
        // Entering a scene picks one of its pieces...
        let first = next_track(None, Some(Scene::Versus), jukebox, 1, None).unwrap();
        assert_eq!(first.scene(), Scene::Versus);
        // ...staying in it (a restart) keeps it, whatever the roll...
        assert_eq!(
            next_track(Some(Scene::Versus), Some(Scene::Versus), jukebox, 0, None),
            None
        );
        // ...and coming back after another scene rolls again.
        let again = next_track(Some(Scene::Result), Some(Scene::Versus), jukebox, 0, None).unwrap();
        assert_eq!(again.scene(), Scene::Versus);
        // The listening room plays exactly what was chosen.
        assert_eq!(
            next_track(Some(Scene::Title), None, jukebox, 7, None),
            Some(jukebox)
        );
    }

    #[test]
    fn a_scene_with_three_pieces_never_repeats_the_last_one() {
        for scene in [Scene::Solo, Scene::Zen, Scene::ZenPeak, Scene::Versus] {
            for last in Track::of(scene) {
                for roll in 0..16 {
                    let next = Track::pick(scene, roll, Some(last));
                    assert_ne!(next, last, "{scene:?} repeated {last:?}");
                    assert_eq!(next.scene(), scene);
                }
            }
        }
        // With only two, either may come again: the choice stays random.
        let title: Vec<Track> = Track::of(Scene::Title).collect();
        let rolled: Vec<Track> = (0..4)
            .map(|r| Track::pick(Scene::Title, r, Some(title[0])))
            .collect();
        assert!(rolled.contains(&title[0]) && rolled.contains(&title[1]));
    }

    #[test]
    fn the_intro_plays_once_and_the_loop_repeats() {
        // The intro outlasts the 1440-frame fade-in, so both levels show.
        let (link, mut d) = decoder_with(&[(A, pcm(2_000, 400))]);
        *link.want.lock().unwrap() = Some(A);
        let out = run(&mut d, 2_000 + 400 * 3);
        // Past the fade-in, the intro is heard exactly once...
        assert!(out[1_500..2_000].iter().all(|s| (s.0 - 0.1).abs() < 1e-6));
        // ...and everything after it is the loop body, with no gap.
        assert!(out[2_000..].iter().all(|s| (s.0 - 0.5).abs() < 1e-6));
        assert_eq!(link.now(), Some((A, 3_200)));
        let position = link.position().unwrap();
        assert_eq!(position.frame, 2_000);
        assert_eq!(position.loop_end, 2_400);
    }

    #[test]
    fn a_new_piece_starts_at_once_and_the_old_one_fades() {
        let a = Arc::new(Pcm {
            samples: vec![0.25; 2 * 48_000],
            loop_start: 0,
        });
        let b = Arc::new(Pcm {
            samples: vec![0.5; 2 * 48_000],
            loop_start: 0,
        });
        let (link, mut d) = decoder_with(&[(A, a), (B, b)]);
        *link.want.lock().unwrap() = Some(A);
        run(&mut d, 10_000);
        *link.want.lock().unwrap() = Some(B);
        let out = run(&mut d, 48_000);
        // Within a poll the new piece is the one reported...
        assert_eq!(link.now().map(|n| n.0), Some(B));
        // ...the old one is still audible underneath for a while...
        assert!(out[5_000].0 > 0.5 + 0.1, "no crossfade: {}", out[5_000].0);
        // ...and gone once the fade is over.
        assert!((out[47_000].0 - 0.5).abs() < 1e-6, "{}", out[47_000].0);
    }

    #[test]
    fn a_piece_still_decoding_does_not_cut_the_music() {
        let a = Arc::new(Pcm {
            samples: vec![0.25; 2 * 1000],
            loop_start: 0,
        });
        let (link, mut d) = decoder_with(&[(A, a)]);
        *link.want.lock().unwrap() = Some(A);
        run(&mut d, 2_000);
        *link.want.lock().unwrap() = Some(C);
        let out = run(&mut d, 2_000);
        assert!(out.iter().all(|s| s.0 > 0.2), "the title piece stopped");
        assert_eq!(link.now().map(|n| n.0), Some(A));
    }

    #[test]
    fn the_stream_never_ends() {
        let s = MusicStream {
            link: Arc::new(Link::new()),
        };
        let mut d = s.decoder();
        assert_eq!(d.channels().get(), 2);
        assert_eq!(d.sample_rate().get(), SAMPLE_RATE);
        assert!(d.total_duration().is_none());
        // Nothing asked for, nothing decoded: silence, not a panic.
        for _ in 0..5_000 {
            assert_eq!(d.next(), Some(0.0));
        }
    }
}
