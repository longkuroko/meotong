import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 720, 1280, 24, 45.0
NF = int(DUR * FPS)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_CAP = ImageFont.truetype(FB, 40)
F_BIG = ImageFont.truetype(FB, 62)
F_MID = ImageFont.truetype(FB, 34)
F_SM = ImageFont.truetype(FB, 26)

ORANGE = (240, 150, 60); ORANGE_D = (200, 110, 40); CREAM = (255, 235, 205)
PINK = (245, 150, 160); BLACK = (30, 30, 35); WHITE = (255, 255, 255)
SKIN = (250, 210, 175); HAIR = (70, 45, 35); TIE = (200, 40, 60)

SCENES = [  # start, end, caption
    (0, 5, "6 giờ sáng. Sếp đã có mặt. Nhân viên thì chưa."),
    (5, 12, "Nhắc nhở lần một. Nhẹ nhàng thôi."),
    (12, 20, "Lần hai. Sếp bắt đầu mất kiên nhẫn."),
    (20, 28, "Tốt. Đi theo sếp. Nhanh lên."),
    (28, 38, "Năng suất hôm nay: tạm được. Thưởng một cái vẫy đuôi."),
    (38, 45, "Sếp đi họp đây. Đừng làm phiền."),
]

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t

def ell(d, cx, cy, rx, ry, fill, outline=None, w=0):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=w)

def tail(d, x, y, s, ang, up=False):
    pts = []
    for i in range(14):
        u = i / 13
        if up:
            px = x + s * (10 * math.sin(ang + u * 2) * u)
            py = y - s * 130 * u
        else:
            px = x + s * 110 * u
            py = y - s * (60 * math.sin(u * 2.5 + ang) * u + 40 * u)
        pts.append((px, py))
    d.line(pts, fill=ORANGE_D, width=int(22 * s), joint="curve")
    ell(d, pts[-1][0], pts[-1][1], 11 * s, 11 * s, ORANGE_D)

def cat_head(d, cx, cy, s, eyes="open", mouth="smug", look=0):
    for sx in (-1, 1):  # ears
        d.polygon([(cx + sx * 85 * s, cy - 40 * s), (cx + sx * 70 * s, cy - 125 * s), (cx + sx * 20 * s, cy - 75 * s)], fill=ORANGE)
        d.polygon([(cx + sx * 72 * s, cy - 55 * s), (cx + sx * 66 * s, cy - 105 * s), (cx + sx * 35 * s, cy - 75 * s)], fill=PINK)
    ell(d, cx, cy, 100 * s, 85 * s, ORANGE)
    for k in (-1, 0, 1):  # stripes
        d.line([(cx + k * 25 * s, cy - 84 * s), (cx + k * 20 * s, cy - 55 * s)], fill=ORANGE_D, width=int(9 * s))
    ell(d, cx, cy + 35 * s, 55 * s, 38 * s, CREAM)
    for sx in (-1, 1):
        ex, ey = cx + sx * 40 * s, cy - 5 * s
        if eyes == "closed":
            d.arc([ex - 20 * s, ey - 12 * s, ex + 20 * s, ey + 12 * s], 200, 340, fill=BLACK, width=int(6 * s))
        elif eyes == "half":
            ell(d, ex, ey, 20 * s, 18 * s, WHITE)
            ell(d, ex + look * 6 * s, ey + 4 * s, 9 * s, 13 * s, BLACK)
            d.rectangle([ex - 22 * s, ey - 20 * s, ex + 22 * s, ey - 2 * s], fill=ORANGE)
            d.line([(ex - 22 * s, ey - 2 * s), (ex + 22 * s, ey - 2 * s)], fill=BLACK, width=int(5 * s))
        else:
            ell(d, ex, ey, 20 * s, 22 * s, WHITE)
            ell(d, ex + look * 6 * s, ey, 10 * s, 16 * s, BLACK)
            ell(d, ex + look * 6 * s + 4 * s, ey - 6 * s, 4 * s, 4 * s, WHITE)
    # eyebrows: boss frown
    for sx in (-1, 1):
        d.line([(cx + sx * 60 * s, cy - 40 * s), (cx + sx * 22 * s, cy - 30 * s)], fill=ORANGE_D, width=int(7 * s))
    d.polygon([(cx - 10 * s, cy + 18 * s), (cx + 10 * s, cy + 18 * s), (cx, cy + 30 * s)], fill=PINK)
    if mouth == "open":
        ell(d, cx, cy + 48 * s, 16 * s, 16 * s, (120, 30, 40))
    elif mouth == "chew":
        d.line([(cx - 18 * s, cy + 42 * s), (cx + 18 * s, cy + 42 * s)], fill=BLACK, width=int(5 * s))
    else:
        d.arc([cx - 22 * s, cy + 20 * s, cx, cy + 45 * s], 20, 160, fill=BLACK, width=int(5 * s))
        d.arc([cx, cy + 20 * s, cx + 22 * s, cy + 45 * s], 20, 160, fill=BLACK, width=int(5 * s))
    for sx in (-1, 1):
        for k in (-1, 1):
            d.line([(cx + sx * 50 * s, cy + 30 * s), (cx + sx * 120 * s, cy + (30 + k * 14) * s)], fill=(90, 60, 40), width=max(2, int(3 * s)))

def cat_sit(d, cx, cy, s, t, **kw):
    """cx, cy = bottom center"""
    tail(d, cx + 60 * s, cy - 30 * s, s, math.sin(t * 3) * 0.6)
    ell(d, cx, cy - 110 * s, 95 * s, 115 * s, ORANGE)
    ell(d, cx, cy - 95 * s, 55 * s, 85 * s, CREAM)
    for sx in (-1, 1):
        ell(d, cx + sx * 45 * s, cy - 15 * s, 32 * s, 20 * s, ORANGE)
    # boss tie
    tx, ty = cx, cy - 200 * s
    d.polygon([(tx - 18 * s, ty), (tx + 18 * s, ty), (tx, ty + 18 * s)], fill=TIE)
    d.polygon([(tx - 12 * s, ty + 14 * s), (tx + 12 * s, ty + 14 * s), (tx + 16 * s, ty + 80 * s), (tx, ty + 98 * s), (tx - 16 * s, ty + 80 * s)], fill=TIE)
    cat_head(d, cx, cy - 265 * s, s, **kw)

def cat_walk(d, cx, cy, s, t, tail_up=False, dirn=1, **kw):
    """side-ish view, cx,cy = feet line center; dirn 1 = facing right"""
    ph = t * 10
    if tail_up:
        tail(d, cx - dirn * 120 * s, cy - 120 * s, s, t * 6, up=True)
    else:
        tail(d, cx - dirn * 120 * s, cy - 110 * s, s * dirn if dirn > 0 else s, math.sin(t * 4))
    for k, off in enumerate((-90, -60, 60, 90)):
        lift = max(0, math.sin(ph + k * math.pi / 2)) * 18 * s
        d.rounded_rectangle([cx + dirn * off * s - 14 * s, cy - 90 * s, cx + dirn * off * s + 14 * s, cy - lift], 12 * s, fill=ORANGE_D if k % 2 else ORANGE)
    ell(d, cx, cy - 115 * s, 140 * s, 65 * s, ORANGE)
    for k in (-1, 0, 1):
        d.line([(cx + k * 40 * s, cy - 178 * s), (cx + k * 40 * s - 5 * s, cy - 140 * s)], fill=ORANGE_D, width=int(10 * s))
    hx = cx + dirn * 130 * s
    tx, ty = hx - dirn * 30 * s, cy - 115 * s
    d.polygon([(tx - 14 * s, ty), (tx + 14 * s, ty), (tx, ty + 60 * s)], fill=TIE)
    cat_head(d, hx, cy - 170 * s, s * 0.8, **kw)

def human_head(d, cx, cy, s, eyes="closed", messy=False, mouth="flat"):
    ell(d, cx, cy, 80 * s, 90 * s, SKIN)
    if messy:
        for k in range(9):
            a = math.pi * (1.05 + k * 0.11)
            x0, y0 = cx + math.cos(a) * 70 * s, cy + math.sin(a) * 80 * s
            d.line([(x0, y0), (x0 + math.cos(a) * 45 * s, y0 + math.sin(a) * 55 * s)], fill=HAIR, width=int(16 * s))
    d.chord([cx - 85 * s, cy - 100 * s, cx + 85 * s, cy + 40 * s], 180, 360, fill=HAIR)
    for i, sx in enumerate((-1, 1)):
        ex, ey = cx + sx * 30 * s, cy + 10 * s
        e = eyes if not isinstance(eyes, tuple) else eyes[i]
        if e == "closed":
            d.arc([ex - 15 * s, ey - 8 * s, ex + 15 * s, ey + 10 * s], 10, 170, fill=BLACK, width=int(5 * s))
        elif e == "tired":
            ell(d, ex, ey, 8 * s, 8 * s, BLACK)
            d.arc([ex - 16 * s, ey + 4 * s, ex + 16 * s, ey + 20 * s], 20, 160, fill=(150, 110, 160), width=int(4 * s))
        else:
            ell(d, ex, ey, 12 * s, 14 * s, WHITE, BLACK, int(3 * s))
            ell(d, ex, ey, 6 * s, 7 * s, BLACK)
    if mouth == "yawn":
        ell(d, cx, cy + 50 * s, 18 * s, 26 * s, (110, 30, 40))
    elif mouth == "sad":
        d.arc([cx - 20 * s, cy + 45 * s, cx + 20 * s, cy + 70 * s], 200, 340, fill=BLACK, width=int(5 * s))
    else:
        d.line([(cx - 15 * s, cy + 52 * s), (cx + 15 * s, cy + 52 * s)], fill=BLACK, width=int(5 * s))

def bedroom(d, dark=0.0):
    wall = tuple(int(c * (1 - dark)) for c in (255, 214, 170))
    d.rectangle([0, 0, W, H], fill=wall)
    # window with sunrise
    d.rounded_rectangle([420, 120, 660, 400], 12, fill=(255, 190, 120), outline=(150, 100, 70), width=10)
    ell(d, 540, 370, 60, 60, (255, 230, 120))
    d.line([(540, 120), (540, 400)], fill=(150, 100, 70), width=8)
    d.line([(420, 260), (660, 260)], fill=(150, 100, 70), width=8)
    d.rectangle([0, 980, W, H], fill=(190, 140, 100))

def clock(d, x, y, t):
    ell(d, x, y, 70, 70, WHITE, (120, 80, 60), 8)
    d.line([(x, y), (x, y - 45)], fill=BLACK, width=7)
    d.line([(x, y), (x, y + 50)], fill=BLACK, width=5)
    a = t * 2 * math.pi / 60 * 6
    d.line([(x, y), (x + math.sin(a) * 55, y - math.cos(a) * 55)], fill=TIE, width=3)
    d.text((x, y + 95), "06:00", font=F_MID, fill=BLACK, anchor="mm")

def bed(d, y=760):
    d.rounded_rectangle([20, y, 700, y + 260], 30, fill=(140, 90, 60))
    d.rounded_rectangle([40, y - 40, 680, y + 180], 40, fill=(250, 250, 255))
    ell(d, 170, y - 30, 130, 60, (235, 240, 255), (200, 205, 230), 4)

def blanket(d, y, cover_head=0.0):
    top = y + 10 - cover_head * 140
    left = 260 - cover_head * 200
    d.rounded_rectangle([left, top, 690, y + 200], 50, fill=(110, 160, 220))
    for k in range(5):
        d.line([(left + 40 + k * 90, top + 20), (left + 70 + k * 90, y + 190)], fill=(90, 140, 200), width=6)

def zzz(d, x, y, t):
    for k in range(3):
        p = (t * 0.8 + k / 3) % 1
        d.text((x + p * 60, y - p * 140), "z", font=ImageFont.truetype(FB, int(30 + 30 * p)), fill=(90, 90, 160, ), anchor="mm")

def kitchen(d):
    d.rectangle([0, 0, W, H], fill=(205, 235, 215))
    for yy in range(0, 980, 80):
        d.line([(0, yy), (W, yy)], fill=(190, 222, 200), width=3)
    d.rectangle([0, 900, W, H], fill=(230, 200, 150))
    d.rectangle([0, 300, W, 380], fill=(160, 110, 80))
    d.rectangle([60, 380, 660, 520], fill=(180, 130, 95))

def caption(img, d, text, t_in, t):
    if t < t_in: return
    p = ease((t - t_in) / 0.35)
    n = min(len(text), int((t - t_in) * 28))
    shown = text[:n]
    # wrap full text to fixed layout
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if d.textlength(test, font=F_CAP) > W - 120: lines.append(cur); cur = w_
        else: cur = test
    lines.append(cur)
    lh = 54; bh = lh * len(lines) + 50
    y0 = int(H - 70 - bh + (1 - p) * 60)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([40, y0, W - 40, y0 + bh], 28, fill=(25, 25, 40, int(215 * p)))
    od.polygon([(110, y0), (150, y0), (100, y0 - 30)], fill=(25, 25, 40, int(215 * p)))
    img.alpha_composite(ov)
    d2 = ImageDraw.Draw(img)
    rem = len(shown)
    for i, ln in enumerate(lines):
        part = ln[:max(0, rem)]; rem -= len(ln) + 1
        d2.text((W // 2, y0 + 25 + lh * i + lh // 2), part, font=F_CAP, fill=(255, 240, 160), anchor="mm")

def label(d, k, name):
    d.rounded_rectangle([30, 40, 30 + 40 + d.textlength(name, font=F_SM), 90], 22, fill=(255, 255, 255))
    d.text((50, 65), name, font=F_SM, fill=(120, 80, 60), anchor="lm")

# ---------------- scenes ----------------
def s1(img, d, t):
    bedroom(d); clock(d, 150, 260, t)
    bed(d, 860)
    bob = math.sin(t * 2) * 4
    zoom = 1.15 + 0.08 * ease(t / 5)
    cat_sit(d, 360, 900 + bob, zoom, t, eyes="open", mouth="smug", look=0)
    if t < 2.2:
        a = ease(t / 0.5) * (1 - ease((t - 1.8) / 0.4))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle([60, 470, 660, 640], 30, fill=(200, 40, 60, int(235 * a)))
        od.text((W // 2, 520), "SẾP MÈO", font=F_BIG, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        od.text((W // 2, 595), "ĐÒI ĂN SÁNG", font=F_MID, fill=(255, 230, 150, int(255 * a)), anchor="mm")
        img.alpha_composite(ov)
    return 2.3

def s2(img, d, t):
    bedroom(d, 0.15); bed(d)
    cover = ease((t - 4.6) / 0.8)
    human_head(d, 170, 720, 0.9, eyes="closed")
    if t > 3.3 and t < 4.6:  # nose tickle reaction
        d.text((290, 640), "?!", font=F_BIG, fill=TIE, anchor="mm")
    blanket(d, 740, cover)
    zzz(d, 260, 620, t)
    x = lerp(-250, 950, ease(t / 6.5))
    cat_walk(d, x, 790, 0.9, t, eyes="half", mouth="smug", look=-1)
    return 0.6

def s3(img, d, t):
    bedroom(d, 0.1); bed(d, 820)
    human_head(d, 200, 780, 0.9, eyes=("closed", "open" if t > 5.3 else "closed"))
    blanket(d, 800, 0.35)
    # nightstand
    d.rectangle([470, 600, 710, 980], fill=(150, 100, 70))
    d.rectangle([460, 585, 720, 615], fill=(120, 80, 55))
    push = ease((t - 1) / 4.2)
    cx = lerp(540, 690, push)
    shake = math.sin(t * 40) * 2 if 1 < t < 5.2 else 0
    d.polygon([(cx - 30, 500), (cx + 30, 500), (cx + 24, 585), (cx - 24, 585)], fill=(120, 200, 230))
    d.arc([cx + 15, 515, cx + 55, 560], 270, 90, fill=(120, 200, 230), width=8)
    # cat behind stand, paw reaching
    cat_head(d, 400, 480, 0.9, eyes="half", mouth="smug", look=1)
    pw = cx - 35 + shake
    d.rounded_rectangle([450, 520, pw, 555], 18, fill=ORANGE)
    ell(d, pw, 538, 24, 22, CREAM)
    if t > 5.3:
        d.text((300, 640), "!", font=F_BIG, fill=TIE, anchor="mm")
    if t > 6.0:
        d.text((560, 420), "SẮP RƠI!", font=F_MID, fill=TIE, anchor="mm")
    return 0.6

def s4(img, d, t):
    if t < 3.6:
        bedroom(d); bed(d, 900)
        rise = ease(t / 1.0)
        y = lerp(820, 640, rise)
        d.rounded_rectangle([90, y + 70, 290, y + 330], 60, fill=(240, 240, 240))
        human_head(d, 190, y, 1.0, eyes="tired", messy=True, mouth="flat")
        blanket(d, 900, 0)
        cat_sit(d, 520, 980, 0.8, t, eyes="open", mouth="open" if 1.2 < t < 2.2 else "smug", look=-1)
    else:
        tt = t - 3.6
        d.rectangle([0, 0, W, H], fill=(255, 214, 170))
        d.rectangle([0, 980, W, H], fill=(190, 140, 100))
        # hallway sign
        d.rounded_rectangle([470, 180, 690, 290], 16, fill=(90, 150, 90))
        d.text((580, 235), "BẾP →", font=F_MID, fill=WHITE, anchor="mm")
        x = lerp(-200, 800, ease(tt / 4.2))
        cat_walk(d, x, 990, 0.85, t * 1.6, tail_up=True, eyes="open", mouth="smug", look=1)
        hx = x - 420
        human_head(d, hx, 640, 1.0, eyes="tired", messy=True)
        d.rounded_rectangle([hx - 90, 720, hx + 90, 1000], 50, fill=(240, 240, 240))
        if tt > 0.5:
            for k in range(3):
                d.line([(x - 300 - k * 40, 870 + k * 30), (x - 220 - k * 40, 870 + k * 30)], fill=(200, 160, 120), width=6)
    return 0.8

def s5(img, d, t):
    kitchen(d)
    bx, by = 400, 880
    # human sitting
    human_head(d, 140, 590, 0.95, eyes="tired", mouth="yawn" if (t % 4) < 1.6 else "flat")
    d.rounded_rectangle([50, 670, 240, 910], 50, fill=(240, 240, 240))
    # kibble bag pouring
    if t < 3.2:
        d.polygon([(470, 420), (600, 380), (640, 560), (520, 590)], fill=(220, 80, 70))
        d.text((560, 490), "HẠT", font=F_SM, fill=WHITE, anchor="mm")
        rng = np.random.default_rng(int(t * 24))
        for k in range(14):
            py = 580 + ((t * 600 + k * 37) % 260)
            ell(d, 470 + rng.integers(-20, 20), py, 9, 7, (150, 90, 40))
    # bowl
    level = min(1, t / 3)
    d.chord([bx - 130, by - 110, bx + 130, by + 40], 0, 180, fill=(70, 130, 220))
    for k in range(int(level * 18)):
        ell(d, bx - 100 + (k * 47) % 200, by - 40 - (k // 6) * 9, 12, 9, (150, 90, 40))
    # cat eating
    eat = t > 3.2
    bob = abs(math.sin(t * 7)) * 18 if eat else 0
    cat_sit(d, 570, 930, 0.8, t * (3 if t > 7 else 1), eyes="closed" if eat else "open", mouth="chew" if eat else "open")
    if t > 7:
        d.text((640, 520), "♥", font=F_BIG, fill=TIE, anchor="mm")
    if eat:
        d.text((420 + bob, 740), "rộp rộp", font=F_SM, fill=(120, 70, 40), anchor="mm")
    return 1.0

def s6(img, d, t):
    bedroom(d, 0.05); bed(d, 820)
    # cat curled on pillow spot
    ell(d, 200, 760, 140, 70, ORANGE)
    tail(d, 300, 770, 0.8, 0.3)
    cat_head(d, 120, 730, 0.75, eyes="closed", mouth="smug")
    zzz(d, 200, 640, t)
    # human standing, looking at camera
    human_head(d, 520, 520, 1.0, eyes="open", messy=True, mouth="sad")
    d.rounded_rectangle([420, 600, 620, 980], 60, fill=(240, 240, 240))
    ell(d, 600, 470, 12, 20, (120, 190, 240))  # sweat drop
    if t > 3.4:
        a = ease((t - 3.4) / 0.5)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle([0, 0, W, H], fill=(20, 20, 40, int(200 * a)))
        od.text((W // 2, 520), "Bạn cũng có sếp", font=F_BIG, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        od.text((W // 2, 600), "như thế này không?", font=F_BIG, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        od.text((W // 2, 720), "Bình luận bên dưới nhé!", font=F_MID, fill=(255, 230, 150, int(255 * a)), anchor="mm")
        img.alpha_composite(ov)
        return None
    return 0.5

FUNCS = [s1, s2, s3, s4, s5, s6]
NAMES = ["Mở màn", "Gọi lần 1", "Gọi lần 2", "Thắng lợi", "Bữa sáng", "Kết"]

def frame(i):
    T = i / FPS
    k = next(j for j, (a, b, _) in enumerate(SCENES) if a <= T < b or j == 5)
    a, b, cap = SCENES[k]
    t = T - a
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    cin = FUNCS[k](img, d, t)
    d = ImageDraw.Draw(img)
    label(d, k, f"{k + 1}/6 · {NAMES[k]}")
    if cin is not None and not (k == 5 and t > 3.4):
        caption(img, d, cap, cin, t)
    # iris transition
    TR = 0.35
    r = None
    if k > 0 and t < TR: r = ease(t / TR)
    if k < 5 and (b - a) - t < TR: r = ease(((b - a) - t) / TR)
    if k == 5 and (b - a) - t < 0.6: r = None; fade = ((b - a) - t) / 0.6
    else: fade = 1
    out = img.convert("RGB")
    if r is not None and r < 1:
        mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
        R = r * 760
        md.ellipse([W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R], fill=255)
        out = Image.composite(out, Image.new("RGB", (W, H), (0, 0, 0)), mask)
    if fade < 1:
        out = Image.blend(Image.new("RGB", (W, H)), out, max(0, fade))
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for T in [1, 3, 8, 10, 16, 19, 21, 25, 30, 34, 40, 43]:
            frame(int(T * FPS)).save(f"/tmp/prev_{T:02d}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/video.mp4"], stdin=subprocess.PIPE)
    for i in range(NF):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
