import math, sys, subprocess, numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
F_MED = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
F_SERIF = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"

PAPER = (0.949, 0.922, 0.866)
INK = (0.106, 0.106, 0.106)
YEL = (1.0, 0.823, 0.247)
RED = (0.894, 0.341, 0.18)
BLUE = (0.18, 0.525, 0.671)
GREEN = (0.231, 0.647, 0.361)
GREY = (0.55, 0.53, 0.5)

def hexrgb(c): return tuple(int(v * 255) for v in c)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def lerpc(c1, c2, t): return tuple(lerp(a, b, t) for a, b in zip(c1, c2))

# ---------- text (Pillow -> cairo surface, cached) ----------
_cache = {}
def text_surf(txt, font, size, color=INK, maxw=None, lh=1.15, align="left", serif_w=None):
    key = (txt, font, size, color, maxw, lh, align, serif_w)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(font, size)
    if serif_w:
        try: f.set_variation_by_name(serif_w)
        except Exception: pass
    lines = []
    for para in txt.split("\n"):
        if maxw is None:
            lines.append(para); continue
        cur = ""
        for w in para.split(" "):
            test = (cur + " " + w).strip()
            if f.getlength(test) <= maxw or not cur: cur = test
            else: lines.append(cur); cur = w
        lines.append(cur)
    asc, desc = f.getmetrics()
    lh_px = int(size * lh)
    tw = int(max(f.getlength(l) for l in lines)) + 8
    th = lh_px * (len(lines) - 1) + asc + desc + 8
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = f.getlength(l)
        x = 4 if align == "left" else (tw - lw) / 2 if align == "center" else tw - lw - 4
        d.text((x, 4 + i * lh_px), l, font=f, fill=hexrgb(color) + (255,))
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3:4] / 255.0
    bgra = np.empty((th, tw, 4), np.uint8)
    bgra[..., 0] = (a[..., 2] * al[..., 0]).astype(np.uint8)
    bgra[..., 1] = (a[..., 1] * al[..., 0]).astype(np.uint8)
    bgra[..., 2] = (a[..., 0] * al[..., 0]).astype(np.uint8)
    bgra[..., 3] = a[..., 3].astype(np.uint8)
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, tw)
    buf = np.zeros((th, stride // 4, 4), np.uint8); buf[:, :tw] = bgra
    s = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, tw, th, stride)
    _cache[key] = s
    return s

def draw_text(cr, s, x, y, alpha=1.0, anchor="tl", scale=1.0):
    w, h = s.get_width(), s.get_height()
    ox = {"l": 0, "c": w / 2, "r": w}[anchor[1]]
    oy = {"t": 0, "m": h / 2, "b": h}[anchor[0]]
    cr.save(); cr.translate(x, y); cr.scale(scale, scale); cr.translate(-ox, -oy)
    cr.set_source_surface(s, 0, 0); cr.paint_with_alpha(alpha); cr.restore()
    return w * scale, h * scale

def highlight(cr, x, y, w, h, p, color=YEL, alpha=1.0):
    if p <= 0: return
    cr.save(); cr.set_source_rgba(*color, 0.9 * alpha)
    # slightly skewed marker stroke
    ww = w * ease(p)
    cr.move_to(x - 6, y + 4); cr.line_to(x - 6 + ww + 12, y); cr.line_to(x - 6 + ww + 12, y + h - 2); cr.line_to(x - 6, y + h + 2)
    cr.close_path(); cr.fill(); cr.restore()

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()

def chip(cr, txt, x, y, bg, fg=(1, 1, 1), size=40, alpha=1.0, scale=1.0, font=F_BLACK):
    s = text_surf(txt, font, size, fg)
    w, h = s.get_width() + 44, s.get_height() + 18
    cr.save(); cr.translate(x, y); cr.scale(scale, scale)
    cr.push_group()
    rrect(cr, 0, 0, w, h, 14); cr.set_source_rgb(*bg); cr.fill()
    cr.set_source_surface(s, 22, 9); cr.paint()
    cr.pop_group_to_source(); cr.paint_with_alpha(alpha); cr.restore()
    return w, h

def arrow(cr, x1, y1, x2, y2, color, width=10, head=28, alpha=1.0):
    ang = math.atan2(y2 - y1, x2 - x1)
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    bx, by = x2 - head * 0.7 * math.cos(ang), y2 - head * 0.7 * math.sin(ang)
    cr.move_to(x1, y1); cr.line_to(bx, by); cr.stroke()
    cr.move_to(x2, y2)
    cr.line_to(x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45))
    cr.line_to(x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))
    cr.close_path(); cr.fill(); cr.restore()

def wavy_arrow(cr, x, y1, y2, color, phase, alpha=1.0, amp=10, width=8):
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    n = 30
    for i in range(n + 1):
        yy = lerp(y1, y2 - 18, i / n); xx = x + amp * math.sin(i / n * 4 * math.pi + phase)
        (cr.move_to if i == 0 else cr.line_to)(xx, yy)
    cr.stroke()
    cr.move_to(x, y2); cr.line_to(x - 16, y2 - 24); cr.line_to(x + 16, y2 - 24); cr.close_path(); cr.fill()
    cr.restore()

def sun(cr, x, y, r, t, alpha=1.0):
    cr.save(); cr.set_source_rgba(*YEL, alpha)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(10):
        a = i / 10 * 2 * math.pi + t * 0.6
        cr.move_to(x + (r + 18) * math.cos(a), y + (r + 18) * math.sin(a))
        cr.line_to(x + (r + 46) * math.cos(a), y + (r + 46) * math.sin(a))
    cr.stroke(); cr.restore()

# ---------- background ----------
def make_bg():
    rng = np.random.default_rng(3)
    small = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    big = np.asarray(Image.fromarray(((small * 18) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) - 128
    fine = rng.normal(0, 5, (H, W)).astype(np.float32)
    base = np.array(hexrgb(PAPER), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    img = (base[None, None, :] + (big * 0.35 + fine)[..., None]) * vig[..., None]
    img = img.clip(0, 255).astype(np.uint8)
    bgra = np.dstack([img[..., 2], img[..., 1], img[..., 0], np.full((H, W), 255, np.uint8)])
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, W)
    s = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, W, H, stride)
    return s
BG = make_bg()

# ---------- common header ----------
def brand(cr, t, total):
    draw_text(cr, text_surf("A3 STUDIO", F_BLACK, 34, INK), 80, 120, alpha=0.85)
    draw_text(cr, text_surf("Thiết kế & thi công nhà ở", F_MED, 28, GREY), 80, 162, alpha=0.9)
    # progress bar
    cr.set_source_rgba(*INK, 0.12); rrect(cr, 80, 90, W - 160, 8, 4); cr.fill()
    cr.set_source_rgb(*RED); rrect(cr, 80, 90, max(8, (W - 160) * t / total), 8, 4); cr.fill()

def lesson_header(cr, lt, num, title, sub, label=None):
    """Tiêu đề mỗi ý: chip đỏ (mặc định "LỖI n/3", đổi bằng label=...), tiêu đề đen lớn, dòng phụ chữ serif."""
    p = ease(lt / 0.5)
    chip(cr, label or f"LỖI {num}/3", 80, 250 - 30 * (1 - p), RED, size=42, alpha=p)
    s = text_surf(title, F_BLACK, 78, INK, maxw=920, lh=1.08)
    p2 = ease((lt - 0.2) / 0.5)
    draw_text(cr, s, 80, 345 + 40 * (1 - p2), alpha=p2)
    s2 = text_surf(sub, F_SERIF, 44, INK, maxw=900, lh=1.3, serif_w=b"Medium")
    p3 = ease((lt - 0.6) / 0.5)
    draw_text(cr, s2, 80, 360 + s.get_height() + 20, alpha=p3 * 0.85)

def fix_chip(cr, lt, start, txt, y=1560):
    if lt < start: return
    p = max(0.02, back((lt - start) / 0.45))
    s = text_surf(txt, F_BOLD, 44, (1, 1, 1), maxw=860, lh=1.2)
    w, h = s.get_width() + 110, s.get_height() + 36
    x = (W - w) / 2
    cr.save(); cr.translate(W / 2, y + h / 2); cr.scale(p, p); cr.translate(-W / 2, -(y + h / 2))
    rrect(cr, x, y, w, h, 22); cr.set_source_rgb(*GREEN); cr.fill()
    # check mark
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cx, cy = x + 52, y + h / 2
    cr.move_to(cx - 18, cy); cr.line_to(cx - 4, cy + 14); cr.line_to(cx + 20, cy - 14); cr.stroke()
    cr.set_source_surface(s, x + 88, y + 18); cr.paint(); cr.restore()


XF = 0.3

def make_render(SCENES, cta=True):
    TOTAL = sum(d for _, d in SCENES)
    def render_frame(t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        cr = cairo.Context(surf)
        cr.set_source_surface(BG, 0, 0); cr.paint()
        start = 0
        for i, (fn, d) in enumerate(SCENES):
            if start <= t < start + d or (i == len(SCENES) - 1 and t >= start):
                lt = t - start
                a = 1.0
                if i > 0: a = min(a, ease(lt / XF))
                if i < len(SCENES) - 1: a = min(a, 1 - ease_io((lt - (d - XF)) / XF))
                cr.push_group(); fn(cr, lt, d); cr.pop_group_to_source(); cr.paint_with_alpha(a)
                break
            start += d
        brand(cr, t, TOTAL)
        return surf
    return render_frame, TOTAL


# ---------- giọng đọc tiếng Việt (espeak-ng, offline) ----------
_ESPEAK = None
def _espeak():
    global _ESPEAK
    if _ESPEAK is None:
        import ctypes, espeakng_loader as L  # pip install --break-system-packages espeakng-loader
        lib = ctypes.CDLL(L.get_library_path())
        sr = lib.espeak_Initialize(1, 0, L.get_data_path().encode(), 0)
        buf = []
        CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
        def _cb(w, n, ev):
            if w and n > 0: buf.append(np.ctypeslib.as_array(w, (n,)).copy())
            return 0
        cb = CB(_cb); lib.espeak_SetSynthCallback(cb)
        lib.espeak_SetVoiceByName(b"vi")
        _ESPEAK = (lib, sr, buf, cb)
    return _ESPEAK

def tts(text, rate=165, pitch=45, sr_out=44100):
    """Đọc câu tiếng Việt -> mảng float [-1, 1] ở sr_out."""
    lib, sr, buf, _ = _espeak()
    buf.clear()
    lib.espeak_SetParameter(1, int(rate), 0); lib.espeak_SetParameter(3, int(pitch), 0)
    t = text.encode()
    lib.espeak_Synth(t, len(t) + 1, 0, 0, 0, 1 | 0x1000, None, None)
    lib.espeak_Synchronize()
    a = np.concatenate(buf).astype(np.float64) / 32768 if buf else np.zeros(1)
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 200): nz[-1] + 800]
    n = int(len(a) * sr_out / sr)
    return np.interp(np.arange(n) * sr / sr_out, np.arange(len(a)), a)

NATURAL_VOICE = "vi-VN-HoaiMyNeural"   # giọng nữ Microsoft; giọng nam: "vi-VN-NamMinhNeural"
_NATURAL_OK = None

def tts_natural(text, rate_pct=0, sr_out=44100):
    """Giọng tự nhiên (edge-tts, cần mạng tới speech.platform.bing.com). Lỗi -> raise."""
    import asyncio, os, ssl, tempfile, edge_tts, edge_tts.communicate as ec  # pip install edge-tts
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca): ec.SSL_CTX = ssl.create_default_context(cafile=ca)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, "v.mp3")
        c = edge_tts.Communicate(text, NATURAL_VOICE, rate=f"{rate_pct:+d}%", proxy=proxy)
        asyncio.run(asyncio.wait_for(c.save(mp3), 30))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(sr_out), "-"],
                             capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    if len(a) < sr_out * 0.2: raise RuntimeError("empty audio")
    nz = np.nonzero(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 400): nz[-1] + 1600]

def tts_fit(text, maxdur, sr_out=44100):
    """Đọc vừa khung maxdur giây. Ưu tiên giọng tự nhiên; không kết nối được thì dùng espeak."""
    global _NATURAL_OK
    if _NATURAL_OK is not False:
        try:
            for pct in (5, 15, 25, 35, 45):
                v = tts_natural(text, pct, sr_out)
                if len(v) / sr_out <= maxdur: break
            _NATURAL_OK = True
            if len(v) / sr_out > maxdur:
                print(f"! VO dài hơn {maxdur:.1f}s: {text}", file=sys.stderr); v = v[:int(maxdur * sr_out)]
            return v
        except Exception as e:
            _NATURAL_OK = False
            print(f"! Không dùng được giọng tự nhiên ({type(e).__name__}) -> dùng giọng máy espeak", file=sys.stderr)
    for rate in (165, 180, 195, 210, 230, 250):
        v = tts(text, rate, sr_out=sr_out)
        if len(v) / sr_out <= maxdur: return v
    print(f"! VO dài hơn {maxdur:.1f}s: {text}", file=sys.stderr)
    return v[:int(maxdur * sr_out)]

def make_audio(SCENES, path, pops=(), vo=()):
    import wave
    SR = 44100; T = sum(d for _, d in SCENES); n = int(SR * T); t = np.arange(n) / SR
    out = np.zeros(n)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    nch = max(4, int(round(T / 4.5))); dur = T / nch
    for k in range(nch):
        c = chords[k % 4]; s0 = int(k * dur * SR); s1 = min(n, int((k + 1) * dur * SR) + SR)
        tt = t[s0:s1] - k * dur
        env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - dur) * 2.5)
        for m in c + [c[0] - 12]:
            f = note(m); out[s0:s1] += env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt) * np.exp(-tt)) * 0.06
    for b in np.arange(0.5, T - 1, 0.5):
        s0 = int(b * SR); L = int(0.18 * SR); tt = np.arange(L) / SR
        f = 60 + 60 * np.exp(-tt * 30); ph = 2 * np.pi * np.cumsum(f) / SR
        out[s0:s0 + L] += np.sin(ph) * np.exp(-tt * 18) * 0.18
    rng = np.random.default_rng(1)
    starts = np.cumsum([0] + [d for _, d in SCENES])[1:-1]
    for a in starts:
        s0 = int((a - 0.25) * SR); L = int(0.45 * SR); x = np.convolve(rng.normal(0, 1, L), np.ones(40) / 40, 'same')
        out[s0:s0 + L] += x * np.sin(np.pi * np.arange(L) / L) ** 2 * 0.36
    for a, f in pops:
        s0 = int(a * SR); L = int(0.12 * SR); tt = np.arange(L) / SR
        out[s0:s0 + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 35) * 0.18
    out = out / np.max(np.abs(out)) * 0.6
    if vo:
        # VO = [(bắt đầu_giây, "câu đọc", độ_dài_tối_đa_giây?), ...]; nhạc nền tự hạ khi có giọng
        voice = np.zeros(n); duck = np.ones(n)
        for item in vo:
            st, txt = item[0], item[1]
            mx = item[2] if len(item) > 2 else T - st - 0.2
            v = tts_fit(txt, mx, SR)
            s0 = int(st * SR); s1 = min(n, s0 + len(v))
            voice[s0:s1] += v[:s1 - s0]
            duck[max(0, s0 - int(0.15 * SR)):min(n, s1 + int(0.3 * SR))] = 0.35
        k = int(0.12 * SR); duck = np.convolve(duck, np.ones(k) / k, 'same')
        pk = np.max(np.abs(voice)) or 1
        out = out * duck + voice / pk * 0.9
        out = out / max(1.0, np.max(np.abs(out)))
    fade = int(1.2 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()

def run(SCENES, pops=(), argv=None, vo=()):
    """CLI: python reels/rNN.py stills 1.0 5.2 ...  |  python reels/rNN.py video OUT.mp4"""
    import os
    argv = argv or sys.argv
    render_frame, TOTAL = make_render(SCENES)
    mode = argv[1]
    if mode == "voice":  # nghe thử riêng giọng đọc + nhạc: python reels/rNN.py voice out.wav
        make_audio(SCENES, argv[2], pops, vo); return
    if mode == "stills":
        for ts in argv[2:]:
            render_frame(float(ts)).write_to_png(f"still_{ts}.png")
        return
    out = argv[2]; tmpv = out + ".v.mp4"; tmpa = out + ".a.wav"; tmpo = out + ".tmp.mp4"
    n = int(round(TOTAL * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    for k in range(n):
        s = render_frame(k / FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit("video encode failed")
    make_audio(SCENES, tmpa, pops, vo)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", tmpo])
    if r.returncode != 0: sys.exit("mux failed")
    os.replace(tmpo, out); os.remove(tmpv); os.remove(tmpa)
    print(f"OK {out} {TOTAL:.1f}s")


def make_outro(top="Nhà bạn dính", big="mấy lỗi?", sub="Comment số lỗi bên dưới"):
    """Cảnh kết chung: câu hỏi tương tác + thẻ A3 STUDIO. Dùng: (make_outro("...", "...", "..."), 2.5)"""
    def scene(cr, lt, d):
        lt = lt * 1.6
        p = ease(lt / 0.45)
        s1 = text_surf(top, F_BLACK, 104, INK, maxw=920)
        s2 = text_surf(big, F_BLACK, 150, RED, maxw=920, lh=1.0)
        draw_text(cr, s1, 80, 560 + 40 * (1 - p), alpha=p)
        p2 = back((lt - 0.4) / 0.45)
        y2 = 560 + s1.get_height() + 10
        if lt > 0.4:
            draw_text(cr, s2, 80 + s2.get_width() / 2, y2 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
        s3 = text_surf(sub, F_SERIF, 54, INK, maxw=920, serif_w=b"Medium")
        p3 = ease((lt - 1.0) / 0.4); draw_text(cr, s3, 80, y2 + s2.get_height() + 30, alpha=p3)
        p4 = ease((lt - 1.6) / 0.5)
        if p4 > 0:
            y = 1180 + 60 * (1 - p4)
            cr.save(); cr.push_group()
            rrect(cr, 80, y, W - 160, 300, 28); cr.set_source_rgb(*INK); cr.fill()
            draw_text(cr, text_surf("A3 STUDIO", F_BLACK, 72, YEL), 130, y + 50)
            draw_text(cr, text_surf("Thiết kế & thi công nhà ở", F_SEMI, 46, (1, 1, 1)), 130, y + 140)
            draw_text(cr, text_surf("Inbox để được tư vấn", F_MED, 38, (0.8, 0.8, 0.8)), 130, y + 210)
            cr.pop_group_to_source(); cr.paint_with_alpha(p4); cr.restore()
    return scene
