#!/usr/bin/env python3
"""One Image: Santa's Reindeer Caught Napping on the Job.

A single wordless Christmas gag drawn entirely with PIL primitives:
a reindeer fast asleep on its back in the snow, harness half on and
half slipped off, while Santa waits in the loaded sleigh behind it.
The only letterforms are hand-drawn sleeping "Zzz" line shapes.
Rendered supersampled, then downscaled to 1024x1024.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 4                      # supersample factor
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (10, 18, 52))
d = ImageDraw.Draw(img, "RGBA")
rng = random.Random(20261224)


def P(x, y):
    return (x * S, y * S)


def pts(seq):
    return [P(x, y) for x, y in seq]


def smooth_closed(seq, samples=14):
    """Catmull-Rom spline through seq, closed loop."""
    n = len(seq)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = seq[i - 1], seq[i], seq[(i + 1) % n], seq[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    return out


def smooth_open(seq, samples=16):
    ext = [seq[0]] + list(seq) + [seq[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(seq[-1])
    return out


def poly(seq, fill, smooth=True):
    sp = smooth_closed(seq) if smooth else seq
    d.polygon(pts(sp), fill=fill)


def line(seq, fill, width, smooth=True):
    sp = smooth_open(seq) if smooth and len(seq) > 2 else seq
    d.line(pts(sp), fill=fill, width=int(width * S), joint="curve")
    for x, y in (sp[0], sp[-1]):          # round caps
        r = width * S / 2
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=fill)


def ellipse(cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill,
              outline=outline, width=int(width * S) if outline else 1)


def rellipse(cx, cy, rx, ry, angle, fill, outline=None, width=1):
    """Rotated ellipse via a small overlay layer."""
    pad = int(max(rx, ry) * S) + 8
    layer = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([pad - rx * S, pad - ry * S, pad + rx * S, pad + ry * S],
               fill=fill, outline=outline,
               width=int(width * S) if outline else 1)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int(cx * S) - pad, int(cy * S) - pad), layer)


def arc(cx, cy, rx, ry, a0, a1, fill, width):
    d.arc([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], a0, a1,
          fill=fill, width=int(width * S))


# ---------------------------------------------------------------- palette
NIGHT_TOP = (8, 14, 48)
NIGHT_MID = (22, 42, 96)
NIGHT_LOW = (52, 92, 140)
MOON = (255, 224, 130)
SNOW = (240, 247, 255)
SNOW_SH = (178, 205, 238)
SNOW_DEEP = (140, 175, 222)
PINE = (16, 74, 56)
PINE_DK = (10, 52, 42)
BROWN = (150, 96, 58)
BROWN_DK = (110, 66, 38)
BROWN_LT = (188, 132, 84)
CREAM = (245, 222, 190)
HOOF = (62, 40, 34)
ANTLER = (120, 84, 52)
RED = (204, 32, 40)
RED_DK = (150, 20, 30)
GREEN = (24, 128, 74)
GREEN_DK = (16, 94, 56)
GOLD = (248, 190, 64)
GOLD_DK = (205, 145, 36)
SKIN = (250, 205, 170)
PINK = (244, 130, 150)
INK = (40, 26, 22)

# ---------------------------------------------------------------- sky
for y in range(H):
    t = y / H
    if t < 0.55:
        k = t / 0.55
        c = tuple(int(NIGHT_TOP[i] + (NIGHT_MID[i] - NIGHT_TOP[i]) * k)
                  for i in range(3))
    else:
        k = (t - 0.55) / 0.45
        c = tuple(int(NIGHT_MID[i] + (NIGHT_LOW[i] - NIGHT_MID[i]) * k)
                  for i in range(3))
    d.rectangle([0, y * S, W * S, (y + 1) * S], fill=c)

# stars
for _ in range(170):
    x, y = rng.uniform(0, W), rng.uniform(0, 560) ** 1.0
    r = rng.uniform(1.2, 3.4)
    a = rng.randint(90, 255)
    ellipse(x, y, r, r, (255, 246, 214, a))
for _ in range(14):                       # a few sparkle stars
    x, y = rng.uniform(30, 994), rng.uniform(30, 420)
    r = rng.uniform(7, 13)
    line([(x - r, y), (x + r, y)], (255, 244, 200, 190), 2.4, smooth=False)
    line([(x, y - r), (x, y + r)], (255, 244, 200, 190), 2.4, smooth=False)

# crescent moon, top-left, with a soft glow
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([P(72, 62), P(272, 262)], fill=(255, 220, 140, 46))
img.paste(Image.alpha_composite(
    Image.new("RGBA", img.size, (0, 0, 0, 0)),
    glow.filter(ImageFilter.GaussianBlur(38 * S))), (0, 0),
    glow.filter(ImageFilter.GaussianBlur(38 * S)))
d = ImageDraw.Draw(img, "RGBA")
_moon = Image.new("RGBA", (int(220 * S), int(220 * S)), (0, 0, 0, 0))
_md = ImageDraw.Draw(_moon)
_md.ellipse([int(24 * S), int(24 * S), int(196 * S), int(196 * S)], fill=MOON)
_md.ellipse([int(66 * S), int(0 * S), int(218 * S), int(152 * S)],
            fill=(0, 0, 0, 0))
_md.ellipse([int(52 * S), int(128 * S), int(72 * S), int(144 * S)],
            fill=(238, 200, 105))
_md.ellipse([int(38 * S), int(84 * S), int(52 * S), int(96 * S)],
            fill=(238, 200, 105))
img.paste(_moon, (int(62 * S), int(52 * S)), _moon)
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- snow hills
poly([(-40, 700), (180, 618), (430, 652), (700, 606), (940, 644),
      (1064, 612), (1064, 1064), (-40, 1064)], SNOW_SH)
poly([(-40, 790), (220, 712), (520, 752), (820, 706), (1064, 752),
      (1064, 1064), (-40, 1064)], SNOW)


def pine(cx, base, h, lights=True):
    w = h * 0.42
    d.rectangle([P(cx - h * 0.035, base - h * 0.10),
                 P(cx + h * 0.035, base)], fill=(84, 52, 34))
    for i, (fy, fw) in enumerate([(0.0, 1.0), (0.30, 0.78), (0.58, 0.54)]):
        top = base - h + h * fy * 0.82
        bot = base - h * 0.06 - h * fy * 0.30
        poly([(cx, top), (cx + w * fw / 2, bot), (cx - w * fw / 2, bot)],
             PINE if i % 2 == 0 else PINE_DK, smooth=False)
        # snow dusting on the tier
        line([(cx - w * fw * 0.34, bot - h * 0.055),
              (cx, bot - h * 0.115),
              (cx + w * fw * 0.34, bot - h * 0.055)],
             (235, 244, 255, 220), h * 0.028)
    if lights:
        cols = [(255, 90, 90), (255, 205, 80), (110, 220, 255),
                (140, 255, 170), (255, 150, 220)]
        for i in range(11):
            t = i / 10
            x = cx + math.sin(t * 9.0) * w * 0.30 * (1 - t * 0.55)
            y = base - h * 0.16 - t * h * 0.66
            ellipse(x, y, 5.2, 5.2, cols[i % len(cols)])


pine(44, 736, 252)
pine(962, 726, 262)
pine(884, 700, 178)

# ---------------------------------------------------------------- sleigh
# Waiting behind, right side: runner, red body, gift sack, Santa.
SX, SY = 838, 612                        # sleigh centre-ish
# runner (gold, curled front at left)
line([(664, 648), (646, 676), (668, 700), (760, 716), (920, 716),
      (990, 702)], GOLD, 13)
line([(724, 700), (736, 652)], GOLD_DK, 11, smooth=False)
line([(918, 702), (906, 652)], GOLD_DK, 11, smooth=False)
# body
poly([(690, 560), (700, 646), (760, 682), (920, 682), (978, 640),
      (986, 548), (930, 578), (770, 584), (712, 574)], RED)
poly([(690, 560), (712, 574), (770, 584), (930, 578), (986, 548),
      (980, 592), (922, 614), (764, 618), (700, 600)], RED_DK)
line([(700, 604), (770, 622), (922, 618), (978, 594)], GOLD, 7)
# gift sack (green, bulging) + boxes poking out
poly([(872, 470), (946, 452), (986, 508), (972, 584), (896, 596),
      (852, 540)], GREEN)
poly([(872, 470), (946, 452), (962, 492), (884, 508), (856, 500)],
     GREEN_DK)
rellipse(918, 462, 34, 20, -18, GREEN_DK)          # tied neck of sack
for (bx, by, bs, ang, col) in [(884, 452, 52, -14, (64, 140, 220)),
                               (940, 438, 46, 12, (244, 170, 60)),
                               (912, 420, 40, -6, (220, 80, 140))]:
    layer = Image.new("RGBA", (int(bs * 2.4 * S),) * 2, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    c = layer.size[0] / 2
    ld.rectangle([c - bs * S / 2, c - bs * S / 2,
                  c + bs * S / 2, c + bs * S / 2], fill=col)
    ld.rectangle([c - 5 * S, c - bs * S / 2, c + 5 * S, c + bs * S / 2],
                 fill=(255, 240, 200))
    ld.rectangle([c - bs * S / 2, c - 5 * S, c + bs * S / 2, c + 5 * S],
                 fill=(255, 240, 200))
    layer = layer.rotate(ang, resample=Image.BICUBIC)
    img.paste(layer, (int(bx * S - c), int(by * S - c)), layer)
d = ImageDraw.Draw(img, "RGBA")

# Santa, seated left in the sleigh, facepalming while he waits
ellipse(772, 548, 52, 62, RED)                       # coat
ellipse(772, 452, 40, 42, SKIN)                      # face
poly([(738, 470), (806, 470), (796, 540), (772, 562), (748, 540)],
     (252, 252, 250))                                # beard
ellipse(772, 478, 17, 12, (252, 252, 250))           # moustache
ellipse(772, 464, 8, 7, (240, 150, 140))             # nose
arc(752, 450, 11, 9, 15, 165, INK, 5)                # closed, fed-up eyes
arc(792, 450, 11, 9, 15, 165, INK, 5)
line([(738, 432), (806, 432)], (255, 250, 245), 17, smooth=False)  # hat brim
poly([(742, 428), (780, 366), (826, 392), (812, 428)], RED)        # hat
ellipse(824, 396, 17, 17, (255, 250, 245))           # pompom
line([(812, 540), (848, 492), (806, 448)], RED, 26)  # arm up to forehead
ellipse(800, 442, 16, 14, SKIN)                      # hand on forehead
line([(730, 548), (700, 590)], RED, 24, smooth=False)  # other arm, slumped
ellipse(698, 594, 14, 13, SKIN)


# ---------------------------------------------------------------- reindeer
# Fast asleep on its back in the foreground.  Snow hollow first.
ellipse(448, 892, 340, 72, (190, 214, 242, 130))
ellipse(448, 880, 314, 62, (218, 234, 250, 130))

# antlers (behind head): two big branching racks, flopped into the snow
def antler(base, lean, flip):
    bx, by = base
    main = [(bx, by), (bx + 26 * flip + lean, by - 78),
            (bx + 34 * flip + lean * 1.6, by - 158),
            (bx + 18 * flip + lean * 2.0, by - 228)]
    line(main, ANTLER, 17)
    line([main[1], (bx + 84 * flip + lean, by - 116),
          (bx + 108 * flip + lean, by - 168)], ANTLER, 12)
    line([main[2], (bx + 92 * flip + lean * 1.6, by - 196),
          (bx + 104 * flip + lean * 1.6, by - 248)], ANTLER, 11)
    line([(bx + 6 * flip, by - 34), (bx - 44 * flip, by - 66),
          (bx - 58 * flip, by - 112)], ANTLER, 11)


antler((268, 618), -6, -1)               # far antler, flopped left
antler((322, 606), 10, 1)                # near antler

# legs kicked up in the air, limp and bent (behind body top edge)
def leg(hip, knee, hoof, wdt, col):
    line([hip, knee, hoof], col, wdt)
    rellipse(hoof[0], hoof[1] - 6, 21, 27, 18, HOOF)
    line([(hoof[0] - 3, hoof[1] - 30), (hoof[0] - 3, hoof[1] + 12)],
         (38, 24, 20), 5, smooth=False)


leg((352, 640), (300, 512), (352, 428), 40, BROWN_DK)   # far front
leg((612, 636), (676, 516), (622, 434), 42, BROWN_DK)   # far back
# tail, flopped on the snow at the right
poly([(724, 742), (792, 776), (780, 826), (712, 806)], CREAM)

# body: big barrel tilted, belly up
rellipse(472, 742, 292, 176, 8, BROWN)
rellipse(472, 742, 292, 176, 8, None, outline=BROWN_DK, width=5)
rellipse(492, 724, 196, 112, 8, CREAM)              # belly
rellipse(492, 708, 150, 80, 8, (250, 235, 208))     # belly highlight
# soft shading along the lower body
arc(472, 742, 272, 158, 18, 158, (120, 74, 42, 160), 26)

rellipse(392, 640, 84, 62, 18, BROWN)               # shoulder bump
rellipse(646, 652, 88, 66, -14, BROWN)              # haunch bump

# near legs, also in the air, hooves drooping
leg((420, 648), (392, 500), (462, 420), 46, BROWN)
leg((668, 656), (730, 536), (684, 446), 48, BROWN)

# neck + head, lolled back to the left into the snow
line([(300, 700), (238, 668)], BROWN, 108, smooth=False)
rellipse(198, 644, 118, 96, 24, BROWN)              # head
rellipse(148, 694, 80, 58, 24, CREAM)               # muzzle
rellipse(268, 596, 52, 26, -38, BROWN_DK)           # ear, flopped
rellipse(268, 596, 34, 15, -38, PINK)
# tongue lolling out
poly([(128, 726), (104, 762), (122, 786), (152, 756), (156, 730)], PINK)
# glowing red nose (the one light still on)
for r, a in [(46, 60), (34, 90)]:
    ellipse(96, 668, r, r, (255, 70, 70, a))
ellipse(96, 668, 27, 25, (232, 30, 38))
ellipse(86, 656, 9, 7, (255, 190, 190))
# closed sleeping eye + contented brow, mouth curve
arc(196, 636, 30, 24, 20, 160, INK, 8)
arc(196, 612, 30, 20, 200, 330, BROWN_DK, 7)
arc(146, 700, 34, 26, 300, 60, INK, 6)
ellipse(238, 672, 20, 14, (232, 150, 130, 150))     # sleepy cheek blush

# ---------------------------------------------------------------- harness
# Half on: collar slipped sideways round the neck, chest strap twisted,
# one strap undone and trailing in the snow with its bell.
line([(322, 606), (286, 700), (330, 792)], RED, 34)          # slipped collar
line([(322, 606), (286, 700), (330, 792)], RED_DK, 34)
line([(330, 612), (296, 700), (338, 788)], GOLD, 6)          # collar trim
for (bx, by) in [(306, 650), (294, 706), (312, 762)]:        # collar bells
    ellipse(bx, by, 17, 17, GOLD, outline=GOLD_DK, width=3)
    ellipse(bx - 5, by - 6, 5, 5, (255, 238, 190))
    line([(bx - 8, by + 8), (bx + 8, by + 8)], GOLD_DK, 4, smooth=False)
# chest strap, twisted diagonally across the belly
line([(356, 626), (470, 716), (596, 812)], GREEN, 30)
line([(356, 626), (470, 716), (596, 812)], (255, 240, 200), 5)
for t in (0.18, 0.42, 0.66, 0.88):
    bx = 356 + (596 - 356) * t
    by = 626 + (812 - 626) * t + 16
    ellipse(bx, by, 16, 16, GOLD, outline=GOLD_DK, width=3)
    ellipse(bx - 5, by - 6, 5, 5, (255, 238, 190))
# undone strap trailing off into the snow, buckle + last bell
line([(596, 812), (664, 872), (756, 892), (828, 876)], GREEN_DK, 24)
line([(596, 812), (664, 872), (756, 892), (828, 876)], GREEN, 14)
d.rectangle([P(742, 868), P(782, 900)], outline=GOLD, width=int(8 * S))
ellipse(838, 874, 18, 18, GOLD, outline=GOLD_DK, width=3)
ellipse(832, 868, 5, 5, (255, 238, 190))

line([(692, 592), (606, 662), (512, 700), (452, 706)], (96, 58, 34), 9)
line([(692, 614), (612, 686), (522, 726), (466, 732)], (128, 82, 46), 8)
ellipse(452, 706, 13, 13, GOLD, outline=GOLD_DK, width=3)  # rein clip

# breath puffs + hand-drawn sleeping Zzz rising from the nose
for (px, py, pr, pa) in [(78, 606, 12, 110), (62, 574, 16, 80)]:
    ellipse(px, py, pr, pr * 0.8, (225, 240, 255, pa))


def zzz(cx, cy, size, width, alpha):
    x0, x1 = cx - size / 2, cx + size / 2
    y0, y1 = cy - size / 2, cy + size / 2
    line([(x0, y0), (x1, y0), (x0, y1), (x1, y1)],
         (214, 236, 255, alpha), width, smooth=False)


zzz(168, 512, 44, 13, 215)
zzz(228, 438, 66, 17, 235)
zzz(310, 344, 96, 23, 255)

# ---------------------------------------------------------------- snowfall
for _ in range(240):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.uniform(2.0, 5.2)
    ellipse(x, y, r, r, (255, 255, 255, rng.randint(90, 220)))
# foreground snow lip
poly([(-40, 1010), (240, 962), (560, 992), (860, 958), (1064, 994),
      (1064, 1064), (-40, 1064)], (248, 252, 255))

out = img.resize((W, H), Image.LANCZOS)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(out_dir, exist_ok=True)
out.save(os.path.join(out_dir, "entry.png"), optimize=True)
