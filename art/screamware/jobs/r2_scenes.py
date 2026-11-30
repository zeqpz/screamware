"""Round 2 scenes - the picked concepts at 3840x2160 plus the two new bonus scenes.

Scenes (docs/IDEATION.md): base = the hacked city at night (acid green), OUTBREAK (premium) = the hideout poster
wall (cyan), ZERO DAY (midnight) = the crew's server-room lair (hot magenta), MELTDOWN (nitro) = the city's
surveillance tower exploding in a storm (violet).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import STYLE, NO_IP

R = "art/screamware/raw/"
CALM = ("The middle 60 percent of the picture is calmer and darker (a slot machine board will cover it): fewer "
        "details, bigger simpler shapes; all the action and detail is round the left, right and top edges. ")
HI = ("Very high detail, crisp ink at 4K. ")

jobs = [
    dict(name="r2_bg_city", aspect_ratio="16:9", size="3840x2160", refs=[R + "r1_bg_city.png"],
         prompt="Redraw the reference picture at 4K with much finer ink detail, keeping its composition, its "
                "buildings, its moon, its billboard and every hacked window exactly where they are: a West Coast city "
                "street at night seen from a rooftop, steep hills of old wooden houses and telephone wires, windows "
                "and billboards hacked to show giant screaming comic faces and pixel skulls, security cameras on the "
                "poles, a big acid-green moon. Keep the bridge on the horizon tiny, far and generic. " + CALM + HI +
                "Spot colour: acid green #B8FF1F only, on black and white. " + STYLE + " " + NO_IP),
    dict(name="r2_bg_wall_cyan", aspect_ratio="16:9", size="3840x2160", refs=[R + "r1_bg_wall.png"],
         prompt="Redraw the reference picture at 4K with much finer ink detail, keeping its composition: the back wall "
                "of a hacker crew's hideout plastered with xeroxed comic-book posters, torn strips, tape, a stack of old "
                "CRT monitors at the left, pop-up warning windows pasted up like posters, the dark torn middle area. "
                "Change the spot colour from green to electric cyan #1FC8FF everywhere. " + CALM + HI + STYLE + " " +
                NO_IP),
    dict(name="r2_bg_lair", aspect_ratio="16:9", size="3840x2160", refs=[R + "r1_bg_wall.png", R + "r1_bg_city.png"],
         prompt="A wide video-game background, landscape 16:9: the crew's secret server-room lair at night - rows of "
                "server racks with blinking lights running into the distance, thick bundles of cables hanging from the "
                "ceiling, a wall of mismatched CRT monitors at the left all showing the same grinning pixel skull, a "
                "ripped-open ceiling vent, posters of screaming comic faces taped to the racks, cracked floor tiles. "
                + CALM + HI + "Spot colour: hot magenta #FF2E93 only, on black and white. Drawn in exactly the same "
                "style as the references. " + STYLE + " " + NO_IP),
    dict(name="r2_bg_storm", aspect_ratio="16:9", size="3840x2160", refs=[R + "r1_bg_city.png"],
         prompt="A wide video-game background, landscape 16:9: the same West Coast hill city as the reference, but "
                "the giant surveillance tower on the hill at the right is MELTING DOWN - a lattice tower with satellite "
                "dishes and camera clusters cracking apart, forked lightning striking it, sparks and burning cables "
                "falling, storm clouds boiling across the sky, the houses' windows flashing screaming faces. " + CALM +
                HI + "Spot colour: electric violet #8A3CFF only, on black and white. Drawn in exactly the same style "
                "as the reference. " + STYLE + " " + NO_IP),
]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "r2_scenes.json")
    json.dump(jobs, open(out, "w"), indent=1)
    print(out, len(jobs))
