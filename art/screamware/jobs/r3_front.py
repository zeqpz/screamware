"""Round 3 - front-end lettering (the front-end reskin, 2026-11-30): the win titles and the five mode logos.

  python art/screamware/jobs/r3_front.py  -> r3_titles.json, r3_modes.json
  FALCOS_PAR=1 python tools/screamware/orgen.py art/screamware/jobs/r3_titles.json      (one call at a time)
  FALCOS_PAR=1 python tools/screamware/orgen.py art/screamware/jobs/r3_modes.json

Everything else the front end needed (frame widening, plates, pop-up windows, ransom-note letters, win numerals,
bonus-buy cards) is made by code: tools/screamware/install_front.py.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import STYLE, STICKER, NO_IP

R = "art/screamware/raw/"
MATCH = ("Match the reference sheet's drawing style EXACTLY: the same ink weight, the same coarse halftone dots, the "
         "same off-register spot colour, the same thick white sticker border and black keyline, the same xerox grain. ")
SHOUT = ("Each is huge comic-book SHOUT lettering on ONE line, like the POW and WHAM sound-effect lettering of "
         "1950s-60s comic books: fat, heavy, slightly slanted block capitals, every letter clearly formed and easy to "
         "read, a thick black ink outline, a solid black hard drop block behind the letters down and to the right, "
         "coarse halftone dots shading the lower half of each letter, a few ink speed lines and sparks round it. ")

TITLES = [
    "top left: the two words BIG WIN - letters acid green #B8FF1F",
    "top right: the two words MEGA WIN - letters hot magenta #FF2E93, a jagged comic starburst behind the words",
    "bottom left: the two words EPIC WIN - letters half acid green #B8FF1F and half hot magenta #FF2E93, thin "
    "electric cyan #1FC8FF glitch slices cut through them, little lightning bolts round it - the wildest of the four, "
    "but every letter still easy to read",
    "bottom right: the two words TOTAL WIN - letters warning yellow #FFE312",
]

MODES = [
    "row 1 left: the word OVERCLOCK - letters acid green #B8FF1F, speed lines streaking off it",
    "row 1 right: the two words DATA DUMP - letters warning yellow #FFE312, two or three tiny microchips tumbling "
    "beside it",
    "row 2 left: the word OUTBREAK - letters electric cyan #1FC8FF, small pixel-art bugs crawling off its edges",
    "row 2 right: the word MELTDOWN - letters electric violet #8A3CFF, the bottoms of the letters dripping as if "
    "melting, a lightning bolt behind it",
    "row 3 left: the two words ZERO DAY - letters hot magenta #FF2E93, a small grinning pixel-art skull beside it",
    "row 3 right: NO WORDS - an empty comic-book explosion starburst seen straight on: a big jagged many-pointed "
    "burst, white inside with coarse halftone dots toward its spikes, acid green #B8FF1F spikes, a second hot magenta "
    "#FF2E93 burst peeking out behind it, its wide middle left plain and empty",
]

titles = dict(
    name="r3_titles", aspect_ratio="3:2", size="3072x2048", background="transparent", refs=[R + "r2_hi_sheet.png"],
    prompt="A sheet of four separate title stickers for a slot machine game, laid out in a 2 by 2 grid with generous "
           "transparent space between them, each centred in its cell and filling about 88 percent of its cell's "
           "width. " + SHOUT + STICKER + " The four titles, spelled EXACTLY as written:\n- " + "\n- ".join(TITLES) +
           "\n\n" + MATCH + STYLE + " " + NO_IP + " The only text on the sheet is those four titles: BIG WIN, "
           "MEGA WIN, EPIC WIN, TOTAL WIN.")

modes = dict(
    name="r3_modes", aspect_ratio="3:2", size="3072x2048", background="transparent", refs=[R + "r2_hi_sheet.png"],
    prompt="A sheet of six separate stickers for a slot machine game, laid out in a grid of 2 columns by 3 rows with "
           "generous transparent space between them, each centred in its cell and filling about 86 percent of its "
           "cell's width. Five are title logos and one is an empty burst. " + SHOUT + STICKER +
           " The six, spelled EXACTLY as written:\n- " + "\n- ".join(MODES) + "\n\n" + MATCH + STYLE + " " + NO_IP +
           " The only text on the sheet is those five titles: OVERCLOCK, DATA DUMP, OUTBREAK, MELTDOWN, ZERO DAY.")

if __name__ == "__main__":
    here = os.path.dirname(__file__)
    for name, job in (("r3_titles", titles), ("r3_modes", modes)):
        json.dump(job, open(os.path.join(here, name + ".json"), "w"), indent=1)
        print(name)


# OUTBREAK again, alone (r3_modes drew its pixel bugs as arcade-style aliens - too close to a known game's sprites
# for the IP rule): the same lettering with round virus germs instead.
outbreak = dict(
    name="r3_outbreak", aspect_ratio="3:2", size="1536x1024", background="transparent", refs=[R + "r3_modes.png"],
    prompt="ONE title logo sticker for a slot machine game, centred, filling about 90 percent of the width, on a "
           "fully transparent background: the single word OUTBREAK, spelled exactly O-U-T-B-R-E-A-K, drawn EXACTLY "
           "like the OUTBREAK logo on the reference sheet (the same fat slanted comic shout capitals, electric cyan "
           "#1FC8FF with coarse halftone dots in the lower half, thick black outline, hard black drop block, thick "
           "white sticker border with a thin black keyline). Around the letters, instead of the reference's pixel "
           "creatures, draw four or five small round VIRUS GERMS in black ink and cyan: simple round blobs covered in "
           "little knobbed spikes, like a cartoon microbe under a microscope, with a few ink dots drifting between "
           "them as if spreading. No pixel-art creatures, no arcade-game aliens, no insects, no faces. " + STICKER +
           " " + STYLE + " " + NO_IP + " The only text is the word OUTBREAK.")

if __name__ == "__main__":
    json.dump(outbreak, open(os.path.join(os.path.dirname(__file__), "r3_outbreak.json"), "w"), indent=1)
