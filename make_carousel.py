#!/usr/bin/env python3
"""CISA carousel video template.
Usage: python3 make_carousel.py content/<post>.json out/<post>.mp4 [--frames]
Renders 1080x1920 vertical (Reels / Shorts), 10 s per slide, soft piano bed.
"""
import json, os, subprocess, sys, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECS, FADE = 1080, 1920, 30, 10.0, 0.6
NAVY, NAVY2, WHITE, RED, GOLD, MUTED = (15, 35, 64), (24, 52, 92), (255, 255, 255), (230, 57, 70), (242, 183, 5), (170, 186, 210)
FD = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FD + f"Inter-{w}.otf", s)

def wrap(d, text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            t = (line + " " + word).strip()
            if d.textlength(t, font=font) <= maxw: line = t
            else: out.append(line); line = word
        out.append(line)
    return out

def draw_lines(d, lines, font, x, y, gap, fill, red_words=()):
    for ln in lines:
        cx = x
        for i, word in enumerate(ln.split(" ")):
            w = word + (" " if i < len(ln.split(" ")) - 1 else "")
            col = RED if word.strip(".,:?").upper() in red_words or word.strip(".,:?") == "RED" else fill
            d.text((cx, y), w, font=font, fill=col); cx += d.textlength(w, font=font)
        y += font.size + gap
    return y

QUAL = {"FIRST", "MOST", "BEST", "PRIMARY", "NEXT", "GREATEST"}

def slide(s, idx, total, site):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    # soft diagonal glow
    for r in range(900, 0, -30):
        a = int(18 * (1 - r / 900))
        d.ellipse((W - r, -r // 2, W + r, r * 1.5 // 1), fill=tuple(min(255, c + a) for c in NAVY))
    M = 90
    d.text((M, 118), "Chidambaram Narayanan", font=F("Bold", 40), fill=WHITE)
    d.text((M, 170), "AUDIT COACH", font=F("SemiBold", 28), fill=GOLD)
    d.text((W - M, 130), f"{idx}/{total}", font=F("Medium", 34), fill=MUTED, anchor="ra")
    d.rectangle((M, 228, W - M, 232), fill=NAVY2)
    if s["kind"] == "cover":
        d.text((M, 520), s["kicker"], font=F("Bold", 40), fill=RED)
        y = draw_lines(d, wrap(d, s["title"], F("ExtraBold", 112), W - 2 * M), F("ExtraBold", 112), M, 600, 10, WHITE)
        draw_lines(d, wrap(d, s["body"], F("Regular", 54), W - 2 * M), F("Regular", 54), M, y + 50, 18, MUTED, QUAL)
        d.text((M, 1400), "5 tips in 60 seconds  →", font=F("SemiBold", 44), fill=GOLD)
    elif s["kind"] == "point":
        d.text((M, 360), s["num"], font=F("ExtraBold", 200), fill=RED)
        y = draw_lines(d, wrap(d, s["title"], F("Bold", 84), W - 2 * M), F("Bold", 84), M, 620, 12, WHITE)
        body = F("Regular", 50) if len(s["body"]) < 140 else F("Regular", 44)
        draw_lines(d, wrap(d, s["body"], body, W - 2 * M), body, M, y + 50, 22, (225, 232, 242), QUAL)
    else:  # cta
        y = draw_lines(d, wrap(d, s["title"], F("ExtraBold", 104), W - 2 * M), F("ExtraBold", 104), M, 400, 10, WHITE) + 40
        for it in s["items"]:
            d.text((M, y), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50), fill=RED)
            d.text((M + 80, y), it, font=F("SemiBold", 54), fill=WHITE); y += 92
        d.rounded_rectangle((M, y + 40, W - M, y + 170), 65, fill=GOLD)
        d.text((W // 2, y + 105), URL, font=F("Bold", 56), fill=NAVY, anchor="mm")
    # footer throwback, every slide
    d.rounded_rectangle((M - 20, 1560, W - M + 20, 1790), 36, fill=NAVY2)
    f1, f2 = s.get("foot", ["First-attempt success starts here", "CISA Success Bundle"])
    d.text((W // 2, 1622), f1, font=F("SemiBold", 40), fill=WHITE, anchor="mm")
    line = f2 if (f2 == BUNDLE or not BUNDLE) else f2 + "  ·  " + BUNDLE
    sz = 44
    while d.textlength(line, font=F("Bold", sz)) > W - 2 * M and sz > 30: sz -= 2
    d.text((W // 2, 1686), line, font=F("Bold", sz), fill=GOLD, anchor="mm")
    d.text((W // 2, 1748), URL, font=F("Medium", 36), fill=MUTED, anchor="mm")
    # progress bar
    d.rectangle((0, H - 14, int(W * idx / total), H), fill=RED)
    return im

def music(path, dur):
    sr = 44100; t_total = int(sr * dur); out = np.zeros(t_total)
    # gentle I-vi-IV-V in C, arpeggiated, 72 bpm
    chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
    beat = 60 / 72 / 2
    def note(m, length):
        f = 440 * 2 ** ((m - 69) / 12); n = int(sr * length); t = np.arange(n) / sr
        env = np.exp(-t * 2.2) * np.minimum(1, t * 200)
        return env * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t))
    pos, i = 0.0, 0
    pattern = [0, 1, 2, 3, 2, 1, 2, 1]
    while pos < dur:
        ch = chords[(i // 8) % 4]; k = int(pos * sr)
        if i % 8 == 0:
            b = note(ch[0] - 12, 3.5) * .5; out[k:k + len(b)] += b[:t_total - k]
        n = note(ch[pattern[i % 8]], 2.5) * .3; out[k:k + len(n)] += n[:t_total - k]
        pos += beat; i += 1
    # simple room reverb
    for dl, g in [(0.083, .3), (0.131, .22), (0.197, .15)]:
        s = int(dl * sr); out[s:] += out[:-s] * g
    fade = int(sr * 3); out[-fade:] *= np.linspace(1, 0, fade); out[:sr] *= np.linspace(0, 1, sr)
    out = out / np.abs(out).max() * 0.5
    pcm = (np.repeat(out[:, None], 2, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

def run(cmd): subprocess.run(cmd, check=True, capture_output=True)

BUNDLE, URL = "CISA Success Bundle", "www.auditcertdesk.com"
def main():
    global BUNDLE, URL
    src, dst = sys.argv[1], sys.argv[2]; frames_only = "--frames" in sys.argv
    c = json.load(open(src)); BUNDLE = c.get("bundle", BUNDLE); URL = c.get("url", URL); site = c.get("source_url", "auditcertdesk.com")
    work = os.path.join(os.path.dirname(dst) or ".", "_work_" + c["slug"]); os.makedirs(work, exist_ok=True)
    n = len(c["slides"]); parts = []
    for i, s in enumerate(c["slides"], 1):
        png = f"{work}/s{i}.png"; slide(s, i, n, site).save(png)
        if frames_only: continue
        mp4, tmp = f"{work}/s{i}.mp4", f"{work}/s{i}.tmp.mp4"
        vf = f"format=yuv420p,loop=-1:1,trim=duration={SECS},fade=t=in:st=0:d={FADE},fade=t=out:st={SECS-FADE}:d={FADE}"
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", png, "-vf", vf, "-c:v", "libx264", "-crf", "18",
             "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]); os.replace(tmp, mp4); parts.append(mp4)
    if frames_only: return
    lst = f"{work}/list.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    silent, wav = f"{work}/silent.mp4", f"{work}/music.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    import music_styles as ms
    ms.render(c.get("music", "soft_guitar_d"), wav, n * SECS)
    run(["ffmpeg", "-y", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "160k", "-shortest", "-movflags", "+faststart", dst])
    print("wrote", dst)

if __name__ == "__main__": main()
