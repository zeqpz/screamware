# SCREAMWARE art - quality rounds

Each piece goes through up to three generate -> check rounds. A check scores every candidate 1-5 on:
**Style** (xerox comic ink + halftone + one spot colour, matches the anchor), **Read** (clear at board size, ~110 px,
distinct silhouette and colour from its neighbours), **Craft** (no AI tells: melted hands, garbled letters, broken
symmetry, smeary halftone, stray marks), **Theme** (says SCREAMWARE / hacker horror-comic), **Safe** (original, no
IP, nothing Stake would reject). A piece passes at 20/25 with no score under 4.

## Round 1 (2026-11-30, $0.20, 5 calls) - exploration

| sheet | candidate | Style | Read | Craft | Theme | Safe | total | verdict |
|---|---|---|---|---|---|---|---|---|
| r1_hi_sheet | H1 Screamer | 5 | 5 | 5 | 5 | 5 | 25 | **pass** - the style anchor for everything else |
| | H2 Brain in a Jar | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | H3 Reaper (pixel scythe) | 5 | 4 | 5 | 5 | 5 | 24 | pass (the scythe pokes high; fine on a sticker) |
| | H4 Chatter Teeth | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | BS Scream Screen (FS) | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | ZP Glitch Bomb | 5 | 5 | 4 | 5 | 5 | 24 | pass |
| r1_lo_sheet | L1-L5 + ? pixel stickers | 2 | 5 | 4 | 4 | 5 | 20 | **fail on Style**: clean digital pixel art, no ink grit, no halftone, no off-register - next to the highs they read as stock emoji ("generic AI" risk). Redo in round 2 printed through the same xerox. |
| r1_logo_sheet | drippy horror letters | 4 | 5 | 5 | 4 | 5 | 23 | runner-up - drippy horror type is common |
| | glitch pixel title bar | 4 | 4 | 5 | 5 | 5 | 22 | the board is already a window: redundant on the frame |
| | comic shout starburst | 5 | 5 | 4 | 4 | 5 | 23 | runner-up |
| | ransom-note xerox letters + screaming faces | 5 | 4 | 5 | 5 | 5 | 24 | **pick** - the most "zine", and the faces carry the name; round 2 makes the letters bigger and punchier |
| r1_bg_city | city on the hills at night, hacked windows | 5 | 5 | 5 | 5 | 4 | 24 | **pick: base game scene** (Safe 4: a generic suspension bridge, keep it far and generic) |
| r1_bg_wall | hideout poster wall collage | 5 | 5 | 5 | 5 | 5 | 25 | **pick: a bonus scene** (spot colour swapped per mode) |

Lessons for the next rounds: the text-only prompt + `style.py` fragment nails the look; "the middle 60 percent calmer
and darker" gives a clean board area; ask for transparency and cut stickers by their white border.

## Round 2 (2026-11-30, $1.01, 10 calls) - production sheets at 3072x2048, scenes at 3840x2160

Cut into single stickers by `tools/screamware/cut_stickers.py` -> `art/screamware/cut/<sheet>_<n>.png` (reading order).

| sheet | candidate | Style | Read | Craft | Theme | Safe | total | verdict |
|---|---|---|---|---|---|---|---|---|
| r2_hi_sheet | 0 Screamer (H1), 1 Brain Jar (H2), 2 Reaper (H3), 3 Chatter Teeth (H4), 4 Scream Screen (BS), 5 Glitch Bomb (ZP) | 5 | 5 | 5 | 5 | 5 | 25 | **all six pass** - the r1 designs held at 3x the pixels |
| r2_feat_sheet | 0 Death Screen XFS (DS) | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | 1 Upload Tower (GP) | 5 | 4 | 5 | 4 | 5 | 23 | pass (the signal rings read a little like wings; the animation makes them flicker as lightning) |
| | 2 DEL key (ST), 3 gold ALL key (GT) | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | 4 ? warning triangle (JP) | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | 5 skull chip | 5 | 4 | 5 | 5 | 5 | 24 | spare (the chips below have a clear middle for the value) |
| r2_chip_sheet | 0-2 Data Chips green / amber / red (FDG / FDA / FDR) | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| | 3 bonus button, 4 signal bars, 5 cursor | 5 | 5 | 5 | 5 | 5 | 25 | pass (UI pieces) |
| r2_lo_sheet | 0 Floppy (L1), 1 Ghost (L2), 2 Skull (L3), 3 CCTV (L4), 4 Hourglass (L5) | 4 | 5 | 5 | 4 | 5 | 23 | **pass** - printed through the xerox now (grain, dither, off-register); 5 skull-and-crossbones = spare |
| r2_logo | 0 ransom letters + two screaming faces | 5 | 5 | 5 | 5 | 5 | 25 | **the logo** |
| | 1 the A as a screaming mouth | 5 | 3 | 5 | 5 | 5 | 23 | spare - reads SCRE-MWARE at small size |
| r2_watcher | six TV faces (idle, nervous, happy, OMG, mind blown, deadpan) | 5 | 5 | 4 | 5 | 5 | 24 | pass - the set stays on model in all six |
| r2_frame | pop-up window frame | 5 | 5 | 5 | 5 | 5 | 25 | pass - its opening is 1.125:1, the board needs 1.475:1: widened by code (the title and status bars have plain stretches) |
| r2_bg_city | base scene, 4K | 5 | 5 | 5 | 5 | 4 | 24 | pass |
| r2_bg_wall_cyan | OUTBREAK scene, 4K | 5 | 5 | 5 | 5 | 5 | 25 | pass |
| r2_bg_lair | ZERO DAY scene, 4K | 5 | 5 | 5 | 5 | 5 | 25 | pass |

## Round 3 (2026-11-30, $0.28, 3 calls) - the page's lettering and cards, and what the rigs showed up

| piece | how | verdict |
|---|---|---|
| r3_titles (3072x2048): BIG / MEGA / EPIC / TOTAL WIN comic shout lettering | generated, cut by `front_type.py` | pass - each tier its own colour and burst; read in the game at 1600x900 |
| r3_modes (3072x2048): the five mode logos (OVERCLOCK, DATA DUMP, OUTBREAK, MELTDOWN, ZERO DAY) | generated | pass |
| r3_outbreak (1536x1024): the OUTBREAK logo again | generated | redone alone by the page pass (why the first was set aside was not written down) |
| numerals, the ransom-note alphabet, jackpot windows, feature cards, board backing, Bonus Buy cards | drawn in code (`zinekit.py`, `front_ui.py`, `front_type.py`) from the picked art | pass - no model call spent |
| hidden areas under moving parts (scythe pole over the cloak, jar mouth under the lid, ghost under its hearts) | painted in by `split.py` (inpaint only where art stands on both sides; flat paper or ink where that reads truer) | pass at board size; no model call needed |

What the rigs showed up and how it was fixed, clip by clip, is in the notes of `tools/screamware/blender/`:
a ghost scythe (the pole's colour key also dropped the blade's thick outline), eye stalks that folded over (spring
too loose), idles that did not start on the rest pose, bursts cut by the clip's box, an exit flash that filled the
cell white. Every clip now passes `pack_sym.py`'s checks (rest pose at both ends, nothing on the box's edge).

Still open for a later round: the Watcher is six stills swapped by the page, not a Blender clip; lobby covers and
tiles; a listen through the new sounds.
