"""Round 2 - production sheets (3072x2048, six stickers at ~900 px), logo refinement, the Watcher, the board frame.

  python art/screamware/jobs/r2.py  -> r2.json   then   python tools/screamware/orgen.py art/screamware/jobs/r2.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import STYLE, STICKER, PIXEL, NO_IP

R = "art/screamware/raw/"
F = "art/screamware/refs/"
SHEET = ("A sheet of six separate stickers for a slot machine game, laid out in a 3 by 2 grid with generous "
         "transparent space between them, each the same size and centred in its cell, each filling about 80 percent "
         "of its cell. ")
MATCH = ("Match the reference sheet's drawing style EXACTLY: the same ink weight, the same coarse halftone dots, "
         "the same off-register spot colour, the same thick white sticker border and black keyline, the same xerox "
         "grain. ")

HI = [
    "top left - THE SCREAMER (redraw the reference's screaming man exactly: sweating 1950s comic everyman, both "
    "hands clawing his cheeks, huge scream, acid green #B8FF1F skin tone)",
    "top middle - BRAIN IN A JAR (exactly as the reference, hot magenta #FF2E93, blank label)",
    "top right - THE REAPER (exactly as the reference, electric violet #8A3CFF hood, pixel-art scythe blade, keep "
    "the scythe inside the sticker)",
    "bottom left - CHATTER TEETH (exactly as the reference, electric cyan #1FC8FF gums, googly eyes on springs)",
    "bottom middle - SCREAM SCREEN, letters FS (exactly as the reference: cream retro CRT monitor, acid green screen "
    "with a screaming mouth, cyan and magenta glitch on the screen edges)",
    "bottom right - GLITCH BOMB (exactly as the reference: black bomb, pixel skull decal, sparking fuse in warning "
    "yellow #FFE312, glitch blocks)",
]

FEAT = [
    "top left - DEATH SCREEN, letters XFS: the twin of the reference's FS monitor but evil - a BLACK retro CRT "
    "monitor with a cracked casing, its screen glowing hot magenta #FF2E93 and showing a grinning skull with glitch "
    "slices through it, the letters XFS in bold comic lettering on the casing under the screen",
    "top middle - UPLOAD TOWER: a tall lattice radio transmission mast seen straight on, jagged lightning-bolt signal "
    "rings radiating from its tip, a little pixel-art down arrow sign bolted to its base; spot colour electric cyan "
    "#1FC8FF on the signal rings",
    "top right - DEL KEY: one chunky old mechanical keyboard keycap seen at three-quarters, the letters DEL printed "
    "on its top, cracks and grime, motion lines as if it was just slammed; spot colour signal red #FF3B2F",
    "bottom left - ALL KEY: the same chunky keycap but solid shining GOLD, the letters ALL printed on its top, ink "
    "sparkles round it; spot colour gold #FFC21F",
    "bottom middle - ALERT: a warning triangle sign with a huge question mark, black ink and warning yellow #FFE312, "
    "halftone, a couple of sweat-drop style alarm marks flying off it",
    "bottom right - DATA CHIP: a square black computer microchip with silver pins on all four sides, a glowing "
    "acid green #B8FF1F circuit pattern and a small grinning skull printed on top, its middle a plain dark square",
]

CHIPS = [
    "top left - DATA CHIP GREEN: a square black computer microchip with silver pins on all four sides, glowing acid "
    "green #B8FF1F circuit traces, a small grinning skull printed in one corner, the chip's middle a plain dark "
    "square (a number goes there later)",
    "top middle - DATA CHIP AMBER: the same chip, glowing amber #FFB31F traces, slightly bigger glow",
    "top right - DATA CHIP RED: the same chip, glowing signal red #FF3B2F traces, cracked and smoking a little",
    "bottom left - BONUS BUTTON: a round comic-book starburst badge with a black retro computer window inside it, a "
    "pixel skull on its screen, hot magenta #FF2E93 and acid green #B8FF1F; no letters",
    "bottom middle - SIGNAL BARS: four rising signal-strength bars like a phone's, the first three filled acid green "
    "#B8FF1F, the last one empty, ink outlines",
    "bottom right - TINY CURSOR: a classic arrow mouse pointer with a pixel-art outline, white with black ink, a few "
    "motion lines",
]

LO = [
    "top left - FLOPPY DISK, spot colour electric blue #2F6BFF",
    "top middle - GHOST with heart-shaped eyes, white body, hot magenta #FF2E93 hearts",
    "top right - SKULL, spot colour warning yellow #FFE312",
    "bottom left - CCTV SECURITY CAMERA on a wall bracket with a red recording light, spot colour signal red #FF3B2F",
    "bottom middle - HOURGLASS WAIT CURSOR, spot colour orange #FF8A1F",
    "bottom right - an alternative SKULL AND CROSSBONES, spot colour warning yellow #FFE312",
]

WATCHER = [
    "top left - IDLE: bored half-lidded eyes glancing to the side, flat mouth",
    "top middle - NERVOUS: wide eyes, sweat drops flying, teeth clenched in a grimace",
    "top right - HAPPY: big grin full of teeth, eyes squeezed into happy arcs",
    "bottom left - OMG: eyes bulging out on stalks, mouth stretched open in a huge scream, hands of static lines",
    "bottom middle - MIND BLOWN: spiral hypno-eyes, mouth hanging open, little lightning bolts off the antennas",
    "bottom right - DEADPAN: one eyebrow raised, flat unimpressed stare",
]

jobs = [
    dict(name="r2_hi_sheet", aspect_ratio="3:2", size="3072x2048", background="transparent",
         refs=[R + "r1_hi_sheet.png"],
         prompt=SHEET + STICKER + " Redraw the reference sheet at a much higher resolution with finer ink detail, "
                "keeping every design, pose and colour. The six stickers:\n- " + "\n- ".join(HI) + "\n\n" + MATCH +
                STYLE + " " + NO_IP + " The letters FS are the only text."),
    dict(name="r2_feat_sheet", aspect_ratio="3:2", size="3072x2048", background="transparent",
         refs=[R + "r1_hi_sheet.png"],
         prompt=SHEET + STICKER + " Six NEW stickers for the same game:\n- " + "\n- ".join(FEAT) + "\n\n" + MATCH +
                STYLE + " " + NO_IP + " The only text: XFS, DEL, ALL and the question mark."),
    dict(name="r2_chip_sheet", aspect_ratio="3:2", size="3072x2048", background="transparent",
         refs=[R + "r1_hi_sheet.png"],
         prompt=SHEET + STICKER + " Six NEW stickers for the same game:\n- " + "\n- ".join(CHIPS) + "\n\n" + MATCH +
                STYLE + " " + NO_IP),
    dict(name="r2_lo_sheet", aspect_ratio="3:2", size="3072x2048", background="transparent",
         refs=[R + "r1_hi_sheet.png", R + "r1_lo_sheet.png"],
         prompt=SHEET + STICKER + " " + PIXEL + " The pixel art is PRINTED THROUGH A CHEAP PHOTOCOPIER like the first "
                "reference sheet: black ink pixel outlines with slight ink bleed, coarse halftone dots instead of "
                "flat fills on the shaded side, the spot colour printed off-register by a few pixels, xerox grain and "
                "toner specks over it, a hand-drawn ink shadow - so they sit beside the comic-ink stickers of the "
                "first reference as one set, not as clean digital emoji. Designs follow the second reference. The six "
                "icons:\n- " + "\n- ".join(LO) + "\n\n" + NO_IP),
    dict(name="r2_logo", aspect_ratio="3:2", background="transparent",
         refs=[F + "logo_ransom_r1.png"],
         prompt="Two alternative versions of a video game title logo, one above the other with clear transparent "
                "space between them, on a fully transparent background. Each spells the single word SCREAMWARE "
                "exactly (S-C-R-E-A-M-W-A-R-E, ten letters), nothing else written. Both refine the reference: "
                "cut-and-paste ransom-note letters, each letter on its own torn scrap of xeroxed comic-book page, taped "
                "down at slight angles, mixing black-on-white, white-on-black and black-on-acid-green #B8FF1F scraps, "
                "one or two scraps hot magenta #FF2E93. Make the letters BIG, heavy and readable at small size, the "
                "scraps tight together so the word reads as one solid block.\n"
                "- top version: two of the scraps show a tiny screaming 1950s comic face peeking past the letters "
                "(like the reference).\n"
                "- bottom version: the A of SCREAM is a screaming mouth shape, no faces.\n\n" + STYLE),
    dict(name="r2_watcher", aspect_ratio="3:2", background="transparent",
         refs=[F + "bs_crt_r1.png"],
         prompt="A character model sheet on a fully transparent background, six panels in a 3 by 2 grid with clear "
                "space between them: THE WATCHER, the same 1970s wood-panelled television set in every panel (chunky "
                "box TV on four short legs, rabbit-ear antennas, two dials on the side), drawn identically each time "
                "from the front. Its screen is its face: a cartoon face drawn in glowing acid green #B8FF1F lines on "
                "the dark screen, with scanlines. Six expressions:\n- " + "\n- ".join(WATCHER) + "\n\nEach TV has a "
                "thick white sticker border and black keyline like the reference. " + STYLE + " " + NO_IP),
    dict(name="r2_frame", aspect_ratio="1:1", size="2048x2048", background="transparent",
         prompt="The frame for a slot machine game board, drawn as a giant retro computer pop-up WINDOW in comic ink: "
                "a thick window border with chunky bevelled edges, a tall title bar across the top with minimise, "
                "maximise and close buttons at its right end and an EMPTY blank space in the middle of the title bar "
                "(a logo goes there later), a scroll-bar strip down the right side, a status bar along the bottom. The "
                "inside of the window (the content area, about 82 percent of the width and 64 percent of the height) "
                "is COMPLETELY EMPTY AND TRANSPARENT. Hacker touches on the frame: a few peeling stickers (pixel "
                "skull, lightning bolt, an eyeball), strips of tape, a cracked corner with a spiderweb crack, ink "
                "drips. Black ink, xerox-white window chrome with halftone shading, acid green #B8FF1F as the spot "
                "colour on the title bar and the buttons. Seen straight on, perfectly rectangular and symmetric. " +
                STYLE + " " + NO_IP + " No letters anywhere."),
]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "r2.json")
    json.dump(jobs, open(out, "w"), indent=1)
    print(out, len(jobs))
