# SCREAMWARE

A hacker / horror-comic zine slot for Stake Engine: a crew's virus has taken over a city's screens, and the board is
the infected machine - a retro pop-up window torn open on a wall of xeroxed 1950s comics. Black ink, halftone dots,
one neon spot colour a scene, die-cut sticker symbols that are rigged and animated in Blender, and glitch effects on
everything.

It is a reskin of **High Peaks** ([zeqpz/skiiresort](https://github.com/zeqpz/skiiresort) at 28c7ced, this repo's first
commit 2eb3e5e): the 7x5 board with cluster pays and tumbles, cell multipliers, MINI / MINOR / MAJOR / GRAND jackpots
(10x / 50x / 250x / 2,500x the bet), five buy modes, RTP 96.50% in every mode and a 50,000x max win are High Peaks'
(and under it Falcos') math, unchanged. Internal ids (mode keys, symbol ids, event names, the math folder
`math-sdk/games/highpeaks`) are unchanged too; only what a player sees and hears is new.

The look borrows a STYLE (the comic art of a well-known hacker game) and nothing else: every name, mark, character
and line of text is our own. The fixed rule is in [docs/IDEATION.md](docs/IDEATION.md): no existing game's names,
logos or characters, no meme faces, no rude gestures.

How the name, the world, the frame, the symbols and the modes were picked (30 names scored, web-checked) is in
[docs/IDEATION.md](docs/IDEATION.md); the art direction in [art/screamware/STYLE.md](art/screamware/STYLE.md); every
generated piece's score, round by round, in [art/screamware/QA.md](art/screamware/QA.md).

## Names (Falcos -> High Peaks -> SCREAMWARE)

| Falcos id | High Peaks | SCREAMWARE |
| --- | --- | --- |
| chance (3x) | HIGHER CHANCE | **OVERCLOCK**: about 1.7x the bonus chance |
| fillup (100x) | STASH | **DATA DUMP**: collect sticky Data Chips (green / amber / red); the 3-bar gauge is the signal |
| premium (300x) | FRESH POWDER | **OUTBREAK**: 10 free spins, sticky cell multipliers |
| nitro (500x) | AVALANCHE SPIN | **MELTDOWN**: one spin, every cell preloaded |
| midnight (500x) | BLACK DIAMOND | **ZERO DAY**: the rare, biggest bonus |
| BS / DS scatters | PEAK Token / Black Diamond Token | **Scream Screen** (FS) / **Death Screen** (XFS) |
| GP column feature | Ice Bong | **Upload Tower**: its show is a data beam down the column (`frontend/uplink.js`) |
| ST / GT | Lift Pass / Gold Lift Pass | **DEL key** / gold **ALL key** |
| ZP | Lighter | **Glitch Bomb** |
| FDG / FDA / FDR | Buds | **Data Chips** |
| H1-H4 | Skis, Stash Jar, Snowboard, Goggles | The Screamer, Brain in a Jar, The Reaper, Chatter Teeth |
| L1-L5 | Cocoa, Joint, Brownie, Beanie, Pizza | Floppy Disk, Pixel Ghost, Pixel Skull, CCTV Camera, Hourglass |
| the yeti | a rigged character | nobody: the Watcher (a TV with a face) stood there until the owner had it taken out, 2026-11-30 |

## Play it locally

```
ClaudeRoblox\smukiez-slot\.venv\Scripts\python.exe rgs/mock_rgs.py 8855
```

then http://localhost:8855/index.html?sessionID=test&rgs_url=http://localhost:8855&lang=en&device=desktop
(`device=mobile` or `?mobile=1` for the phone tier; the jackpot round is
`...?replay=true&game=highpeaks&version=1&mode=base&event=1005&amount=1000000&rgs_url=http://localhost:8855&lang=en&device=desktop`).

## The symbols: sticker rigs, made and animated in Blender

Owner, 2026-11-30: "make all animations in blender mcp, split up / skeletonize everything ... icons feel alive".

1. `tools/screamware/cut_stickers.py` cuts a generated sheet into single stickers (`art/screamware/cut/`).
2. `tools/screamware/split.py bare` strips each sticker's white border; `split.py parts` cuts the art into LAYERS by
   `tools/screamware/rigspec.py` (what slides over what: a scythe under a hand, a lid on a jar, sweat drops, speed
   lines, pixel hearts) and paints in what a moved layer uncovers. Coordinates are read off the 1:1 grids
   `split.py`'s `qa/grid_*.jpg` (never off a scaled sheet).
3. `tools/screamware/blender/stickrig.py` builds, in live Blender over MCP, one mesh a layer and one ARMATURE a
   symbol: a root at its foot, a bone a layer, and inside the main layer a bone for every part that moves on its own
   (jaw, brow, hands, brain lobes, eyeballs on spring chains, a fuse ...). A bone owns a polygon of the mesh with a
   feathered edge, so skin stretches where parts meet instead of tearing. Spring bones (hair, eye stalks, fuse, smoke,
   cloth) are simulated - a damped spring kicked by what carries them - and baked to keys.
   `stickrig.render_symbol('H1')` renders its four clips (about 27 s; at most four symbols an MCP call).
4. `tools/screamware/blender/anims.py` is the acting: what every bone does on every frame of `land` (12 f, the slap),
   `idle` (32 f, played once now and then, from rest back to rest), `hit` (28 f, the win: the Screamer screams and his
   sweat flies, the jar's lid pops and the brain is zapped, the Reaper swings and cackles, the teeth hop and chatter,
   the floppy flips, the ghost swoons, the skull laughs, the camera nods, the hourglass turns over, the bomb swells
   and flashes, the keys are pressed twice, the tower strobes, the chips hop, the screens scream).
   **Pass 2 (2026-12-01, after Engine's "Poor animations"):** every symbol LANDS its own way (the jar's lid clanks, the
   scythe rocks, the teeth clack, the screens power on like a CRT, the camera swings on its bracket); every win is
   acted about twice as big with an animator's spacing - anticipation, an ease-out snap into the action, a held and
   vibrating climax, overshoot and a damped settle - with an impact flash that lifts the colours but never greys the
   ink, and comic FX timed to the accent (a burst behind, a halftone shock ring, impact lines, pixels). The win box is
   14 units (was 13), the landing's 13 (was 12).
   The exit (`burn`, 20 f) has five styles (`anims.EXIT`): **burst** (premiums, chips, tower: a colour-split shiver,
   torn into rows, a burst of its own pixels), **boom** (the bomb, bigger, with impact lines), **crumble** (the pixel
   lows: their big pixels drop away row by row like deleted data), **zap** (the screens and the camera: a CRT switched
   off - squashed to a bright line, the line to a dot, the dot pops), **wipe** (the DEL / ALL keys: deleted line by
   line under a white scan bar).
5. `tools/screamware/pack_sym.py` puts the white border and keyline back on every rendered FRAME (so the border hugs
   a jaw as it drops), adds a motion echo in the spot colour under a frame where the sticker travels fast, lays the
   effects behind and in front, checks that every clip starts and ends on the rest pose and nothing touches its box,
   and writes `frontend/assets/sym/d*/<ID>_<clip>.webp` (the idle at its full 30 fps since pass 2), the manifest and
   `frontend/assets/flat/<ID>.webp`. Then `tools/highpeaks/align_clips.py` and `centre_symbols.py` as before.

Working files are not in git (`art/screamware/parts`, `renders`, `final`, `qa`): steps 2-5 rebuild them. The rigs
are (`art/screamware/rigs/<ID>_hit.blend`).

## The page

`tools/screamware/reskin_front.py` MAKES `frontend/index.html` and `frontend/rules.js` from High Peaks' (commit
2eb3e5e) by exact-string edits (`front_edits.py`, `front_pass.css`), so it documents every change - edit those, not
the outputs. `tools/screamware/install_front.py` builds everything else in `frontend/assets` (scenes, the widened
window frame, jackpot pop-up windows, cards, lettering) from `art/screamware/raw` and code
(`zinekit.py`, `front_ui.py`, `front_type.py`). New scripts:

| file | what |
| --- | --- |
| `frontend/glitchfx.js` | `GlitchFX.burst / blocks / popups / wipe / scanlines / haunt`: colour-split tears, pixel blocks, the cascade of joke error windows on big wins, torn-strip and halftone wipes between scenes |
| `frontend/scenelife.js` | the scenes' life, inside the picture: hacked windows and the billboard flicker and flash, monitors roll, MELTDOWN's lightning |
| `frontend/uplink.js` | the Upload Tower's beam (was `icebong.js`) |
| `frontend/boardfx.js` | `BoardFX`: the comic + glitch effects on the round's beats - a sound effect per paid cluster (AAAH! ZZAP! SHNK! ...) with a halftone shock ring, ink splats and pixels, the window's shake and a scanline sweep; speed lines and paper dust on the falls; badge slice-glitches; a CRT flash per scatter and TV static on the reels still to land; KA-BLAM!; the DEL / ALL key's typed DOS command; sparks off the upload beam; the big win's sunburst, confetti and screen tear; the page tear into, out of and after a bonus. One particle canvas on a desktop, none on a phone. Hooks: `front_edits.py` (BOARD FX block); pictures: `tools/screamware/fx_sprites.py` -> `assets/fx/noise.webp`, `sun.webp`; checks: `qa_shots.py fx_*`, `qa_burst_wipe.py` |

### The phone tier (Engine's iPhone 12, 2026-12-05)

Engine: "We've tested the game on an iPhone 12, running iOS 18.6.2. The game crashes shortly after initiating a play
or shortly after re-entering the game" - Safari killing the page for memory. SCREAMWARE was made from High Peaks
before High Peaks got its phone tier (zeqpz/skiiresort 5670905, the same note on 2026-11-30), so the base game under
the new visuals still ran its desktop self on a phone. `tools/screamware/front_phone.py` (applied last by
`reskin_front.py`) carries High Peaks' phone tier over and adds what this page needed. A phone (`window.MOBILE`,
`html.mob`; `?mobile=1|0` forces it) gets, desktop untouched:
- no filters, backdrop blurs or blend modes; nothing the size of the screen, the board or a reel animates or is a
  layer of its own (no 3D stage, camera moves, board pop / thud / lean-in / shake / settle, scanline sweep, reel
  static; the glitch holder is not a fixed layer and is not drawn while empty); screens cut instead of cross-fading;
  nothing animates at rest; no scene canvas, no board-FX canvas (the sound words are pictures, their canvases let go)
- symbols: no idle clips, win and exit clips held at 60% (textures 80 -> 26 MB); no burst kits or smears cut ahead,
  the burst canvas only while one tears
- music streamed through one `<audio>` element, never decoded; the 222 effects mono at 32 kHz, decoded in turn
  (decoded sound 101 -> 21 MB)
- the pictures that wait for the game (win screens, Bonus panel, bonus scenes) cached, not held; the Bonus panel's
  pictures from phone copies (`tools/screamware/phone_art.py` -> `assets/m/menu/`, 18.6 -> 6.8 MB decoded)

Checks (headless Chrome as an iPhone 12, mock RGS on :8855):
- `tools/screamware/qa/phone_mem.py OUT.json` - one session on fixed books (spins, big win, the Bonus panel, all
  five bought modes, a jackpot round): what WebKit is certain to hold, step by step, and Chrome's own totals
- `tools/screamware/qa/phone_play.py [--landscape]` - the same played BY TOUCH (a real finger's hit test), every mode
  to its end, then a bonus reloaded in its middle (re-entry: the open round settled and told, the next spin plays)
- `tools/screamware/qa/phone_art_sizes.py` - how big a phone draws the panel's pictures and the win titles
- the sister games' yardstick: zeqpz/falcos `tools/falcos/qa/mem_trace.js` (Power Outage, which passes on Engine's
  iPhone 12: ~300 MB board / ~310 panel / ~400 bonus peak)

Measured 2026-12-05 (same fixed books, before -> after, on the page with the owner's 2026-12-02 pass): `phone_mem.py`
WebKit model peak 492 -> 108 MB (with sound 593 -> 128), textures 80 -> 26, worst layer 306 -> 36, decoded sound
101 -> 21; Chrome's OS private peak 1399 -> 913. The Falcos yardstick: board 302, Bonus panel 292, bonus peak 377, no
errors, no crash (Power Outage ~298 / 309 / 397). Published on Engine as front v7.

Engine on v7, 2026-12-06: "the game still crashes after a few spins ... usually due to the device running out of
memory". What was left: the board's frame. It is one picture the size of the board lying over the board's WebGL
canvas, so WebKit gives it a layer of its own - backed at its LAYOUT box x 3^2 x 4, which under #app's
`transform: scale(~.35)` is the unscaled board: 42 MB upright, 53 MB on its side, held for the whole session, for a
picture whose middle is clear. Power Outage, which passes Engine's iPhone 12, had cut its frame into four bars
(its review 3). On a phone now (v8):
- the frame is its four bands and the bits that hang into the opening (`tools/screamware/phone_frame.py` ->
  `assets/m/frame/`, one set per frame shape, swapped on the same media query as the `<picture>`); `#paintframe`
  stays as the frame's box, drawing nothing
- on an iPhone (`html.wkfit`: every iOS browser is WebKit) each piece and the logo are laid out at the size they show
  (`--pf`, #app's scale) and scaled back up by a transform of their own, so WebKit backs them at the pixels they show
  (Chrome draws a layer at its shown scale already, and drew these a touch softer, so it keeps them as they are)
- DATA DUMP's summary cuts in and out (its fade was a board-sized layer, ~22 MB, its logo's slam ~9)

Frame + logo layers 42.4 + 5.2 -> 2.1 + 0.6 MB upright, 52.7 + 3.6 -> 1.3 + 0.2 on its side (`qa/phone_frame_ab.js`, which also
shoots the board with the pieces and with the whole picture put back: the same frame, in Chrome and in WebKit).
`iosprobe3.py --boot` (the shared WebKit model, which does not count the pieces): peak 97.5 -> 55.6 MB, board
79.4 -> 36.9 (Power Outage 41.9 / 29.2). `phone_play.py --layers` adds a census EVERY FRAME of the layers running
animations make and of every live canvas, per phase - the half-second samplers can miss a short one.

Not checked on a real iPhone; the streamed music and the mono effects have not been listened to.

`tools/screamware/qa_shots.py OUT SCENARIO [WxH] [device]` photographs moments of the real game in headless Chrome
(intro, scene, menu, rules, bigwin, beam, popups, scenes, spins N, buy MODE, replay1005).
`tools/screamware/qa_burst_wipe.py [scale ...]` checks that nothing of a burst is left on the burst canvas once it is over,
at browser zooms below and above 1 (the canvas is wiped in its own pixels, `shardWipe`).

## Sound

All effects and the five music cues were remade under the old file names (`tools/screamware/sfx/`: Seed Audio takes
plus synthesis for everything that must be pitched or loop exactly; music from Lyria, cut to the old frame counts).
The HUD's and the intro's sounds are unchanged. Needs a local `.venv` with soundfile, pyloudnorm, imageio-ffmpeg.

## Art and money

Images: `tools/screamware/orgen.py <job.json>` (OpenRouter; the key is read from `~/Documents/gamdevkey.txt`, never
stored here; jobs in `art/screamware/jobs/`, every call's cost in `art/screamware/cost_log.jsonl`). Three rounds, each
scored: exploration, production sheets at 3072x2048 and scenes at 4K, then the page's lettering and cards.
About $1.48 of images and $0.59 of sound in all.

## Layout

| Part | Where |
| --- | --- |
| Front end | `frontend/` - visuals, UI, animation, sound. No outcome math. |
| Math | `math-sdk/games/highpeaks/` - unchanged from High Peaks (config, books, lookup tables). |
| Local RGS | `rgs/mock_rgs.py [port]` - a stand-in for the Stake Engine RGS, for testing only. |
| Tools | `tools/screamware/` (this game), `tools/highpeaks/`, `tools/music/` (inherited). |

Design and rules: [DESIGN.md](DESIGN.md) (High Peaks' and Falcos' design; every rule applies under the names above).

## Owner's notes of 2026-11-30 (after the first Engine build)

- **The spin's glow stays inside the window.** Every spin flashed a soft glow round the OUTSIDE of the board's box
  (`.board::after`, an outer box-shadow, ~24 px past the frame): beyond the pop-up window's ink border it read as a
  glitch. It is an inset glow on the glass inside the frame's opening now, under the frame picture; a win's
  `.frameglow` is inset too (`tools/screamware/front_pass.css`, last block).
- **Every button answers while a round plays** (`setButtons`): auto play, Bonus Buy and the bet. The bet buttons choose
  the NEXT round's bet (`selBet()`); a round in play keeps the bet it was staked at (`state.roundBet`, read by `bet()`),
  because every win it shows is worked out from it. Not in a replay, and not before the page is connected.
- **The Bonus Buy panel and the game info page pause a round in play** (`Pause`): the outcome was fixed when the round
  was staked, so only its telling waits - `hold()` and `delay()`, which every step of a round goes through, wait at
  `Pause.gate()` until the panel is gone; what is already moving finishes. A buy confirmed meanwhile starts when that
  round is over (`buyRound`). Nothing in Engine's published requirements or our review notes forbids pausing the
  presentation; no explicit rule either way was found.
- All three are edits in `tools/screamware/front_edits.py` (`INDEX_AFTER +=`), applied by `reskin_front.py`.
