"""SCREAMWARE symbol rigs - the data (no bpy here: split.py cuts the layers from it, blender/stickrig.py builds the
skeletons from it). All points are px on the 1024 canvas of art/screamware/parts/<ID>/bare.png (y down).

A symbol is
  layers  pieces of the picture that slide over each other, each its own mesh on its own bone:
            L(name, poly=[...])        the art inside a polygon, cut out of what is under it
            L(name, isles=[[x, y]..])  loose islands of the art (drops, sparkles, speed lines) as one piece
            L(name, each=[[x, y]..])   the same, one piece (name0, name1 ...) per island
          options: z (stacking, higher is nearer), pivot, parent (bone), fill ('inpaint' | 'none' | (r, g, b)) = what
          the hole it leaves is painted with, fillpx (only that far from the art that stays), key ('nopurple': drop
          saturated violet pixels - the cloak beside the scythe's pole)
          What no layer takes is the layer 'main'.
  bones   the skeleton inside 'main' (or layer=...): each bone owns a REGION of the mesh - weight 1 inside its
          polygon, easing to 0 over `feather` px outside it; later bones paint over earlier ones, 'root' has the rest.
            B(name, poly, feather, pivot, parent)             one bone
            B(name, poly, feather, chain=[p0, p1, p2 ..])      a chain of bones along the points (name0, name1 ..)
          spring=(stiffness, damping, inertia): the bone is simulated - it lags, overshoots and settles behind
          whatever it hangs from (stickrig.springs)
  foot    where it stands: the root bone's head
"""


def L(name, **k):
    k["name"] = name
    return k


def B(name, poly=None, feather=24, pivot=None, parent="root", **k):
    k.update(name=name, poly=poly, feather=feather, pivot=pivot, parent=parent)
    return k


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def disc(cx, cy, r, n=14):
    import math
    return [(round(cx + r * math.cos(i * 2 * math.pi / n)), round(cy + r * math.sin(i * 2 * math.pi / n))) for i in range(n)]


SOFT = (90, 9, 1.0)      # hair, cloth
BOING = (230, 8, .55)    # springs, antennas
WISP = (45, 7, 1.2)      # smoke, fuse

RIG = {
    # ------------------------------------------------------------------ the four premiums: comic ink
    "H1": dict(foot=(512, 955), spot="#B8FF1F", layers=[
        L("drop", each=[[813, 293], [130, 474], [733, 168], [144, 348], [158, 574], [191, 504], [787, 353], [771, 386]], z=3, parent="head"),
    ], bones=[
        B("head", [(190, 400), (200, 230), (300, 90), (420, 55), (600, 55), (700, 130), (740, 260), (760, 400), (900, 440),
                   (910, 650), (885, 795), (735, 800), (680, 770), (600, 790), (520, 770), (440, 800), (285, 810), (215, 660)], 30, (590, 790)),
        B("hair", [(200, 400), (205, 230), (300, 90), (420, 55), (600, 55), (700, 130), (735, 250), (600, 200), (440, 210),
                   (330, 280), (300, 400)], 36, (450, 300), "head", spring=SOFT),
        B("brow", [(400, 235), (700, 215), (715, 360), (410, 385)], 40, (550, 300), "head"),
        B("handL", [(215, 470), (330, 455), (480, 480), (490, 560), (440, 640), (430, 790), (290, 800), (230, 640)], 22, (340, 640), "head"),
        B("handR", [(690, 420), (800, 405), (880, 460), (900, 640), (880, 790), (740, 790), (720, 640), (690, 540)], 22, (800, 620), "head"),
        B("jaw", [(500, 520), (715, 510), (730, 640), (690, 740), (600, 775), (520, 740), (490, 640)], 50, (610, 520), "head"),
    ]),
    "H2": dict(foot=(512, 950), spot="#FF2E93", layers=[
        L("lid", poly=[(245, 40), (778, 40), (778, 205), (640, 222), (512, 226), (380, 222), (245, 205)], z=2, pivot=(512, 208),
          fill=(24, 20, 26), fillpx=14),
    ], bones=[
        B("liquid", box(215, 300, 812, 360), 28, (512, 330)),
        B("brain", [(215, 640), (240, 520), (320, 440), (440, 415), (560, 420), (690, 430), (760, 500), (785, 600), (770, 700),
                    (700, 740), (560, 760), (540, 860), (420, 850), (300, 800), (230, 730)], 40, (500, 640)),
        B("lobeL", [(230, 560), (320, 450), (470, 430), (500, 640), (400, 760), (250, 720)], 40, (370, 600), "brain"),
        B("lobeR", [(520, 430), (690, 440), (780, 580), (760, 700), (640, 740), (520, 640)], 40, (650, 580), "brain"),
        B("label", [(530, 772), (792, 712), (806, 856), (556, 908)], 8, (668, 810), "root"),
    ]),
    "H3": dict(foot=(512, 965), spot="#8A3CFF", layers=[
        L("hand", poly=[(580, 672), (705, 655), (778, 715), (795, 930), (735, 945), (690, 850), (650, 838), (600, 832), (578, 790)],
          z=2, fill="none"),
        L("scythe", polys=[
            [(115, 345), (115, 250), (190, 170), (290, 100), (410, 45), (650, 45), (760, 110), (815, 130), (900, 130), (915, 300),
             (855, 318), (702, 690), (650, 690), (800, 330), (770, 285), (700, 240), (640, 222), (400, 218), (300, 232), (215, 300),
             (175, 345)],
            [(596, 838), (668, 838), (662, 985), (585, 985)]], z=1, pivot=(672, 760), fill="inpaint", key="nopurple", key_y=332),
    ], bones=[
        B("cloakL", [(80, 960), (90, 800), (330, 640), (380, 960)], 80, (330, 700), spring=SOFT),
        B("hood", [(180, 560), (250, 330), (420, 225), (600, 225), (700, 250), (790, 330), (800, 560), (700, 640), (260, 640)], 50, (480, 700)),
        B("skull", [(380, 300), (645, 300), (650, 560), (630, 660), (450, 660), (380, 520)], 22, (500, 650), "hood"),
        B("jaw", [(452, 542), (632, 530), (640, 655), (470, 662)], 16, (545, 548), "skull"),
    ]),
    "H4": dict(foot=(600, 965), spot="#1FC8FF", layers=[
        L("lines", isles=[[255, 916], [251, 256], [928, 654], [278, 889], [845, 178], [205, 254], [897, 669], [886, 177],
                          [871, 682], [293, 880], [817, 196]], z=3),
    ], bones=[
        B("upper", [(262, 560), (275, 470), (400, 400), (540, 360), (860, 335), (905, 420), (900, 560), (860, 600), (800, 640),
                    (740, 660), (620, 620), (520, 600), (410, 640), (380, 600), (300, 640)], 18, (300, 655)),
        B("key", [(75, 565), (235, 565), (300, 640), (382, 640), (382, 750), (300, 750), (235, 840), (75, 840)], 8, (372, 695)),
        B("eyeL", [(280, 40), (515, 40), (515, 260), (500, 395), (445, 395), (400, 270), (285, 265)], 10, None, "upper",
          chain=[(476, 385), (431, 252), (396, 150)], spring=BOING),
        B("eyeR", [(570, 45), (800, 45), (800, 262), (700, 268), (690, 345), (622, 348), (615, 268), (570, 262)], 10, None, "upper",
          chain=[(656, 338), (656, 252), (681, 155)], spring=BOING),
        B("pupilL", disc(446, 150, 48), 22, (446, 150), "eyeL1"),
        B("pupilR", disc(741, 130, 44), 20, (741, 130), "eyeR1"),
    ]),
    # ------------------------------------------------------------------ the five lows: pixel stickers (rigid pieces)
    "L1": dict(foot=(512, 950), spot="#2F6BFF", layers=[
        L("slot", poly=box(574, 130, 702, 340), z=1, fill=(246, 244, 240)),
    ], bones=[]),
    "L2": dict(foot=(512, 945), spot="#FF2E93", layers=[
        L("heartL", poly=box(262, 300, 542, 537), z=1, fill=(246, 244, 240)),
        L("heartR", poly=box(542, 300, 814, 537), z=1, fill=(246, 244, 240)),
        L("mouth", poly=box(476, 538, 596, 676), z=1, fill=(246, 244, 240)),
    ], bones=[
        B("armL", box(55, 480, 262, 660), 20, (262, 575)),
        B("armR", box(770, 480, 975, 660), 20, (770, 575)),
        B("hemL", box(110, 790, 500, 950), 60, (300, 790), spring=SOFT),
        B("hemR", box(520, 790, 910, 950), 60, (720, 790), spring=SOFT),
    ]),
    "L3": dict(foot=(512, 965), spot="#FFE312", layers=[
        L("jaw", poly=box(246, 790, 784, 975), z=1, pivot=(512, 790), fill=(11, 11, 13)),
    ], bones=[]),
    "L4": dict(foot=(512, 940), spot="#FF3B2F", layers=[
        L("cam", poly=[(130, 70), (975, 70), (975, 625), (560, 625), (560, 668), (410, 668), (410, 560), (130, 470)], z=1,
          pivot=(466, 712), fill="none"),
    ], bones=[], dots=[dict(name="led", at=(773, 497), r=26, col="#FF2A1A", parent="cam")]),
    "L5": dict(foot=(512, 960), spot="#FF8A1F", layers=[
        L("stream", poly=box(492, 494, 544, 660), z=1, fill=(246, 244, 240), parent="spin"),
    ], bones=[B("spin", box(0, 0, 1024, 1024), 1, (512, 512))]),
    # ------------------------------------------------------------------ feature symbols
    "ZP": dict(foot=(386, 965), spot="#FFE312", layers=[
        L("glitch", each=[[809, 621], [818, 723], [765, 741], [717, 831], [750, 771]], z=2),
        L("ray", each=[[567, 104], [930, 219], [732, 398]], z=2, parent="spark"),
    ], bones=[
        B("fuse", [(440, 310), (455, 180), (640, 40), (950, 40), (950, 440), (660, 440), (600, 260), (530, 310)], 10, None,
          chain=[(476, 300), (506, 218), (616, 214), (766, 208)], spring=WISP),
        B("spark", [(640, 40), (950, 40), (950, 440), (650, 440), (630, 250)], 8, (776, 206), "fuse2"),
        B("skull", box(262, 550, 540, 795), 26, (400, 675)),
    ]),
    "ST": dict(foot=(430, 900), spot="#FF3B2F", layers=[
        L("lineA", each=[[221, 250], [241, 163], [205, 127]], z=2),
        L("lineB", each=[[904, 759], [834, 764], [833, 725]], z=2),
    ], bones=[
        B("burst", [(50, 640), (250, 700), (345, 815), (790, 740), (760, 960), (60, 960)], 8, (400, 820)),
        B("key", [(118, 520), (295, 235), (700, 135), (790, 200), (930, 520), (905, 645), (345, 815), (240, 700)], 16, (430, 780)),
        B("cap", [(300, 245), (700, 140), (880, 430), (390, 575)], 24, (590, 360), "key"),
    ]),
    "GT": dict(foot=(540, 955), spot="#FFC21F", layers=[
        L("spk", each=[[152, 363], [837, 210], [119, 795]], z=2),
    ], bones=[
        B("key", [(100, 610), (290, 290), (720, 145), (810, 175), (975, 600), (960, 700), (380, 958), (300, 930)], 16, (540, 900)),
        B("cap", [(302, 290), (715, 150), (805, 178), (925, 490), (450, 645)], 24, (620, 400), "key"),
        B("spA", [(256, 55), (300, 150), (375, 160), (320, 215), (300, 270), (256, 345), (225, 250), (120, 210), (215, 165)], 6, (256, 205)),
        B("spB", [(806, 675), (830, 790), (905, 825), (830, 850), (806, 970), (782, 850), (695, 838), (782, 790)], 6, (806, 825)),
    ]),
    "GP": dict(foot=(512, 955), spot="#1FC8FF", layers=[
        L("bolt", each=[[427, 216], [603, 217], [356, 244], [672, 247], [253, 317], [772, 322]], z=-1, pivot=(512, 195), parent="mast"),
    ], bones=[
        B("mast", [(440, 150), (585, 150), (600, 520), (430, 520)], 140, (512, 780)),
        B("ball", disc(512, 195, 48), 12, (512, 240), "mast"),
        B("arrow", box(448, 790, 588, 932), 4, (518, 860)),
    ]),
    "FDG": dict(foot=(512, 950), spot="#B8FF1F", layers=[], bones=[
        B("core", box(330, 308, 702, 686), 26, (516, 497)),
        B("skull", box(632, 642, 776, 848), 10, (704, 745)),
    ]),
    "FDA": dict(foot=(512, 950), spot="#FFB31F", layers=[], bones=[
        B("core", box(312, 308, 702, 678), 26, (507, 493)),
        B("skull", box(632, 642, 808, 848), 10, (720, 745)),
    ]),
    "FDR": dict(foot=(518, 950), spot="#FF3B2F", layers=[
        L("puff", each=[[887, 179], [816, 227]], z=2),
    ], bones=[
        B("core", box(330, 348, 682, 696), 26, (506, 522)),
        B("skull", box(628, 662, 794, 858), 10, (711, 760)),
        B("smoke", [(585, 320), (600, 225), (650, 180), (640, 110), (690, 55), (880, 55), (880, 205), (790, 215), (740, 260),
                    (690, 300), (650, 325)], 8, None, chain=[(616, 310), (650, 245), (700, 195), (770, 120)], spring=WISP),
    ]),
    # ------------------------------------------------------------------ the scatters
    "BS": dict(foot=(500, 945), spot="#B8FF1F", layers=[], bones=[
        B("screen", [(296, 165), (880, 185), (885, 655), (310, 655)], 20, (590, 415)),
        B("mouthTop", [(430, 205), (745, 215), (760, 400), (420, 400)], 34, (590, 270), "screen"),
        B("mouthBot", [(425, 470), (750, 470), (735, 630), (430, 630)], 34, (585, 585), "screen"),
        B("tongue", [(470, 430), (700, 430), (700, 545), (470, 545)], 22, (585, 540), "mouthBot"),
    ]),
    "DS": dict(foot=(512, 945), spot="#FF2E93", layers=[], bones=[
        B("screen", [(330, 160), (912, 165), (915, 695), (335, 695)], 20, (620, 430)),
        B("skull", [(440, 215), (830, 215), (835, 670), (450, 670)], 30, (640, 560), "screen"),
        B("jaw", [(540, 520), (790, 505), (780, 668), (560, 668)], 22, (665, 520), "skull"),
    ]),
}
ORDER = ["H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5", "ZP", "ST", "GT", "GP", "FDG", "FDA", "FDR", "BS", "DS"]
