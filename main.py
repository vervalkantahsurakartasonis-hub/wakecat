#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

A caption-free cartoon drawn in pure Python stdlib (own PNG encoder,
supersampled shapes): an exhausted little alarm clock bangs cymbals,
sweats and shakes beside an enormous orange cat that sleeps through
everything, one paw flopped over its own ear.
Writes entry.png (1024x1024) into MAKEFUN_OUTPUT_DIR (default /output).
"""
import math, os, struct, zlib

W = H = 1024
SS = 2
CW = CH = W * SS

def C(r, g, b): return (r, g, b)
WALL_T, WALL_B = C(58, 66, 112), C(38, 44, 84)
FLOOR = C(74, 54, 78)
MOON = C(250, 238, 190)
BED = C(96, 128, 190); BED_D = C(70, 98, 156); SHEET = C(238, 240, 250)
PILLOW = C(250, 246, 236)
FUR = C(244, 150, 62); FUR_D = C(214, 112, 38); FUR_L = C(252, 196, 128)
CREAM = C(255, 236, 210); PINK = C(244, 150, 160)
CLOCK = C(228, 66, 66); CLOCK_D = C(178, 42, 48); FACE = C(255, 248, 232)
GOLD = C(250, 196, 64); GOLD_D = C(214, 152, 36)
INK = C(40, 32, 48); WHITE = C(255, 255, 255)
SWEAT = C(140, 210, 250); RING = C(255, 220, 110)

class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)
    def set(self, x, y, col):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            self.px[i:i+3] = bytes(col)
    def blend(self, x, y, col, a):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            for k in range(3):
                self.px[i+k] = int(self.px[i+k] * (1-a) + col[k] * a)
    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = [int(v*SS) for v in (x0, y0, x1, y1)]
        row = bytes(col) * max(0, x1-x0)
        for y in range(max(0, y0), min(CH, y1)):
            i = (y*CW + max(0, x0)) * 3
            self.px[i:i+len(row)] = row
    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        cx, cy, rx, ry = cx*SS, cy*SS, rx*SS, ry*SS
        R = max(rx, ry) + 2
        cs, sn = math.cos(rot), math.sin(rot)
        for y in range(int(cy-R), int(cy+R)+1):
            for x in range(int(cx-R), int(cx+R)+1):
                dx, dy = x-cx, y-cy
                u = (dx*cs + dy*sn) / rx; v = (-dx*sn + dy*cs) / ry
                if u*u + v*v <= 1.0:
                    self.set(x, y, col)
    def circle(self, cx, cy, r, col): self.ellipse(cx, cy, r, r, col)
    def ring(self, cx, cy, r, wdt, col, a0=0.0, a1=6.2832):
        steps = max(24, int(r * 2))
        for i in range(steps+1):
            a = a0 + (a1-a0) * i / steps
            self.circle(cx + r*math.cos(a), cy + r*math.sin(a), wdt/2, col)
    def line(self, x0, y0, x1, y1, wdt, col):
        n = max(2, int(math.hypot(x1-x0, y1-y0) * 2))
        for i in range(n+1):
            t = i / n
            self.circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, wdt/2, col)
    def poly(self, pts, col):
        xs = [p[0]*SS for p in pts]; ys = [p[1]*SS for p in pts]
        for y in range(int(min(ys)), int(max(ys))+1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = xs[i], ys[i]; x1, y1 = xs[(i+1) % len(pts)], ys[(i+1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
            nodes.sort()
            for j in range(0, len(nodes)-1, 2):
                for x in range(int(nodes[j]), int(nodes[j+1])+1):
                    self.set(x, y, col)
    def save(self, path):
        # downsample SSxSS box average, then PNG-encode
        out = bytearray(W * H * 3)
        for y in range(H):
            for x in range(W):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y*SS+dy)*CW + x*SS) * 3
                    for dx in range(SS):
                        i = base + dx*3
                        r += self.px[i]; g += self.px[i+1]; b += self.px[i+2]
                o = (y*W + x) * 3; n = SS*SS
                out[o], out[o+1], out[o+2] = r//n, g//n, b//n
        raw = b"".join(b"\x00" + bytes(out[y*W*3:(y+1)*W*3]) for y in range(H))
        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)

cv = Canvas()

# ---- room: night wall, window with moon, floor
for y in range(760):
    t = y / 760
    cv.rect(0, y, 1024, y+1, tuple(int(WALL_T[k]*(1-t) + WALL_B[k]*t) for k in range(3)))
cv.rect(0, 760, 1024, 1024, FLOOR)
for i in range(46):  # stars
    x = (i * 173) % 1000 + 12; y = (i * 97) % 430 + 16
    cv.circle(x, y, 3 if i % 3 else 5, C(210, 220, 255))
cv.rect(742, 70, 962, 320, C(28, 34, 66))
cv.rect(742, 70, 962, 320, C(28, 34, 66))
cv.circle(880, 150, 52, MOON); cv.circle(856, 132, 46, C(28, 34, 66))
cv.rect(742, 70, 962, 86, C(120, 92, 70)); cv.rect(742, 304, 962, 320, C(120, 92, 70))
cv.rect(742, 70, 758, 320, C(120, 92, 70)); cv.rect(946, 70, 962, 320, C(120, 92, 70))
cv.rect(844, 70, 860, 320, C(120, 92, 70))

# ---- bed
cv.rect(120, 640, 980, 800, BED_D)
cv.ellipse(550, 660, 440, 90, BED)
cv.rect(120, 660, 980, 790, BED)
cv.ellipse(550, 790, 440, 46, BED_D)
cv.ellipse(760, 612, 215, 72, PILLOW)          # pillow under cat head
cv.ellipse(760, 600, 200, 62, SHEET)
for x in range(180, 960, 90):                  # blanket dots
    cv.circle(x, 735, 13, C(140, 170, 220))

# ---- the cat: enormous, sprawled, dead asleep (right side)
cv.ellipse(620, 640, 300, 128, FUR, rot=-0.06)          # body
cv.ellipse(620, 668, 270, 96, FUR_L, rot=-0.06)         # belly light
for i, x in enumerate(range(430, 800, 74)):              # back stripes
    cv.line(x, 540 + (i % 2) * 14, x - 16, 612, 20, FUR_D)
cv.ellipse(330, 690, 120, 52, FUR, rot=0.35)            # hind leg sprawled
cv.ellipse(252, 742, 62, 34, FUR_L, rot=0.3)            # hind paw
for dx in (-26, 0, 26):
    cv.line(252+dx, 724, 252+dx, 748, 7, FUR_D)
cv.ring(905, 690, 78, 34, FUR, a0=-0.4, a1=2.4)         # tail curl
cv.circle(968, 640, 26, FUR_L)
# head
cv.circle(778, 520, 138, FUR)
cv.poly([(668, 452), (700, 348), (762, 428)], FUR)      # left ear
cv.poly([(690, 436), (706, 380), (740, 424)], PINK)
cv.poly([(812, 420), (884, 336), (906, 452)], FUR)      # right ear
cv.poly([(838, 416), (878, 368), (890, 436)], PINK)
for x in (724, 778, 832):                                # forehead stripes
    cv.line(x, 402, x + (x-778)//4, 452, 15, FUR_D)
cv.ellipse(778, 572, 86, 58, CREAM)                      # muzzle
cv.ellipse(778, 540, 26, 17, PINK)                       # nose
cv.line(778, 556, 778, 578, 7, INK)
cv.ring(752, 578, 26, 8, INK, a0=0.15, a1=2.6)           # blissful mouth
cv.ring(806, 578, 26, 8, INK, a0=0.5, a1=3.0)
cv.ellipse(782, 612, 30, 20, PINK)                       # tongue lolling out
cv.ring(700, 508, 34, 11, INK, a0=0.25, a1=2.9)          # closed eye (happy arc)
cv.ring(856, 508, 34, 11, INK, a0=0.25, a1=2.9)
cv.ellipse(664, 556, 30, 18, C(250, 170, 150))           # blush
cv.ellipse(892, 556, 30, 18, C(250, 170, 150))
for s in (-1, 1):                                        # whiskers
    for dy in (-14, 4, 22):
        cv.line(778 + s*70, 556+dy, 778 + s*168, 546+dy*2, 6, WHITE)
# front paw flopped over its own ear: the ultimate snooze
cv.ellipse(880, 420, 96, 42, FUR, rot=-0.7)
cv.ellipse(918, 372, 52, 36, FUR_L, rot=-0.7)
for dx in (-22, 0, 22):
    cv.line(918+dx, 352, 918+dx, 378, 7, FUR_D)
# sleep bubble at the nose
cv.circle(852, 470, 26, C(200, 232, 255))
cv.circle(842, 460, 9, WHITE)

# ---- the alarm clock: tiny, furious, exhausted (left, on the bed)
cx, cy = 300, 470
# ringing arcs
for r in (150, 196, 242):
    cv.ring(cx, cy, r, 13, RING, a0=2.5, a1=3.9)
    cv.ring(cx, cy, r, 13, RING, a0=-0.75, a1=0.65)
# legs mid-jump, arms with cymbals
cv.line(cx-52, cy+118, cx-104, cy+196, 26, CLOCK_D)
cv.line(cx+52, cy+118, cx+118, cy+178, 26, CLOCK_D)
cv.ellipse(cx-118, cy+206, 40, 20, INK); cv.ellipse(cx+132, cy+186, 40, 20, INK)
cv.line(cx-108, cy+30, cx-196, cy-66, 24, CLOCK_D)      # left arm up
cv.line(cx+108, cy+30, cx+188, cy-92, 24, CLOCK_D)      # right arm up
cv.ellipse(cx-216, cy-96, 62, 62, GOLD)                  # cymbals
cv.ellipse(cx-216, cy-96, 62, 62, GOLD)
cv.ring(cx-216, cy-96, 44, 9, GOLD_D); cv.circle(cx-216, cy-96, 15, GOLD_D)
cv.ellipse(cx+208, cy-124, 62, 62, GOLD)
cv.ring(cx+208, cy-124, 44, 9, GOLD_D); cv.circle(cx+208, cy-124, 15, GOLD_D)
# bells + hammer
cv.ellipse(cx-96, cy-128, 58, 40, GOLD, rot=-0.6)
cv.ellipse(cx+96, cy-128, 58, 40, GOLD, rot=0.6)
cv.line(cx, cy-118, cx+34, cy-168, 16, INK); cv.circle(cx+42, cy-176, 22, CLOCK)
cv.line(cx-70, cy-96, cx-96, cy-122, 14, INK); cv.line(cx+70, cy-96, cx+96, cy-122, 14, INK)
# body and face
cv.circle(cx, cy, 132, CLOCK)
cv.circle(cx, cy, 132, CLOCK)
cv.ring(cx, cy, 124, 10, CLOCK_D)
cv.circle(cx, cy, 104, FACE)
for i in range(12):                                      # tick marks, no numerals
    a = i * math.pi / 6
    r0 = 84 if i % 3 == 0 else 92
    cv.line(cx + r0*math.cos(a), cy + r0*math.sin(a),
            cx + 100*math.cos(a), cy + 100*math.sin(a), 9 if i % 3 == 0 else 6, INK)
cv.line(cx, cy, cx+18, cy-72, 13, INK)                   # hands: nearly time
cv.line(cx, cy, cx+66, cy+30, 10, CLOCK_D)
cv.circle(cx, cy, 13, INK)
# face of the clock itself: squeezed eyes, screaming mouth, sweat
cv.line(cx-58, cy-38, cx-26, cy-22, 11, INK); cv.line(cx-58, cy-22, cx-26, cy-38, 11, INK)
cv.line(cx+26, cy-38, cx+58, cy-22, 11, INK); cv.line(cx+26, cy-22, cx+58, cy-38, 11, INK)
cv.ellipse(cx, cy+52, 34, 42, INK)                       # open screaming mouth
cv.ellipse(cx, cy+72, 20, 16, PINK)
for (sx, sy) in [(cx-158, cy-60), (cx+162, cy-30), (cx-140, cy+70), (cx+150, cy+86)]:
    cv.poly([(sx, sy-26), (sx-15, sy+14), (sx+15, sy+14)], SWEAT)
    cv.circle(sx, sy+14, 15, SWEAT)
# motion shake lines by the bells
for (x0, y0, x1, y1) in [(cx-196, cy-150, cx-238, cy-186), (cx+196, cy-150, cx+238, cy-186),
                         (cx-210, cy-90, cx-262, cy-96), (cx+210, cy-90, cx+262, cy-96)]:
    cv.line(x0, y0, x1, y1, 11, WHITE)

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
cv.save(os.path.join(out_dir, "entry.png"))
print("wrote entry.png")
