"""The game's five music cues: where each plays, what Lyria is asked for, and how build.py cuts it.

SCREAMWARE (owner, 2026-11-30: a hacker / horror-comic zine slot - xeroxed 1950s comic art, pixel skulls, retro
pop-up windows, glitch FX; a hacker crew's virus has taken over a city's screens): lo-fi glitch-hop and breakbeat
with chiptune leads and a punk zine attitude - dusty drum breaks, detuned square-wave hooks, tape wobble, modem
noises as percussion. The base game must be easy to hear for an hour (mid-tempo, not busy), the bonus darker and
faster, the menu a sparse lurking loop, the intro a short sting into a groove, the TOTAL WIN a triumphant chip
fanfare. Instrumental and original: no vocals, no samples of known tunes.

Asked in B minor (TOTAL WIN in D major), inside the notes the sound effects are pitched in (tools/screamware/sfx:
D major pentatonic, D E F# A B - the keys whose scale holds all five are D / B minor, G / E minor and A / F# minor).
Lyria takes the tempo but not always the key: tools/screamware/sfx/music_build.py reads each take's key and tempo and
moves it onto the nearest fitting key and the cue's exact tempo.

The cues REPLACE High Peaks's under the same file names and the same numbers: frontend/index.html's MUSIC table
(frames, head, headLen, aacStart, aacFrames, bpm, bars) was not touched, so every cue here is cut to exactly the
frame counts that table already holds (`frames`, `head_frames`, `head_len` below) - which fixes its tempo (`bpm`).
The High Peaks sources are in art/music-src/highpeaks/ (reggae-tinged chill house); earlier cues: v1/ v2/ v3/.

  bars       the loop's length in bars (4/4)
  head       None: the cue is only the loop. A number: the take's opening plays once and the loop
             starts that many seconds in (snapped to the take's beat), cut from wherever after
             loop_from fits best; the opening keeps ringing under it for `tail` seconds (default 2)
  loop_from  seconds into the take before which no loop may start (past its intro)
  game_lufs  how loud the cue should sit in the game (the music bar at 100); sets its MUSIC level
  model      "pro" (Lyria 3 Pro, a full song, $0.08) or "clip" (Lyria 3 Clip, 30 s, $0.04)
  ask_bpm    the tempo Lyria is asked for (the prompt says it too)
  unit_bars  a clip is too short to hold the whole loop: the loop is this many bars, played bars / unit_bars times
  frames, head_frames, head_len   what frontend/index.html's MUSIC table says, to the frame
"""

_COMMON = (
    "Instrumental only, no vocals, no spoken words, no samples of existing songs. Lo-fi and a little dirty, like a "
    "photocopied punk zine: dusty sampled drum breaks, detuned 8-bit square-wave and pulse-wave leads, a round sub "
    "bass, tape wobble and vinyl crackle, and dial-up modem chirps, floppy-drive clicks and static bursts used as "
    "percussion. ")

CUES = {
    "base": {
        "where": "the base game",
        "bpm": 105.003, "bars": 32, "head": None, "loop_from": 36, "game_lufs": -25,
        "model": "pro", "ask_bpm": 105, "frames": 3510854,
        "prompt": (
            "Key: B minor. Tempo: 105 BPM. A laid-back lo-fi glitch-hop groove for a hacker horror-comic game, easy "
            "to listen to for an hour. 105 BPM, B minor, 4/4. " + _COMMON +
            "A relaxed head-nodding boom-bap breakbeat, a warm simple sub bassline over Bm - G - D - A, soft muted "
            "chiptune arpeggios, and one catchy, slightly spooky square-wave hook that comes back again and again. "
            "Mid-tempo, spacious and not busy, mischievous rather than aggressive, never harsh, no screeching highs. "
            "The same steady groove from start to finish. Structure: [Groove] -> [Groove with the hook] -> [Groove "
            "with arpeggios] -> [Groove with the hook]. No intro, no build-ups, no drops, no breakdown, no fade-out."),
    },
    "menu": {
        "where": "the bonus buy menu",
        "bpm": 91.993, "bars": 16, "unit_bars": 8, "head": None, "loop_from": 0, "game_lufs": -27,
        "model": "clip", "ask_bpm": 92, "frames": 2003495,
        "prompt": (
            "Key: B minor. Tempo: 92 BPM. A sparse, lurking lo-fi loop for a hacker's menu screen in a horror-comic "
            "game. 92 BPM, B minor, 4/4. " + _COMMON +
            "Very little going on: a slow half-time kick and rimshot, a deep dark sub bass holding B, a quiet "
            "detuned square-wave motif of three or four notes that creeps around, an eerie theremin-like pad far "
            "away, soft static. Patient, sneaky and hypnotic. The same sparse loop from the first second to the "
            "last: no intro, no build-ups, no drops, no breakdown, no ending, no fade-out."),
    },
    "intro": {
        "where": "the bonus intro screen (waits for a click)",
        "bpm": 100.909, "bars": 8, "unit_bars": 8, "head": 6.632, "tail": .6, "loop_from": 6, "game_lufs": -24,
        "model": "clip", "ask_bpm": 101, "frames": 913310, "head_frames": 318331, "head_len": 347131,
        "prompt": (
            "Key: B minor. Tempo: 101 BPM. The announcement of a bonus round in a hacker horror-comic game: a short "
            "sting that drops straight into a groove. 101 BPM, B minor, 4/4. " + _COMMON +
            "It opens with a two-bar sting - a glitchy stutter, a spooky 1950s horror theremin swell and a big "
            "8-bit power-up arpeggio rising - and then, from the third bar, a bouncy breakbeat groove full of "
            "anticipation: punchy drums, a growling bass and a cheeky square-wave riff that repeats every two bars. "
            "Structure: [Sting, 2 bars] -> [Groove, steady and repeating until the end]. No breakdown, no ending, no "
            "fade-out."),
    },
    "bonus": {
        "where": "the bonus rounds (DATA DUMP, OUTBREAK, ZERO DAY)",
        "bpm": 128.0, "bars": 32, "head": None, "loop_from": 30, "game_lufs": -23,
        "model": "pro", "ask_bpm": 128, "frames": 2880000,
        "prompt": (
            "Key: B minor. Tempo: 128 BPM. Darker, faster breakbeat for a hacker horror-comic game's bonus round: the "
            "virus is spreading. 128 BPM, B minor, 4/4. " + _COMMON +
            "A driving, chopped breakbeat with punchy kicks and snares, a gritty distorted bassline over Bm - G - "
            "Em - F#m, urgent chiptune arpeggios, glitch stutters and a menacing but catchy square-wave lead that "
            "repeats. Exciting and tense, punk energy, yet tight and never chaotic or harsh. Structure: [Main groove "
            "with the lead] -> [Groove with arpeggios] -> [Main groove with the lead] -> [Groove with glitches]. No "
            "intro, no breakdown, no big drop, no fade-out."),
    },
    "total": {
        "where": "the bonus's TOTAL WIN screen (waits for a click)",
        "bpm": 119.95, "bars": 8, "unit_bars": 8, "head": 8.561, "tail": 1.2, "loop_from": 8, "game_lufs": -22,
        "model": "clip", "ask_bpm": 120, "frames": 768034, "head_frames": 410933, "head_len": 468533,
        "prompt": (
            "Key: D major. Tempo: 120 BPM. A triumphant chiptune victory fanfare for a hacker horror-comic game: the "
            "hack worked. 120 BPM, D major, 4/4. " + _COMMON +
            "It opens with a four-bar 8-bit fanfare - a bright rising square-wave arpeggio, a crash and a proud "
            "heroic melody - and then, from the fifth bar, a happy bouncing breakbeat groove over D - Bm - G - A "
            "with the fanfare melody repeating on a chip lead. Joyful and rewarding, not harsh. Structure: [Fanfare, "
            "4 bars] -> [Victory groove, steady and repeating until the end]. No breakdown, no ending, no fade-out."),
    },
}
