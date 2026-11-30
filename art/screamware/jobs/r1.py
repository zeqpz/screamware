"""Round 1 - exploration sheets: style anchor for symbols, logo options, two scene concepts.

  python art/screamware/jobs/r1.py  -> art/screamware/jobs/r1.json   then   python tools/screamware/orgen.py <json>
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import STYLE, STICKER, PIXEL, NO_IP

HI = [
    "top left - THE SCREAMER: head and hands of a sweating 1950s comic-book everyman in a white shirt and narrow tie, "
    "both hands clawing his cheeks, mouth stretched open in a huge scream, eyes bulging, sweat drops flying; spot "
    "colour acid green #B8FF1F",
    "top middle - BRAIN IN A JAR: a human brain floating in a glass specimen jar with a screw lid, two wires with "
    "electrodes stuck into it, bubbles rising, a small blank paper label on the glass; spot colour hot magenta #FF2E93",
    "top right - THE REAPER: a hooded grim reaper bust, a grinning skull inside the deep hood, a bony hand holding a "
    "scythe whose blade is drawn as chunky black-and-white pixel art; spot colour electric violet #8A3CFF",
    "bottom left - CHATTER TEETH: a pair of wind-up novelty chattering teeth wide open, two googly eyeballs on "
    "springy stalks above them, a wind-up key on the side, motion lines; spot colour electric cyan #1FC8FF",
    "bottom middle - SCREAM SCREEN: a small chunky retro CRT computer monitor whose glowing screen shows a huge open "
    "screaming mouth with teeth, scanlines on the glass, the letters FS in bold comic lettering on the plastic under "
    "the screen; the screen glows acid green #B8FF1F with a cyan and magenta glitch split on its edges",
    "bottom right - GLITCH BOMB: a round black cartoon bomb with a lit sparking fuse, a white pixel-art skull decal "
    "on its side, small square glitch blocks breaking off its edge; spot colour warning yellow #FFE312 on the sparks",
]

LO = [
    "top left - FLOPPY DISK, spot colour electric blue #2F6BFF",
    "top middle - GHOST with heart-shaped eyes, white body, hot magenta #FF2E93 hearts",
    "top right - SKULL, spot colour warning yellow #FFE312",
    "bottom left - CCTV SECURITY CAMERA on a wall bracket with a recording light, spot colour signal red #FF3B2F",
    "bottom middle - HOURGLASS WAIT CURSOR, spot colour orange #FF8A1F",
    "bottom right - WARNING TRIANGLE with a big question mark in it, warning yellow #FFE312 and black",
]

jobs = [
    dict(name="r1_hi_sheet", aspect_ratio="3:2", background="transparent",
         prompt="A sheet of six separate stickers for a slot machine game, laid out in a 3 by 2 grid with generous "
                "transparent space between them, each the same size and centred in its cell. " + STICKER + " The "
                "six stickers:\n- " + "\n- ".join(HI) + "\n\n" + STYLE + " " + NO_IP +
                " The letters FS on the monitor are the only text."),
    dict(name="r1_lo_sheet", aspect_ratio="3:2", background="transparent",
         prompt="A sheet of six separate stickers for a slot machine game, laid out in a 3 by 2 grid with generous "
                "transparent space between them, each the same size and centred in its cell. " + STICKER + " " +
                PIXEL + " A slight off-register halftone shadow under each pixel icon. The six icons:\n- " +
                "\n- ".join(LO) + "\n\n" + NO_IP + " The question mark is the only character."),
    dict(name="r1_logo_sheet", aspect_ratio="3:2", background="transparent",
         prompt="Four alternative title logos for a video game called SCREAMWARE, in a 2 by 2 grid with clear "
                "transparent space between them, on a fully transparent background. Each spells the single word "
                "SCREAMWARE exactly (S-C-R-E-A-M-W-A-R-E), all ten letters, nothing else written.\n"
                "- top left: drippy horror-comic letters - white letter faces, heavy black ink outline, ink drips "
                "falling off the bottoms, a hard acid green #B8FF1F shadow printed off-register, halftone dots in the "
                "shadow.\n"
                "- top right: a chunky blocky pixel font sliced by horizontal glitch offsets, cyan and magenta "
                "colour split on the edges, sitting in a black-and-white retro computer window title bar with "
                "minimise, maximise and close buttons.\n"
                "- bottom left: bold slanted comic-book shout lettering exploding out of a jagged white speech-bubble "
                "starburst, black ink, hot magenta #FF2E93 drop shadow, speed lines.\n"
                "- bottom right: cut-and-paste xerox letters, each letter on its own torn scrap of comic-book page "
                "with halftone, taped down at angles, acid green and black.\n\n" + STYLE),
    dict(name="r1_bg_wall", aspect_ratio="16:9",
         prompt="A wide video-game background, landscape 16:9: the back wall of a hacker crew's hideout, plastered "
                "floor to ceiling with xeroxed comic-book posters - screaming faces, pixel skulls, a brain in a jar, "
                "grim reapers, giant eyes - torn strips, peeling stickers and tape, a stack of old CRT monitors "
                "glowing at the left edge, tangled cables, retro computer pop-up warning windows pasted up like "
                "posters (their title bars and buttons only, no readable words). The middle 60 percent of the "
                "picture is calmer and darker (a slot machine board will cover it): plain posters, bigger shapes, "
                "less detail. Spot colour: acid green #B8FF1F only, on black and white. " + STYLE + " " + NO_IP),
    dict(name="r1_bg_city", aspect_ratio="16:9",
         prompt="A wide video-game background, landscape 16:9: a West Coast city street at night seen from a "
                "rooftop, steep hills of old wooden houses and telephone wires, every billboard and window hacked to "
                "show a giant screaming comic face or a pixel skull, security cameras on every pole, a big moon. The "
                "middle 60 percent of the picture is calmer and darker (a slot machine board will cover it): sky "
                "and far buildings, little detail. Spot colour: acid green #B8FF1F only, on black and white. " +
                STYLE + " " + NO_IP),
]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "r1.json")
    json.dump(jobs, open(out, "w"), indent=1)
    print(out, len(jobs))
