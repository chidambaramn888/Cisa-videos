#!/usr/bin/env python3
"""Cinematic short renderer. Each video gets its own world: palette, animated motif,
title font and an original epic score (key, tempo, progression).
Usage: python3 grand.py content/b2-<slug>.json videos/b2-<slug>.mp4 [--still N]
"""
import json, math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import lfilter, fftconvolve

W, H, FPS, SLIDE = 1080, 1920, 30, 10.0
HW, HH = W // 2, H // 2
GF = "/usr/share/fonts/truetype/google-fonts/"
FONTS = {"anton": GF + "ofl/anton/Anton-Regular.ttf", "archivo": GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf",
         "inter_black": "/usr/share/fonts/opentype/inter/Inter-Black.otf"}
def IF(w, s): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)

# ---------------------------------------------------------------- themes
# c1/c2 background gradient, acc = hero accent, hi = highlight, glow = light colour
THEMES = {
 "is-cisa-hard":        dict(c1=(6,12,30),  c2=(14,34,72), acc=(255,196,40), hi=(255,90,70),  glow=(255,210,120), motif="rays",    font="anton",   key=50, bpm=88, prog=0),
 "ten-mistakes":        dict(c1=(20,4,6),   c2=(60,12,16), acc=(255,170,40), hi=(255,70,50),  glow=(255,120,60),  motif="embers",  font="anton",   key=45, bpm=96, prog=1),
 "score-450":           dict(c1=(2,14,26),  c2=(6,46,70),  acc=(70,230,255), hi=(255,200,60), glow=(120,230,255), motif="rings",   font="archivo", key=52, bpm=92, prog=2),
 "study-plan":          dict(c1=(4,6,24),   c2=(20,26,80), acc=(255,200,70), hi=(90,170,255), glow=(130,150,255), motif="grid",    font="anton",   key=48, bpm=100,prog=3),
 "domain-4":            dict(c1=(2,18,20),  c2=(6,52,58),  acc=(60,255,200), hi=(255,190,60), glow=(80,255,210),  motif="network", font="anton",   key=47, bpm=90, prog=0),
 "three-lines":         dict(c1=(2,16,12),  c2=(4,48,36),  acc=(120,255,170),hi=(255,215,90), glow=(90,255,170),  motif="aurora",  font="archivo", key=53, bpm=84, prog=2),
 "risk-appetite":       dict(c1=(24,6,40),  c2=(90,30,60), acc=(255,150,60), hi=(255,90,140), glow=(255,140,90),  motif="grid",    font="anton",   key=49, bpm=94, prog=1),
 "cia-vs-cisa":         dict(c1=(4,20,14),  c2=(10,60,42), acc=(255,210,80), hi=(80,255,170), glow=(255,225,140), motif="rays",    font="anton",   key=51, bpm=98, prog=3),
 "aaia-or-cisa":        dict(c1=(10,4,30),  c2=(40,14,90), acc=(190,120,255),hi=(60,230,255), glow=(170,110,255), motif="network", font="archivo", key=46, bpm=92, prog=2),
 "aaia-worth":          dict(c1=(2,6,24),   c2=(30,10,70), acc=(80,230,255), hi=(220,120,255),glow=(110,200,255), motif="stars",   font="anton",   key=54, bpm=86, prog=0),
 "no-stats":            dict(c1=(20,2,24),  c2=(70,8,70),  acc=(255,80,200), hi=(80,240,255), glow=(255,100,220), motif="rings",   font="anton",   key=44, bpm=100,prog=1),
 "control-objectives":  dict(c1=(18,4,8),   c2=(56,10,22), acc=(255,80,90),  hi=(255,210,120),glow=(255,90,100),  motif="grid",    font="archivo", key=50, bpm=90, prog=3),
 "audit-vs-assessment": dict(c1=(2,16,22),  c2=(10,40,60), acc=(255,110,100),hi=(90,240,220), glow=(90,230,220),  motif="aurora",  font="anton",   key=52, bpm=88, prog=0),
 "wardrobe":            dict(c1=(16,4,10),  c2=(50,14,30), acc=(255,200,90), hi=(255,110,140),glow=(255,180,90),  motif="embers",  font="anton",   key=47, bpm=84, prog=2),
}
EXAM = {  # emotional closer per exam
 "CISA Success Bundle": ("THIS IS YOUR YEAR.", "PASS CISA. FIRST ATTEMPT."),
 "cia": ("THIS IS YOUR YEAR.", "BECOME A CERTIFIED INTERNAL AUDITOR."),
 "aaia": ("THE FUTURE NEEDS YOU.", "LEAD THE AI AUDIT WAVE."),
 "ia": ("THIS IS YOUR MOMENT.", "BECOME THE AUDITOR THEY TRUST."),
}

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------------------------------------------------------- backgrounds (half res)
class BG:
    def __init__(s, th, seed):
        s.th = th; s.rng = np.random.default_rng(seed)
        y = np.linspace(0, 1, HH)[:, None, None]
        s.base = (np.array(th["c1"]) * (1 - y) + np.array(th["c2"]) * y) * np.ones((1, HW, 1))
        yy, xx = np.mgrid[0:HH, 0:HW]
        s.xx, s.yy = xx.astype(np.float32), yy.astype(np.float32)
        s.vig = (1 - 0.55 * (((xx - HW / 2) / (HW * .75)) ** 2 + ((yy - HH / 2) / (HH * .75)) ** 2)).clip(0.25, 1)[..., None]
        s.glow = np.array(th["glow"], np.float32) / 255
        s.acc = np.array(th["acc"], np.float32) / 255
        m = th["motif"]; r = s.rng
        if m in ("stars", "embers"):
            n = 260 if m == "stars" else 150
            s.p = np.c_[r.uniform(0, HW, n), r.uniform(0, HH, n), r.uniform(.2, 1, n), r.uniform(0, 6.28, n)]
        if m == "network":
            s.p = np.c_[r.uniform(0, HW, 46), r.uniform(0, HH, 46), r.normal(0, 8, 46), r.normal(0, 8, 46)]
        if m == "rays":
            s.ang = np.arctan2(s.xx - HW / 2, s.yy + 120); s.dist = np.hypot(s.xx - HW / 2, s.yy + 120)
        if m == "rings":
            s.dist = np.hypot(s.xx - HW / 2, s.yy - HH * .42)

    def frame(s, t, energy):
        th, m = s.th, s.th["motif"]
        img = s.base.copy() / 255
        # drifting soft glow
        gx = HW * (.5 + .3 * math.sin(t * .23)); gy = HH * (.32 + .1 * math.cos(t * .17))
        g = np.exp(-(((s.xx - gx) / 300) ** 2 + ((s.yy - gy) / 360) ** 2))[..., None]
        img += g * s.glow * (.22 + .1 * energy)
        if m == "rays":
            v = (0.5 + 0.5 * np.cos(9 * (s.ang - .06 * t))) ** 6 * np.exp(-s.dist / 900)
            img += v[..., None] * s.glow * (.30 + .2 * energy)
        elif m == "rings":
            ph = (s.dist - t * 70) % 120
            v = np.exp(-((ph - 60) / 3.5) ** 2) * np.exp(-s.dist / 520)
            img += v[..., None] * s.acc * (.35 + .25 * energy)
        elif m == "aurora":
            for k, (amp, fr, sp) in enumerate([(60, .011, .5), (40, .017, -.35), (30, .007, .25)]):
                cy = HH * (.25 + .12 * k) + amp * np.sin(s.xx * fr + t * sp + k)
                v = np.exp(-((s.yy - cy) / (38 + 10 * k)) ** 2)
                img += v[..., None] * (s.glow if k != 1 else s.acc) * (.22 + .1 * energy)
        if m in ("grid", "stars", "embers", "network"):
            pil = Image.fromarray((img.clip(0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil, "RGBA")
            gc = tuple(int(c) for c in th["glow"])
            if m == "grid":
                hz = int(HH * .62)
                for i in range(-14, 15):
                    d.line([(HW / 2 + i * 14, hz), (HW / 2 + i * 120, HH)], fill=gc + (70,), width=1)
                off = (t * 0.6) % 1
                for k in range(14):
                    z = (k + off) / 14; yv = hz + (HH - hz) * z ** 2.2
                    d.line([(0, yv), (HW, yv)], fill=gc + (int(30 + 80 * z),), width=1)
                d.rectangle((0, hz - 2, HW, hz + 1), fill=gc + (150,))
            elif m in ("stars", "embers"):
                for x, y, z, ph in s.p:
                    if m == "stars":
                        yy = (y - t * 14 * z) % HH; a = int(120 + 120 * z * (0.6 + 0.4 * math.sin(t * 3 + ph))); rr = z * 1.6
                        d.ellipse((x - rr, yy - rr, x + rr, yy + rr), fill=(255, 255, 255, a))
                    else:
                        yy = HH - (y + t * 40 * z) % (HH + 40); xx = x + 18 * math.sin(t * .8 + ph); rr = 1 + 2 * z
                        a = int(200 * z * max(yy / HH, 0) ** .5)
                        d.ellipse((xx - rr * 2.5, yy - rr * 2.5, xx + rr * 2.5, yy + rr * 2.5), fill=gc + (a // 5,))
                        d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=(255, 230, 180, a))
            else:  # network
                pts = [((x + vx * t) % HW, (y + vy * t) % HH) for x, y, vx, vy in s.p]
                for i, a in enumerate(pts):
                    for b in pts[i + 1:]:
                        dd = math.hypot(a[0] - b[0], a[1] - b[1])
                        if dd < 130: d.line([a, b], fill=gc + (int(110 * (1 - dd / 130)),), width=1)
                for (x, y), (_, _, _, _) in zip(pts, s.p):
                    d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=gc + (220,))
            img = np.asarray(pil, np.float32) / 255
        img = img * s.vig
        img += s.rng.normal(0, .008, (HH, HW, 1))  # film grain
        return Image.fromarray((img.clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)

# ---------------------------------------------------------------- text elements
def wrap(text, font, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); out, line = [], ""
    for word in text.split():
        t = (line + " " + word).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = word
    return out + [line]

class El:
    """Pre-rendered RGBA layer with an entrance animation."""
    def __init__(s, img, x, y, t0, kind="rise", dur=.7, glow=None):
        s.img, s.x, s.y, s.t0, s.kind, s.dur = img, x, y, t0, kind, dur
        s.glow = None
        if glow:
            a = img.split()[3].filter(ImageFilter.GaussianBlur(18))
            s.glow = Image.merge("RGBA", [Image.new("L", img.size, c) for c in glow] + [a.point(lambda v: min(255, int(v * 1.6)))])
    def draw(s, frame, t, out_a=1.0):
        p = (t - s.t0) / s.dur
        if p <= 0: return
        a = ease_out(p) * out_a
        if a <= 0.01: return
        img, x, y = s.img, s.x, s.y
        if s.kind == "rise": y += int(70 * (1 - ease_out(p)))
        elif s.kind == "left": x -= int(160 * (1 - ease_out(p)))
        elif s.kind == "slam" and p < 1:
            sc = 1 + 0.9 * (1 - ease_back(p))
            nw, nh = int(img.width * sc), int(img.height * sc)
            img = img.resize((max(nw, 1), max(nh, 1)), Image.BILINEAR)
            x -= (nw - s.img.width) // 2; y -= (nh - s.img.height) // 2
        if s.glow is not None and (s.kind != "slam" or p >= 1):
            pulse = .55 + .25 * math.sin(t * 2.4)
            frame.alpha_composite(fade(s.glow, a * pulse), (x - 0, y - 0))
        frame.alpha_composite(fade(img, a), (max(x, -img.width + 1), y))

def fade(img, a):
    if a >= .999: return img
    r = img.copy(); r.putalpha(img.split()[3].point(lambda v: int(v * a))); return r

def text_img(lines, font, fill, gap=8, stroke=0, stroke_fill=None, align="left", maxw=None):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    asc, desc = font.getmetrics(); lh = asc + desc
    w = int(max(d.textlength(l, font=font) for l in lines)) + 2 * stroke + 40
    if maxw: w = max(w, maxw)
    h = lh * len(lines) + gap * (len(lines) - 1) + 2 * stroke + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lx = 20 + stroke if align == "left" else (w - d.textlength(l, font=font)) / 2
        dd.text((lx, 20 + stroke + i * (lh + gap)), l, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def gradient_text(lines, font, c_top, c_bot, gap=8):
    m = text_img(lines, font, (255, 255, 255, 255), gap)
    y = np.linspace(0, 1, m.height)[:, None, None]
    col = (np.array(c_top) * (1 - y) + np.array(c_bot) * y) * np.ones((1, m.width, 1))
    out = np.dstack([col, np.asarray(m)[..., 3:4]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

# ---------------------------------------------------------------- slide layouts
M = 80
def build_slides(c, th):
    hf = FONTS[th["font"]]; acc, hi = th["acc"], th["hi"]
    def big(sz): return ImageFont.truetype(hf, sz)
    white, soft = (255, 255, 255), (222, 230, 242)
    slides = []; n = len(c["slides"])
    for i, s in enumerate(c["slides"]):
        els = []
        if s["kind"] == "cover":
            els.append(El(text_img([s["kicker"]], IF("Bold", 40), acc + (255,)), M - 20, 430, .3, "left"))
            body = IF("Medium", 54); blines = wrap(s["body"], body, W - 2 * M)
            for sz in range(180, 70, -6):
                f = big(sz if th["font"] == "anton" else int(sz * .75)); lines = wrap(s["title"].upper(), f, W - 2 * M)
                step = int(f.size * (1.08 if th["font"] == "anton" else 1.2))
                if 510 + step * len(lines) + 40 + 70 * len(blines) < 1340 and len(lines) <= 4: break
            y = 500
            for k, ln in enumerate(lines):
                im = gradient_text([ln], f, (255, 255, 255), tuple(int(.55 * a + .45 * 255) for a in acc))
                els.append(El(im, M - 20, y, .6 + .35 * k, "slam", .55, glow=th["glow"])); y += step
            els.append(El(text_img(blines, body, soft + (255,), 16), M - 20, y + 30, 1.0 + .35 * len(lines), "rise"))
            badge = Image.new("RGBA", (560, 96), (0, 0, 0, 0)); bd = ImageDraw.Draw(badge)
            bd.rounded_rectangle((0, 0, 559, 95), 48, outline=acc + (255,), width=4)
            bd.text((280, 48), "5 KEYS TO PASS  →", font=IF("ExtraBold", 40), fill=acc + (255,), anchor="mm")
            els.append(El(badge, M, 1380, 2.6, "rise"))
        elif s["kind"] == "point":
            num = gradient_text([s["num"]], big(380 if th["font"] == "anton" else 300), acc, hi)
            els.append(El(num, M - 30, 300, .15, "slam", .5, glow=th["glow"]))
            els.append(El(text_img([f"KEY {s['num']} OF 05"], IF("Bold", 34), acc + (255,)), M - 20, 250, .1, "left"))
            f = big(118 if th["font"] == "anton" else 92)
            t_im = text_img(wrap(s["title"].upper(), f, W - 2 * M), f, white + (255,), -int(f.size * .28) if th["font"] == "anton" else -10)
            ty = 300 + num.height - 20
            els.append(El(t_im, M - 20, ty, .5, "left", .6))
            bar = Image.new("RGBA", (220, 12), acc + (255,))
            els.append(El(bar, M, ty + t_im.height + 6, .8, "left"))
            body = IF("Medium", 52 if len(s["body"]) < 120 else 46)
            by = ty + t_im.height + 60
            for k, ln in enumerate(wrap(s["body"], body, W - 2 * M)):
                im = text_img([ln], body, soft + (255,)); els.append(El(im, M - 20, by, 1.1 + .28 * k, "rise", .6)); by += im.height - 22
        else:  # cta
            key = "CISA Success Bundle" if c.get("bundle") else c["url"].rsplit("/", 1)[-1].replace("www.auditcertdesk.com", "ia")
            l1, l2 = EXAM.get(key, EXAM["ia"])
            f1 = big(150 if th["font"] == "anton" else 110)
            y = 260
            for k, ln in enumerate(wrap(l1, f1, W - 2 * M)):
                im = gradient_text([ln], f1, (255, 255, 255), acc); els.append(El(im, M - 20, y, .3 + .3 * k, "slam", .55, glow=th["glow"])); y += int(f1.size * (1.08 if th["font"] == "anton" else 1.2))
            f2 = IF("Black", 60)
            im = text_img(wrap(l2, f2, W - 2 * M), f2, acc + (255,), 6); els.append(El(im, M - 20, y + 45, 1.4, "rise")); y += im.height + 75
            for k, it in enumerate(s["items"]):
                row = Image.new("RGBA", (W - 2 * M, 80), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
                rd.ellipse((0, 14, 52, 66), fill=acc + (255,))
                rd.text((26, 40), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36), fill=th["c1"] + (255,), anchor="mm")
                rd.text((80, 40), it, font=IF("SemiBold", 50), fill=white + (255,), anchor="lm")
                els.append(El(row, M, y, 2.2 + .3 * k, "left", .5)); y += 84
            btn = Image.new("RGBA", (W - 2 * M, 130), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
            bd.rounded_rectangle((0, 0, W - 2 * M - 1, 129), 65, fill=acc + (255,))
            bd.text(((W - 2 * M) // 2, 65), c["url"], font=IF("ExtraBold", 54), fill=th["c1"] + (255,), anchor="mm")
            els.append(El(btn, M, max(y + 30, 1380), 2.4 + .3 * len(s["items"]), "slam", .5))
        slides.append(els)
    return slides

def chrome(th, idx, n):
    """Persistent brand header + footer."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((M, 100), "Chidambaram Narayanan", font=IF("Bold", 38), fill=(255, 255, 255, 235))
    d.text((M, 148), "AUDIT COACH", font=IF("SemiBold", 26), fill=th["acc"] + (255,))
    d.text((W - M, 112), f"{idx}/{n}", font=IF("Medium", 32), fill=(255, 255, 255, 150), anchor="ra")
    return im

def footer(c, th):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((M - 20, 1640, W - M + 20, 1790), 30, fill=(0, 0, 0, 110), outline=th["acc"] + (90,), width=2)
    line = c.get("bundle") or "AuditCertDesk"
    d.text((W // 2, 1690), line, font=IF("Bold", 40), fill=th["acc"] + (255,), anchor="mm")
    d.text((W // 2, 1745), c["url"], font=IF("Medium", 34), fill=(225, 232, 242, 255), anchor="mm")
    return im

# ---------------------------------------------------------------- frame compositor
def render_frame(t, bg, slides, chromes, foot, th, n, total):
    i = min(int(t // SLIDE), n - 1); lt = t - i * SLIDE
    energy = min(1, t / total * 1.3)
    fr = bg.frame(t, energy).convert("RGBA")
    out_a = 1 - ease_out((lt - (SLIDE - .45)) / .45) if lt > SLIDE - .45 and i < n - 1 else 1
    for e in slides[i]: e.draw(fr, lt, out_a)
    fr.alpha_composite(chromes[i]); fr.alpha_composite(foot)
    a = np.asarray(fr.convert("RGB"), np.float32)
    # light sweep across text on entrance
    if .35 < lt < 1.6:
        p = (lt - .35) / 1.25; band = (np.arange(W)[None, :] + np.arange(H)[:, None] * .45) - (p * (W + H * .45) * 1.1 - 200)
        a += (np.exp(-(band / 90) ** 2) * 55)[..., None] * (np.array(th["glow"]) / 255)
    # flash on cut
    fl = max(0, 1 - lt / .35) if i > 0 else max(0, 1 - abs(lt - .6) / .3) * .6
    if fl > 0: a = a + (255 - a) * fl * .55
    if i == 0 and lt < .5: a *= lt / .5  # fade up from black
    if t > total - 1.2: a *= max(0, (total - t) / 1.2)
    # progress bar
    a[H - 12:, :int(W * t / total)] = th["acc"]
    return a.clip(0, 255).astype(np.uint8)

# ---------------------------------------------------------------- score
SR = 44100
PROGS = [[0, -4, 3, -2], [0, 3, -2, -4], [0, -4, -7, -2], [0, -5, -4, -2]]  # minor-epic progressions (semitones)
def saw_table():
    ph = np.linspace(0, 1, 4096, endpoint=False); return sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 24)) * .6
SAW = saw_table()
def osc(freq, n, detune=0.0, ph0=0.0):
    ph = (ph0 + np.cumsum(np.full(n, freq * (1 + detune) / SR))) % 1
    return SAW[(ph * 4096).astype(int)]
def lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def score(th, dur, n_slides, path, seed):
    rng = np.random.default_rng(seed); N = int(SR * dur); mix = np.zeros((N, 2))
    beat = 60 / th["bpm"]; bar = beat * 4; key = th["key"]; prog = PROGS[th["prog"]]
    def add(sig, t0, pan=0.0, g=1.0):
        k = int(t0 * SR); e = min(N, k + len(sig))
        if k >= N or e <= k: return
        s = sig[:e - k] * g; mix[k:e, 0] += s * (1 - pan) ** .5; mix[k:e, 1] += s * (1 + pan) ** .5
    t_end = dur - 2.5
    # energy curve: intro calm, builds every slide, peak on CTA
    def lvl(t): return min(1.0, .35 + .65 * t / (dur - SLIDE))
    # pads: two bars per chord
    t = 0.0; ci = 0
    while t < t_end:
        root = key + prog[ci % 4]; L = bar * 2; n = int(L * SR)
        env = np.minimum(1, np.arange(n) / (SR * .8)) * np.minimum(1, (n - np.arange(n)) / (SR * .5))
        chord = [root - 12, root, root + 3 + (0 if prog[ci % 4] in (0, -5) else 1), root + 7, root + 12]
        for m in chord:
            for dt, pan in ((-.004, -.6), (.0, 0), (.005, .6)):
                add(lp(osc(mtof(m), n, dt, rng.random()), 1400 + 2600 * lvl(t)) * env, t, pan, .05)
        # brass-ish swell on the 5th of each bar pair, later slides
        if t > SLIDE * 2:
            sw = lp(osc(mtof(root + 7 - 12), n, .002), 900) * np.sin(np.linspace(0, np.pi, n)) ** 2
            add(sw, t, 0, .09 * lvl(t))
        t += L; ci += 1
    # ostinato eighths from 3 s
    t = 3.0; i = 0
    while t < t_end:
        ci = int(t // (bar * 2)); root = key + prog[ci % 4]
        m = [root, root + 7, root + 12, root + 7][i % 4] - 12; n = int(beat / 2 * SR * 1.6)
        env = np.exp(-np.arange(n) / (SR * .12))
        add(lp(osc(mtof(m), n), 1800 + 1500 * lvl(t)) * env, t, -.3 if i % 2 else .3, .11 * lvl(t))
        t += beat / 2; i += 1
    # drums: taiko on 1 and 3 from slide 2, every beat from slide 5
    def taiko(g):
        n = int(SR * .7); tt = np.arange(n) / SR; f = 50 + 90 * np.exp(-tt * 30)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7)
        hit = lp(rng.normal(0, 1, n), 2500) * np.exp(-tt * 40) * .5
        return (body + hit) * g
    t = SLIDE * 1.0; b = 0
    while t < t_end:
        every = 1 if t > SLIDE * 4 else 2
        if b % every == 0: add(taiko(.55 * lvl(t) * (1.25 if b % 4 == 0 else .9)), t)
        if t > SLIDE * 3 and b % 2 == 1:  # off-beat snap
            n = int(SR * .15); add(lp(rng.normal(0, 1, n), 6000) * np.exp(-np.arange(n) / (SR * .03)), t, .2, .16 * lvl(t))
        t += beat; b += 1
    # transitions: riser before each cut, boom on the cut
    for s in range(1, n_slides):
        tc = s * SLIDE; rn = int(SR * 1.6); tt = np.linspace(0, 1, rn)
        nz = rng.normal(0, 1, rn); riser = (lp(nz, 900) * (1 - tt) + lp(nz, 7000) * tt) * tt ** 2.5
        add(riser, tc - 1.6, 0, .22)
        bn = int(SR * 2.5); tb = np.arange(bn) / SR
        boom = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-tb * 1.5) + 28) / SR) * np.exp(-tb * 1.6)
        add(boom, tc, 0, .7 if s < n_slides - 1 else 1.0)
    # opening hit with the title slam
    bn = int(SR * 3); tb = np.arange(bn) / SR
    add(np.sin(2 * np.pi * np.cumsum(55 * np.exp(-tb) + 25) / SR) * np.exp(-tb * 1.2), .6, 0, .8)
    # hero melody on the bells from slide 3, soaring on CTA
    mel = [0, 3, 7, 12, 10, 7, 3, 5, 7, 10, 12, 15, 14, 12, 10, 7]
    t = SLIDE * 2; i = 0
    while t < t_end:
        ci = int(t // (bar * 2)); m = key + 24 + prog[ci % 4] * 0 + mel[i % len(mel)]
        n = int(SR * beat * 2); tt = np.arange(n) / SR; f = mtof(m)
        bell = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2.01 * f * tt) + .2 * np.sin(2 * np.pi * 3.99 * f * tt)) * np.exp(-tt * 2.5)
        add(bell, t, .25 if i % 2 else -.25, .07 * lvl(t))
        t += beat; i += 1
    # final chord swell
    tf = (n_slides - 1) * SLIDE + 2; L = dur - tf; n = int(L * SR)
    env = np.minimum(1, np.arange(n) / (SR * 1.5)) * np.minimum(1, (n - np.arange(n)) / (SR * 2.5))
    for m in (key - 12, key, key + 7, key + 12, key + 15, key + 19):
        for dt, pan in ((-.006, -.7), (.006, .7)):
            add(lp(osc(mtof(m), n, dt), 3000) * env, tf, pan, .06)
    # hall reverb
    irn = int(SR * 2.8); ir = rng.normal(0, 1, (irn, 2)) * np.exp(-np.arange(irn) / (SR * .7))[:, None]
    ir[:, 0] = lp(ir[:, 0], 5000); ir[:, 1] = lp(ir[:, 1], 5000)
    wet = np.c_[fftconvolve(mix[:, 0], ir[:, 0])[:N], fftconvolve(mix[:, 1], ir[:, 1])[:N]]
    out = mix + wet / np.abs(wet).max() * np.abs(mix).max() * .45
    out = np.tanh(out / np.abs(out).max() * 1.6) / np.tanh(1.6) * .89
    fi = SR // 2; out[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = SR * 2; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- main
def main():
    src, dst = sys.argv[1], sys.argv[2]
    c = json.load(open(src)); th = THEMES[c["slug"]]; seed = sum(map(ord, c["slug"]))
    n = len(c["slides"]); total = n * SLIDE
    bg = BG(th, seed); slides = build_slides(c, th)
    chromes = [chrome(th, i + 1, n) for i in range(n)]; foot = footer(c, th)
    if "--still" in sys.argv:
        for ts in map(float, sys.argv[sys.argv.index("--still") + 1].split(",")):
            Image.fromarray(render_frame(ts, bg, slides, chromes, foot, th, n, total)).save(f"{dst}-{ts:05.1f}.png")
        return
    wav = dst + ".wav"; score(th, total, n, wav, seed)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        p.stdin.write(render_frame(f / FPS, bg, slides, chromes, foot, th, n, total).tobytes())
    p.stdin.close(); p.wait()
    import os; os.remove(wav); print("wrote", dst)

if __name__ == "__main__": main()
