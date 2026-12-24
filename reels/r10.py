"""Reel 10 - WC khô – ướt: vì sao phải tách?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WATER = (0.42, 0.70, 0.86)
GLASS = (0.55, 0.78, 0.9)
TILE = (0.90, 0.87, 0.81)
STEAM = (0.62, 0.62, 0.62)

import random
_rng = random.Random(10)
PUDDLES = [(_rng.random(), _rng.random(), 0.6 + 0.6 * _rng.random()) for _ in range(26)]
STEAMS = [(_rng.random(), _rng.random(), _rng.random()) for _ in range(22)]

# ---------- helpers ----------
def tiles(cr, x, y, w, h, step=80, alpha=1.0):
    cr.save(); cr.set_source_rgba(*TILE, alpha); cr.rectangle(x, y, w, h); cr.fill()
    cr.set_source_rgba(*INK, 0.10 * alpha); cr.set_line_width(3)
    k = x + step
    while k < x + w: cr.move_to(k, y); cr.line_to(k, y + h); k += step
    k = y + step
    while k < y + h: cr.move_to(x, k); cr.line_to(x + w, k); k += step
    cr.stroke(); cr.restore()

def puddle(cr, x, y, r, alpha=1.0, flat=1.0):
    if r <= 1 or alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(1.0, flat)
    cr.set_source_rgba(*WATER, 0.75 * alpha)
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    cr.arc(r * 0.6, r * 0.25, r * 0.6, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.55 * alpha); cr.arc(-r * 0.35, -r * 0.3, r * 0.22, 0, 2 * math.pi); cr.fill()
    cr.restore()

def drop(cr, x, y, s=1.0, alpha=1.0, color=WATER):
    cr.save(); cr.set_source_rgba(*color, alpha); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, -22); cr.curve_to(10, -6, 14, 2, 14, 8); cr.arc(0, 8, 14, 0, math.pi); cr.curve_to(-14, 2, -10, -6, 0, -22)
    cr.fill(); cr.restore()

def shower_head(cr, x, y, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha)
    cr.arc(x, y, 30, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*PAPER, alpha)
    for i in range(6):
        a = i * math.pi / 3
        cr.arc(x + 15 * math.cos(a), y + 15 * math.sin(a), 4, 0, 2 * math.pi); cr.fill()
    cr.restore()

def toilet(cr, x, y, S=1.0, alpha=1.0):
    """Bồn cầu nhìn từ trên, két nước sát tường trên (y)."""
    cr.save(); cr.set_source_rgba(1, 1, 1, alpha)
    rrect(cr, x - 90 * S, y, 180 * S, 60 * S, 12); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(7); cr.stroke()
    cr.save(); cr.translate(x, y + 60 * S + 90 * S); cr.scale(70 * S, 95 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, alpha); cr.fill_preserve(); cr.set_source_rgba(*INK, alpha); cr.stroke()
    cr.save(); cr.translate(x, y + 60 * S + 100 * S); cr.scale(42 * S, 60 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.restore()

def lavabo(cr, x, y, S=1.0, alpha=1.0):
    """Lavabo nhìn từ trên, sát tường trái (x)."""
    cr.save(); cr.set_source_rgba(1, 1, 1, alpha)
    rrect(cr, x, y - 110 * S, 120 * S, 220 * S, 16); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(7); cr.stroke()
    cr.save(); cr.translate(x + 66 * S, y); cr.scale(36 * S, 70 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.arc(x + 18 * S, y, 8 * S, 0, 2 * math.pi); cr.fill()
    cr.restore()

def bad_x(cr, x, y, r, alpha=1.0):
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def fan(cr, x, y, r, ang, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(7)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    for i in range(4):
        a = ang + i * math.pi / 2
        cr.save(); cr.translate(x, y); cr.rotate(a)
        cr.move_to(0, 0); cr.curve_to(r * 0.3, -r * 0.35, r * 0.8, -r * 0.25, r * 0.8, 0); cr.curve_to(r * 0.5, r * 0.12, r * 0.2, r * 0.1, 0, 0)
        cr.fill(); cr.restore()
    cr.arc(x, y, r * 0.14, 0, 2 * math.pi); cr.fill()
    cr.restore()

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Sàn WC", F_BLACK, 150, INK)
    s2 = text_surf("lúc nào cũng ướt?", F_BLACK, 100, INK)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 260 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.5) / 0.45)
    if lt > 0.5:
        highlight(cr, 80, 470, s2.get_width() - 8, 100, ease((lt - 0.9) / 0.4), color=(0.62, 0.82, 0.95))
        draw_text(cr, s2, 80 + s2.get_width() / 2, 450 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
    # sàn gạch nhìn từ trên: nước lan khắp sàn
    x0, y0, w, h = 140, 720, 800, 700
    pa = ease(lt / 0.5)
    tiles(cr, x0, y0, w, h, alpha=pa)
    spread = ease_io((lt - 0.3) / 2.0)
    sx, sy = x0 + w - 120, y0 + 120
    for (u, v, s) in PUDDLES:
        px, py = x0 + 40 + u * (w - 80), y0 + 40 + v * (h - 80)
        dd = math.dist((px, py), (sx, sy)) / 1000
        g = clamp((spread - dd) / 0.25)
        puddle(cr, px, py, 46 * s * g, alpha=pa)
    # giọt nước rơi + gợn sóng
    for i in range(5):
        ph = (lt * 0.9 + i / 5) % 1
        px = x0 + 140 + (i * 157) % (w - 220); py = y0 + 160 + (i * 233) % (h - 260)
        if ph < 0.5:
            drop(cr, px, lerp(py - 200, py, ph / 0.5), s=1.2, alpha=pa)
        else:
            q = (ph - 0.5) / 0.5
            cr.set_source_rgba(*BLUE, (1 - q) * pa); cr.set_line_width(5)
            cr.save(); cr.translate(px, py); cr.scale(1, 0.5); cr.arc(0, 0, 20 + 60 * q, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(16); cr.rectangle(x0, y0, w, h); cr.stroke()
    shower_head(cr, sx, sy, alpha=pa)
    if lt > 1.6:
        q = ease((lt - 1.6) / 0.4)
        s3 = text_surf("Vì sao phải tách khô – ướt?", F_SERIF, 54, INK, serif_w=b"Bold")
        draw_text(cr, s3, 80, 600 + 30 * (1 - q), alpha=q)

def scene_split(cr, lt, d):
    lesson_header(cr, lt, 1, "Tách vùng tắm", "Bằng vách kính hoặc gờ chắn.", label="1/3")
    x0, y0, w, h = 140, 640, 800, 760
    zx = x0 + 500  # mép vùng tắm
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.8)
    tiles(cr, x0, y0, w, h, alpha=pa)
    # vùng khô / ướt tô màu sau khi tách
    if fix > 0:
        cr.set_source_rgba(*BLUE, 0.13 * fix); cr.rectangle(zx, y0, x0 + w - zx, h); cr.fill()
        cr.set_source_rgba(*GREEN, 0.10 * fix); cr.rectangle(x0, y0, zx - x0, h); cr.fill()
    # nước
    spread = ease_io((lt - 0.3) / 1.4)
    sx, sy = x0 + w - 150, y0 + 200
    for (u, v, s) in PUDDLES:
        px, py = x0 + 40 + u * (w - 80), y0 + 40 + v * (h - 80)
        dd = math.dist((px, py), (sx, sy)) / 1000
        g = clamp((spread - dd) / 0.25)
        a = pa if px > zx + 20 else pa * (1 - fix)
        puddle(cr, px, py, 40 * s * g, alpha=a)
    # tia nước
    for i in range(8):
        ph = (lt * 1.4 + i / 8) % 1
        ang = -0.4 + i * 0.32 + math.pi / 2
        rr = 30 + 170 * ph
        drop(cr, sx + rr * math.cos(ang) * 0.8, sy + rr * math.sin(ang), s=0.7, alpha=pa * (1 - ph))
    # thiết bị vùng khô
    toilet(cr, x0 + 170, y0 + 8, S=1.0, alpha=pa)
    lavabo(cr, x0 + 8, y0 + 560, S=1.0, alpha=pa)
    cr.set_source_rgba(*INK, pa); cr.set_line_width(16); cr.rectangle(x0, y0, w, h); cr.stroke()
    shower_head(cr, sx, sy, alpha=pa)
    # cảnh báo trước khi tách
    if 0.9 < lt < 2.3:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        bad_x(cr, x0 + 260, y0 + 460, 34, alpha=q)
        draw_text(cr, text_surf("Nước tràn sang vùng khô", F_BLACK, 48, RED), W / 2, y0 + h + 30, anchor="tc", alpha=q)
    # vách kính + gờ chắn
    if fix > 0:
        gy1 = y0 + 8; gy2 = lerp(y0 + 8, y0 + h - 170, fix)
        cr.set_source_rgba(*GLASS, 0.9); cr.rectangle(zx - 9, gy1, 18, gy2 - gy1); cr.fill()
        cr.set_source_rgba(*BLUE, 1); cr.set_line_width(4); cr.rectangle(zx - 9, gy1, 18, gy2 - gy1); cr.stroke()
        # gờ chắn chạy hết chiều sâu
        cr.set_source_rgba(*INK, fix); cr.rectangle(zx - 5, y0 + 8, 10, (h - 16) * fix); cr.fill()
        # cửa kính mở (cung nét đứt)
        if fix > 0.9:
            k = ease((lt - 2.7) / 0.4)
            cr.set_source_rgba(*BLUE, 0.6 * k); cr.set_line_width(4); cr.set_dash([12, 10])
            cr.arc(zx, y0 + h - 8, 150, -math.pi / 2, -math.pi / 2 + 0.9 * k); cr.stroke(); cr.set_dash([])
        draw_text(cr, text_surf("Vách kính", F_BOLD, 34, BLUE), zx + 20, y0 + 360, anchor="ml", alpha=fix)
        pl = ease((lt - 2.6) / 0.4)
        s_k = text_surf("KHÔ", F_BLACK, 64, GREEN); s_u = text_surf("ƯỚT", F_BLACK, 64, BLUE)
        draw_text(cr, s_k, x0 + 330, y0 + 360, anchor="mc", alpha=pl)
        draw_text(cr, s_u, zx + 150, y0 + h - 230, anchor="mc", alpha=pl)
    fix_chip(cr, lt, 3.3, "Vách kính hoặc gờ chắn tách vùng tắm")

def scene_slope(cr, lt, d):
    lesson_header(cr, lt, 2, "Sàn dốc về phễu thu", "~1–2%, nước không đọng lại.", label="2/3")
    xl, xr = 140, 940
    yb = 1330           # mặt sàn tại phễu
    dx = 820            # vị trí phễu thu
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.8)
    rise = 70 * fix     # vẽ phóng đại để dễ thấy
    def floor_y(x):
        return yb - rise * clamp((dx - x) / (dx - xl)) if x <= dx else yb - rise * 0.25 * clamp((x - dx) / (xr - dx))
    # tường
    cr.set_source_rgba(*INK, pa); cr.set_line_width(16)
    cr.move_to(xl, 700); cr.line_to(xl, yb + 70); cr.move_to(xr, 700); cr.line_to(xr, yb + 70); cr.stroke()
    # sàn (bản sàn + lớp gạch)
    cr.save(); cr.set_source_rgba(*TILE, pa)
    cr.move_to(xl, floor_y(xl)); cr.line_to(dx - 40, floor_y(dx - 40)); cr.line_to(dx - 40, yb + 70)
    cr.line_to(xl, yb + 70); cr.close_path(); cr.fill()
    cr.move_to(dx + 40, floor_y(dx + 40)); cr.line_to(xr, floor_y(xr)); cr.line_to(xr, yb + 70); cr.line_to(dx + 40, yb + 70); cr.close_path(); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8)
    cr.move_to(xl, floor_y(xl)); cr.line_to(dx - 40, floor_y(dx - 40)); cr.stroke()
    cr.move_to(dx + 40, floor_y(dx + 40)); cr.line_to(xr, floor_y(xr)); cr.stroke()
    cr.rectangle(xl, yb + 70, xr - xl, 22); cr.fill()
    cr.restore()
    # phễu thu + ống
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8)
    cr.move_to(dx - 40, floor_y(dx - 40)); cr.line_to(dx - 16, yb + 40); cr.line_to(dx - 16, yb + 160)
    cr.move_to(dx + 40, floor_y(dx + 40)); cr.line_to(dx + 16, yb + 40); cr.line_to(dx + 16, yb + 160); cr.stroke()
    cr.set_source_rgba(*GREY, pa); cr.set_line_width(5)
    for k in range(-2, 3):
        cr.move_to(dx - 30 + 4 * abs(k), floor_y(dx) + 2 + 6 * (k + 2)); cr.line_to(dx + 30 - 4 * abs(k), floor_y(dx) + 2 + 6 * (k + 2))
    cr.stroke()
    # vòi sen
    shx = 330
    shower_head(cr, shx, 760, alpha=pa)
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(xl, 760); cr.line_to(shx - 30, 760); cr.stroke()
    for i in range(10):
        ph = (lt * 1.3 + i / 10) % 1
        xx = shx - 60 + (i * 37) % 120
        yy = lerp(800, floor_y(xx) - 14, ph)
        drop(cr, xx, yy, s=0.7, alpha=pa * 0.9)
    # nước đọng (trước) -> rút dần
    for i, (u, v, s) in enumerate(PUDDLES[:7]):
        px = xl + 90 + i * 95
        r = (40 + 22 * s) * ease((lt - 0.4) / 0.6) * (1 - fix)
        wob = 1 + 0.05 * math.sin(lt * 6 + i)
        puddle(cr, px, floor_y(px) - 6, r * wob, alpha=pa, flat=0.18)
    if 0.8 < lt < 2.3:
        q = ease((lt - 0.8) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        draw_text(cr, text_surf("Sàn phẳng → nước đọng", F_BLACK, 50, RED), W / 2, yb - 260, anchor="mc", alpha=q)
    # nước chảy về phễu (sau)
    if fix > 0:
        for i in range(9):
            ph = (lt * 0.55 + i / 9) % 1
            xx = lerp(shx - 40, dx - 10, ph)
            yy = floor_y(xx) - 12
            if ph > 0.92: yy = lerp(yy, yb + 120, (ph - 0.92) / 0.08)
            drop(cr, xx, yy, s=0.75, alpha=fix * 0.95)
        pd = ease((lt - 2.6) / 0.4)
        if pd > 0:
            ax1, ax2 = xl + 120, dx - 110
            arrow(cr, ax1, floor_y(ax1) - 70, ax2, floor_y(ax2) - 70, BLUE, width=9, head=28, alpha=pd)
            s = text_surf("dốc ~1–2%", F_BLACK, 54, BLUE)
            mx = (ax1 + ax2) / 2
            highlight(cr, mx - s.get_width() / 2, floor_y(mx) - 175, s.get_width() - 8, 58, ease((lt - 2.9) / 0.4), alpha=pd)
            draw_text(cr, s, mx, floor_y(mx) - 120, anchor="bc", alpha=pd)
            draw_text(cr, text_surf("Phễu thu", F_BOLD, 36, INK), dx, yb - 40, anchor="bc", alpha=pd)
    fix_chip(cr, lt, 3.4, "Sàn dốc ~1–2% về phễu thu")

def scene_vent(cr, lt, d):
    lesson_header(cr, lt, 3, "Thông gió ra ngoài", "Cửa sổ trực tiếp, hoặc quạt hút.", label="3/3")
    xl, xr, yt, yb = 140, 840, 700, 1400
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.8)
    damp = ease_io((lt - 0.3) / 1.4) * (1 - fix)
    # hơi ẩm tích ở trần
    cr.set_source_rgba(*STEAM, 0.28 * damp); cr.rectangle(xl, yt, xr - xl, 260); cr.fill()
    cr.set_source_rgba(*STEAM, 0.14 * damp); cr.rectangle(xl, yt + 260, xr - xl, 200); cr.fill()
    # vết mốc
    if damp > 0.05:
        for i, (u, v, s) in enumerate(STEAMS[:9]):
            cr.set_source_rgba(0.36, 0.42, 0.3, 0.55 * damp * clamp((lt - 0.8 - i * 0.08) / 0.3))
            cr.arc(xr - 230 + u * 200, yt + 20 + v * 90, 8 + 10 * s, 0, 2 * math.pi); cr.fill()
    # phòng (mặt cắt)
    oy1, oy2 = 760, 900   # lỗ thông gió tường phải
    cr.set_source_rgba(*INK, pa); cr.set_line_width(16)
    cr.move_to(xl, yt); cr.line_to(xr, yt); cr.move_to(xl, yt - 8); cr.line_to(xl, yb); cr.line_to(xr + 8, yb)
    cr.move_to(xr, yt - 8); cr.line_to(xr, oy1); cr.move_to(xr, oy2); cr.line_to(xr, yb + 8); cr.stroke()
    # ô thoáng: kín (trước) -> mở có quạt (sau)
    if fix < 1:
        cr.set_source_rgba(*INK, pa * (1 - fix)); cr.rectangle(xr - 8, oy1, 16, oy2 - oy1); cr.fill()
    if fix > 0:
        fan(cr, xr, (oy1 + oy2) / 2, 56 * fix, lt * 9, alpha=fix)
        draw_text(cr, text_surf("Quạt hút", F_BOLD, 36, INK), xr - 80, oy2 + 10, anchor="tr", alpha=fix)
        draw_text(cr, text_surf("RA NGOÀI", F_BLACK, 32, BLUE), xr + 120, oy2 + 30, anchor="tc", alpha=ease((lt - 2.6) / 0.4))
    # vòi sen
    shx = 320
    shower_head(cr, shx, 780, alpha=pa)
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(xl, 780); cr.line_to(shx - 30, 780); cr.stroke()
    for i in range(8):
        ph = (lt * 1.3 + i / 8) % 1
        xx = shx - 50 + (i * 31) % 100
        drop(cr, xx, lerp(820, yb - 20, ph), s=0.65, alpha=pa * 0.8)
    # hơi nước bốc lên: trước lượn quanh trần, sau bị hút ra ngoài
    for i, (u, v, s) in enumerate(STEAMS):
        ph = (lt * 0.35 + u) % 1
        x_s, y_s = shx - 60 + 120 * v, yb - 80
        # đường cũ: lên trần rồi loang ngang
        if ph < 0.5:
            bx, by = x_s, lerp(y_s, yt + 60, ph / 0.5)
        else:
            bx, by = lerp(x_s, xl + 60 + 640 * s, (ph - 0.5) / 0.5), yt + 60 + 40 * math.sin(lt * 2 + i)
        # đường mới: tới ô thoáng và ra ngoài
        tx = lerp(x_s, xr + 160, ph); ty = lerp(y_s, (oy1 + oy2) / 2, ease_io(min(1, ph * 1.4)))
        px, py = lerp(bx, tx, fix), lerp(by, ty, fix)
        rr = 22 + 26 * s
        cr.set_source_rgba(*STEAM, 0.45 * pa * (1 - 0.3 * ph))
        cr.arc(px + 6 * math.sin(lt * 3 + i), py, rr, 0, 2 * math.pi); cr.fill()
    if fix > 0:
        for i in range(3):
            ph = (lt * 0.9 + i / 3) % 1
            yy = oy1 + 30 + i * 40
            arrow(cr, xr + 20 + 100 * ph, yy, xr + 80 + 100 * ph, yy, BLUE, width=8, head=22, alpha=fix * (1 - ph))
    if 0.9 < lt < 2.3:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        draw_text(cr, text_surf("Kín → ẩm, mốc", F_BLACK, 56, RED), (xl + xr) / 2 + 80, 1130, anchor="mc", alpha=q)
    fix_chip(cr, lt, 3.4, "Cửa sổ trực tiếp hoặc quạt hút ra ngoài")


SCENES = [(scene_hook, 3.0), (scene_split, 5.0), (scene_slope, 5.0), (scene_vent, 5.0),
          (make_outro("WC nhà bạn", "đã tách chưa?", "Comment Có / Chưa nhé"), 2.5)]
POPS = [(0.6, 660), (3.0 + 3.3, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

# Giọng đọc (viết theo cách đọc: số bằng chữ, không ký hiệu ~ – %): (giây bắt đầu, câu, độ dài tối đa)
VO = [(0.2, "Sàn WC lúc nào cũng ướt?", 2.6),
      (3.4, "Một. Tách vùng tắm bằng vách kính, hoặc gờ chắn.", 4.4),
      (8.4, "Hai. Sàn dốc khoảng một đến hai phần trăm về phễu thu, không đọng nước.", 4.4),
      (13.4, "Ba. Thông gió trực tiếp, hoặc quạt hút ra ngoài.", 4.4),
      (18.2, "Inbox A ba Studio để được tư vấn.", 2.1)]

if __name__ == "__main__":
    run(SCENES, POPS, vo=VO)
