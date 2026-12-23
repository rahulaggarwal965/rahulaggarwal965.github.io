# Pixel-art app icon for /room/: a potted plant on the site's cream ground.
# uv run --with pillow python tools/room_icon.py room
import sys, math
from PIL import Image
N = 32
BG = (250, 243, 224); INK = (42, 36, 28)
LEAF = (74, 134, 52); LEAF_D = (52, 98, 40); LEAF_L = (130, 176, 82)
POT = (184, 106, 67); POT_D = (146, 78, 48); SOIL = (68, 52, 40); STEM = (96, 122, 60)
g = [[None] * N for _ in range(N)]

def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: g[y][x] = c

# leaves: rotated ellipses (cx, cy, length, width, angle in degrees)
leaves = [(8, 18, 5.5, 2.8, -70), (23.5, 17, 5.5, 2.8, 70), (10, 12, 7.5, 3.6, -40), (21.5, 10.5, 7.5, 3.6, 35), (15.5, 7, 6.5, 3.2, -5)]
mask = [[None] * N for _ in range(N)]
for i, (cx, cy, L, W, a) in enumerate(leaves):
    t = math.radians(a)
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * math.sin(t) - dy * math.cos(t)   # along the leaf
            v = dx * math.cos(t) + dy * math.sin(t)   # across
            e = (u / L) ** 2 + (v / W) ** 2
            if e <= 1:
                if e > 0.62 and i > 0:  # each leaf outlined over the ones behind it
                    mask[y][x] = INK
                    continue
                shade = LEAF_L if v < -W * 0.35 else LEAF_D if v > W * 0.35 else LEAF
                if abs(v) < 0.5 and abs(u) < L * 0.8: shade = LEAF_L
                mask[y][x] = shade
# stems from the soil to each leaf base
for (cx, cy, L, W, a) in leaves:
    for s in range(40):
        k = s / 39
        put(round(15.5 + (cx - 15.5) * k * 0.7), round(22 + (cy - 22) * k * 0.7), STEM)
for y in range(N):
    for x in range(N):
        if mask[y][x]: g[y][x] = mask[y][x]
# pot: rim rows 21-22, body tapering to row 28
for x in range(9, 23): put(x, 21, POT_D); put(x, 22, POT)
for y in range(23, 29):
    inset = (y - 23) // 2
    for x in range(10 + inset, 22 - inset): put(x, y, POT if x < 18 - inset else POT_D)
for x in range(11, 21): put(x, 21, SOIL)
# outline everything drawn
out = [row[:] for row in g]
for y in range(N):
    for x in range(N):
        if g[y][x] is None and any(0 <= x + dx < N and 0 <= y + dy < N and g[y + dy][x + dx] is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[y][x] = INK
img = Image.new('RGB', (N, N), BG)
for y in range(N):
    for x in range(N):
        if out[y][x]: img.putpixel((x, y), out[y][x])
outdir = sys.argv[1]
for size in (192, 512):
    img.resize((size, size), Image.NEAREST).save(f'{outdir}/icon-{size}.png')
# maskable: art in the middle 80%
pad = Image.new('RGB', (40, 40), BG); pad.paste(img, (4, 4))
pad.resize((512, 512), Image.NEAREST).save(f'{outdir}/icon-maskable.png')
# 180 isn't a multiple of 32, so the iOS icon gets a 2-pixel border on a 36 grid
c = Image.new('RGB', (36, 36), BG); c.paste(img, (2, 2))
c.resize((180, 180), Image.NEAREST).save(f'{outdir}/apple-touch-icon.png')
