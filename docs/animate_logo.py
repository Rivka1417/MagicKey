"""Creates the animated logo for the README. Not part of the program itself.
Needs numpy and pillow. Run: python docs/animate_logo.py assets/MagicKeyLogo.jpeg docs/logo-animated.webp"""
import math
import os
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1:3]
W, H, N, FPS = 800, 450, 72, 20
K = W / 2576
base = np.asarray(Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
luma = base @ np.array([.3, .59, .11], np.float32)
GOLD, CYAN, PINK, WHITE = (1, .82, .42), (.4, .93, 1), (.95, .55, 1), (1, .97, .88)
def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def pulse(t, at, rise, fall):            # one bump on the loop, starting at time `at`
    d = (t - at) % 1
    return float(smooth(0, rise, d) * (1 - smooth(rise, rise + fall, d)))
def blob(x, y, rx, ry=None):
    return np.exp(-(((X - x * K) / (rx * K)) ** 2 + ((Y - y * K) / ((ry or rx) * K)) ** 2))
def add(img, mask, color, s):
    c = np.array(color, np.float32) * s
    img[:] = 1 - (1 - img) * (1 - np.clip(mask[..., None] * c, 0, 1))
def sparkle(img, x, y, r, color, s):
    if s <= .02: return
    x, y, r = x * K, y * K, max(r * K, 1.5)
    R = int(r * 1.3) + 3; x0, x1, y0, y1 = max(int(x) - R, 0), min(int(x) + R, W), max(int(y) - R, 0), min(int(y) + R, H)
    dx, dy = np.abs(X[y0:y1, x0:x1] - x) / r, np.abs(Y[y0:y1, x0:x1] - y) / r
    star = np.clip(1.15 - (dx ** .55 + dy ** .55), 0, 1) * 1.6 + .7 * np.exp(-(dx ** 2 + dy ** 2) * 14)
    v = img[y0:y1, x0:x1]; add(v, np.clip(star, 0, 1), color, s)
def curve(pts, n=300):                   # Catmull-Rom through the points
    p = [pts[0]] + pts + [pts[-1]]; res = []
    for i in range(1, len(p) - 2):
        a, b, c, d = (np.array(q, float) for q in p[i - 1:i + 3])
        for u in np.linspace(0, 1, n // (len(pts) - 1), endpoint=False):
            res.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(res)
LEFT = curve([(1190, 395), (1090, 412), (985, 490), (940, 590), (975, 675), (1060, 722), (1160, 733), (1275, 712)])
RIGHT = curve([(1450, 640), (1540, 672), (1600, 740), (1605, 820), (1540, 890), (1420, 930)])
FALL = curve([(1427, 470), (1390, 540), (1330, 590), (1288, 640)])
STARS = [(1441, 268, 60, GOLD), (1607, 405, 40, GOLD), (1000, 641, 60, GOLD), (999, 791, 62, GOLD), (1563, 880, 48, GOLD), (1626, 672, 36, GOLD),
         (1540, 448, 28, GOLD), (1326, 455, 26, GOLD), (1034, 558, 30, GOLD), (982, 468, 46, PINK), (1116, 416, 32, CYAN), (1580, 703, 38, CYAN), (1382, 938, 28, PINK)]
rng = np.random.default_rng(4)
glow_key, glow_wand = blob(1288, 690, 300, 270), blob(1427, 470, 130)
glow_295, glow_calc = blob(1323, 318, 75, 48), blob(1085, 365, 140, 60)
bright = smooth(.32, .6, luma)
title = bright * ((Y > 1005 * K) & (Y < 1160 * K) & (X > 675 * K) & (X < 1905 * K))
def flow(img, path, t, count, color, seed):
    r = np.random.default_rng(seed)
    for j in range(count):
        phase, side, size, laps = r.random(), r.normal(0, 13), r.uniform(9, 24), r.integers(1, 3)
        u = (phase + t * laps) % 1
        x, y = path[int(u * (len(path) - 1))]
        s = math.sin(math.pi * u) ** .7 * (.6 + .4 * math.sin(2 * math.pi * (3 * t + phase)))
        sparkle(img, x + side, y + side * .6, size, color if j % 3 else WHITE, s)
frames = []
for f in range(N):
    t = f / N
    flare, press = pulse(t, .02, .05, .22), pulse(t, .24, .07, .38)
    img = base.copy()
    lift = .10 * (1 + math.sin(2 * math.pi * t)) / 2 + .55 * press
    img = 1 - (1 - img) * (1 - np.clip(img * glow_key[..., None] * lift, 0, 1))
    img = np.clip(img * (1 + .7 * press * (glow_295 * bright)[..., None]), 0, 1)
    add(img, glow_295, GOLD, .28 * press); add(img, glow_calc * bright, CYAN, .5 * flare)
    add(img, glow_wand, GOLD, .10 + .3 * flare); sparkle(img, 1427, 470, 80 + 150 * flare, WHITE, .75 * flare)
    flow(img, LEFT, t, 26, CYAN, 1); flow(img, RIGHT, t, 24, PINK, 2)
    for j in range(9):                   # sparks falling from the wand to the key
        d = (t - .06 - j * .014) % 1
        if d < .2:
            x, y = FALL[int(d / .2 * (len(FALL) - 1))]
            sparkle(img, x + 16 * math.sin(j * 2.4), y + 12 * math.cos(j * 1.7), 26, GOLD, math.sin(math.pi * d / .2))
    sparkle(img, 1288, 640, 105 + 110 * press, WHITE, .15 + .85 * press)
    for i, (x, y, r, c) in enumerate(STARS):
        s = max(0, math.sin(2 * math.pi * ((1 + i % 2) * t + i * .37))) ** 3
        sparkle(img, x, y, r * (1 + .5 * s), c if i % 2 else WHITE, s)
    d = (t - .42) % 1                    # light moving across the title
    if d < .4:
        pos = (560 + 1500 * d / .4) * K
        add(img, title * np.exp(-((X + .35 * (Y - 1080 * K) - pos) / (55 * K)) ** 2), WHITE, .85)
    frames.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0, quality=80, method=4)
print(len(frames), "frames", os.path.getsize(out) // 1024, "KB")
