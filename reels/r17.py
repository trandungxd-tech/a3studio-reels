"""Reel 17 - Công tắc đèn đặt sai chỗ"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WOOD = (0.80, 0.66, 0.48)
FLOOR = (0.93, 0.89, 0.81)
BEDC = (0.86, 0.90, 0.93)

# ---------- helpers ----------
def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def tick_ok(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*GREEN, alpha); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - r, y); cr.line_to(x - r * 0.3, y + r * 0.7); cr.line_to(x + r, y - r * 0.7); cr.stroke(); cr.restore()

def dim(cr, x1, y1, x2, y2, color, p=1.0, width=6, tick=18, alpha=1.0):
    if p <= 0 or alpha <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang), math.cos(ang)
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(ex, ey); cr.stroke()
    for (px, py) in ((x1, y1), (ex, ey)):
        cr.move_to(px - nx * tick, py - ny * tick); cr.line_to(px + nx * tick, py + ny * tick)
    cr.stroke(); cr.restore()

def wall(cr, x0, y0, x1, y1, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.rectangle(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)); cr.fill(); cr.restore()

def switch(cr, x, y, s=1.0, color=INK, on=False, alpha=1.0):
    """Mặt công tắc nhìn chính diện."""
    if alpha <= 0: return
    w, h = 54 * s, 74 * s
    cr.save(); cr.set_source_rgba(1, 1, 1, alpha); rrect(cr, x - w / 2, y - h / 2, w, h, 8 * s); cr.fill_preserve()
    cr.set_source_rgba(*color, alpha); cr.set_line_width(6 * s); cr.stroke()
    cr.set_source_rgba(*(YEL if on else color), alpha)
    rrect(cr, x - w * 0.22, y - h * 0.3 + (0 if on else h * 0.2), w * 0.44, h * 0.4, 5 * s); cr.fill()
    cr.restore()

def switch_dot(cr, x, y, color, alpha=1.0, r=20):
    """Ký hiệu công tắc trên mặt bằng."""
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*color, alpha); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, alpha); cr.arc(x, y, r * 0.4, 0, 2 * math.pi); cr.fill(); cr.restore()

def lamp(cr, x, y, on, alpha=1.0, r=26, glow=320):
    if alpha <= 0: return
    if on > 0:
        g = cairo.RadialGradient(x, y, 0, x, y, glow)
        g.add_color_stop_rgba(0, *YEL, 0.55 * on * alpha); g.add_color_stop_rgba(1, *YEL, 0)
        cr.save(); cr.set_source(g); cr.arc(x, y, glow, 0, 2 * math.pi); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*lerpc((0.75, 0.73, 0.70), YEL, on), alpha); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.stroke(); cr.restore()

def hand(cr, x, y, s=1.0, alpha=1.0, ang=0.0):
    """Bàn tay xòe (ngón hướng lên)."""
    if alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    cr.set_source_rgba(*YEL, alpha)
    for i, (fx, fh) in enumerate([(-27, 56), (-9, 66), (9, 64), (27, 52)]):
        rrect(cr, fx - 8, -fh, 16, fh + 10, 8); cr.fill()
    rrect(cr, -36, -12, 72, 62, 22); cr.fill()
    cr.save(); cr.translate(-34, 18); cr.rotate(-0.7); rrect(cr, -8, -40, 16, 46, 8); cr.restore(); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(4)
    rrect(cr, -36, -12, 72, 62, 22); cr.stroke()
    cr.restore()

def person_top(cr, x, y, S, ang=0.0, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*INK, alpha)
    cr.save(); cr.scale(22.5 * S, 11 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*YEL, alpha); cr.arc(0, 0, 9 * S, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()

def person_side(cr, x, feet, h=200, alpha=1.0, step=0.0, reach=0.0, dirx=1):
    """Người nhìn ngang (que), reach 0..1 giơ tay về phía dirx."""
    if alpha <= 0: return
    hr = h * 0.11
    hip = feet - h * 0.47; sh = feet - h * 0.78
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(h * 0.07); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    sw = math.sin(step) * h * 0.12
    cr.move_to(x, hip); cr.line_to(x + sw, feet); cr.move_to(x, hip); cr.line_to(x - sw, feet)
    cr.move_to(x, hip); cr.line_to(x, sh)
    ax = x + dirx * lerp(h * 0.08, h * 0.30, reach); ay = lerp(feet - h * 0.42, sh - h * 0.12, reach)
    cr.move_to(x, sh + h * 0.03); cr.line_to(ax, ay)
    cr.move_to(x, sh + h * 0.03); cr.line_to(x - dirx * h * 0.08, feet - h * 0.42)
    cr.stroke()
    cr.set_source_rgba(*YEL, alpha); cr.arc(x, sh - hr * 1.1, hr, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()

def dashed_path(cr, pts, p, color, alpha=1.0, width=7):
    if p <= 0 or alpha <= 0: return None
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    L = sum(lens) * clamp(p)
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_dash([18, 16]); cr.move_to(*pts[0])
    end = pts[0]
    for (a, b), l in zip(segs, lens):
        if L <= 0: break
        u = min(1.0, L / l) if l > 0 else 1.0
        end = (lerp(a[0], b[0], u), lerp(a[1], b[1], u)); cr.line_to(*end); L -= l
    cr.stroke(); cr.restore()
    return end

def dark(cr, x, y, w, h, a):
    if a <= 0: return
    cr.save(); cr.set_source_rgba(0.08, 0.08, 0.12, a); cr.rectangle(x, y, w, h); cr.fill(); cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Vào phòng tối", F_BLACK, 118, INK)
    s2 = text_surf("mà phải", F_SERIF, 88, INK, serif_w=b"Bold")
    s3 = text_surf("mò công tắc?", F_BLACK, 118, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 260 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 420 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.0) / 0.45)
    if lt > 1.0:
        highlight(cr, 80, 572, s3.get_width() - 8, 112, ease((lt - 1.3) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 556 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # mặt đứng tường trong phòng tối: tay mò dọc tường tìm công tắc
    pa = ease((lt - 0.2) / 0.5)
    X0, X1, Y0, Y1 = 100, 980, 760, 1450
    cr.save(); cr.set_source_rgba(*FLOOR, 0.9 * pa); cr.rectangle(X0, Y0, X1 - X0, Y1 - Y0); cr.fill(); cr.restore()
    # cửa (lòng cửa sáng hơn)
    cr.save(); cr.set_source_rgba(*WOOD, pa); cr.rectangle(150, 950, 230, 500); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(6); cr.rectangle(150, 950, 230, 500); cr.stroke()
    cr.arc(350, 1210, 9, 0, 2 * math.pi); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(X0, Y1); cr.line_to(X1, Y1); cr.stroke(); cr.restore()
    sx, sy = 860, 1180
    on = ease((lt - 2.25) / 0.2)
    lamp(cr, 600, 830, on, alpha=pa, glow=420)
    switch(cr, sx, sy, 1.0, INK, on=on > 0.5, alpha=pa)
    dark(cr, X0, Y0, X1 - X0, Y1 - Y0, 0.72 * pa * (1 - on))
    # tay mò
    mv = ease_io((lt - 0.5) / 1.7)
    hx = lerp(430, sx, mv); hy = lerp(1180, sy + 20, mv) + 40 * math.sin(lt * 9) * (1 - mv)
    hand(cr, hx, hy + 60, 1.0, alpha=pa, ang=0.15 * math.sin(lt * 6) * (1 - on))
    if 0.7 < lt < 2.3:
        q = ease((lt - 0.7) / 0.3) * (1 - ease((lt - 2.1) / 0.2))
        for i, (ox, oy) in enumerate([(-70, -110), (40, -150), (110, -60)]):
            label(cr, "?", hx + ox, hy + oy + 8 * math.sin(lt * 5 + i), YEL, size=72, alpha=q)
    if on > 0:
        label(cr, "Xa cửa quá!", 650, 1340, RED, size=60, alpha=ease((lt - 2.35) / 0.3))


def scene_door(cr, lt, d):
    lesson_header(cr, lt, 1, "Công tắc phía tay nắm", "Mở cửa là với tới; cao ~1,2–1,3 m.", label="1/3")
    pa = ease(lt / 0.5)
    # --- mặt bằng ---
    label(cr, "Mặt bằng", 120, 690, GREY, size=34, anchor="tl", alpha=pa, font=F_BOLD)
    wy = 760
    hx0, hx1 = 380, 620
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(120, wy + 12, 840, 270); cr.fill(); cr.restore()
    wall(cr, 120, wy - 12, hx0, wy + 12, alpha=pa); wall(cr, hx1, wy - 12, 960, wy + 12, alpha=pa)
    op = ease_io((lt - 0.4) / 0.8)
    a = op * math.pi / 2
    L = hx1 - hx0
    cr.save(); cr.set_source_rgba(*INK, 0.35 * pa); cr.set_line_width(4); cr.set_dash([10, 10])
    cr.arc(hx0, wy, L, 0, math.pi / 2); cr.stroke(); cr.restore()
    cr.save(); cr.set_source_rgba(*WOOD, pa); cr.translate(hx0, wy); cr.rotate(a); cr.rectangle(0, 0, L, 12); cr.fill(); cr.restore()
    # tay nắm ở mép cánh
    hx, hy = hx0 + L * math.cos(a) - 22 * math.sin(a), wy + L * math.sin(a) + 22 * math.cos(a)
    cr.save(); cr.set_source_rgba(*INK, pa); cr.arc(hx, hy, 9, 0, 2 * math.pi); cr.fill(); cr.restore()
    qa = ease((lt - 1.2) / 0.3)
    switch_dot(cr, 330, wy + 34, RED, alpha=pa * qa)
    bad_x(cr, 330, wy + 34, 30, alpha=ease((lt - 1.5) / 0.3))
    label(cr, "Sau cánh cửa", 245, wy + 90, RED, size=38, alpha=ease((lt - 1.5) / 0.3))
    qb = ease((lt - 2.1) / 0.3)
    switch_dot(cr, 670, wy + 34, GREEN, alpha=pa * qb)
    label(cr, "Cạnh tay nắm", 790, wy + 90, GREEN, size=38, alpha=qb)
    pin = ease_io((lt - 0.6) / 1.2)
    person_top(cr, 540, lerp(wy - 70, wy + 160, pin), 2.0, ang=math.pi, alpha=pa)
    # --- mặt đứng ---
    qe = ease((lt - 2.3) / 0.4)
    ground, S = 1480, 190
    label(cr, "Mặt đứng", 120, 1080, GREY, size=34, anchor="tl", alpha=qe, font=F_BOLD)
    cr.save(); cr.set_source_rgba(*INK, qe); cr.set_line_width(8); cr.move_to(120, ground); cr.line_to(960, ground); cr.stroke(); cr.restore()
    dx0, dx1, dtop = 300, 480, ground - 2.1 * S
    cr.save(); cr.set_source_rgba(*WOOD, qe); cr.rectangle(dx0, dtop, dx1 - dx0, ground - dtop); cr.fill()
    cr.set_source_rgba(*INK, qe); cr.set_line_width(6); cr.rectangle(dx0, dtop, dx1 - dx0, ground - dtop); cr.stroke()
    cr.arc(dx1 - 22, ground - 1.0 * S, 8, 0, 2 * math.pi); cr.fill(); cr.restore()
    sy = ground - 1.25 * S
    switch(cr, 550, sy, 0.8, GREEN, on=True, alpha=qe)
    qd = ease((lt - 2.8) / 0.5)
    dim(cr, 640, ground, 640, sy, GREEN, p=qd, alpha=qe)
    label(cr, "1,2–1,3 m", 670, (ground + sy) / 2, GREEN, size=58, anchor="ml", alpha=qd)
    fix_chip(cr, lt, 3.4, "Phía tay nắm, cao ~1,2–1,3 m")


def scene_stair(cr, lt, d):
    lesson_header(cr, lt, 2, "Công tắc 2 chiều", "Cầu thang: một ở dưới, một ở trên.", label="2/3")
    pa = ease(lt / 0.5)
    X0, X1, Y0, Y1 = 100, 980, 700, 1460
    ground, up = 1450, 900
    on = ease((lt - 1.0) / 0.2) * (1 - ease((lt - 3.7) / 0.2))
    cr.save(); cr.set_source_rgba(*FLOOR, 0.9 * pa); cr.rectangle(X0, Y0, X1 - X0, Y1 - Y0); cr.fill(); cr.restore()
    lamp(cr, 560, 760, on, alpha=pa, glow=460)
    # sàn dưới, sàn trên, bậc thang
    n = 8; sx0, sx1 = 340, 840
    rw, rh = (sx1 - sx0) / n, (ground - up) / n
    cr.save(); cr.set_source_rgba(*INK, pa)
    cr.rectangle(X0, ground, X1 - X0, 14); cr.fill()
    cr.rectangle(sx1, up, X1 - sx1, 22); cr.fill()
    cr.move_to(sx0, ground)
    for i in range(n):
        cr.line_to(sx0 + i * rw, ground - (i + 1) * rh); cr.line_to(sx0 + (i + 1) * rw, ground - (i + 1) * rh)
    cr.line_to(sx1, up + 22); cr.line_to(sx0 + 40, ground); cr.close_path(); cr.fill()
    cr.rectangle(X0, Y0, X1 - X0, 12); cr.fill()
    cr.move_to(560, Y0 + 12); cr.set_line_width(4); cr.line_to(560, 734); cr.stroke()
    cr.restore()
    s1x, s1y = 200, ground - 240
    s2x, s2y = 920, up - 240
    # dây nối 2 công tắc qua đèn
    qw = ease((lt - 0.3) / 0.6)
    dashed_path(cr, [(s1x, s1y - 40), (s1x, 735), (530, 735)], qw, BLUE, alpha=pa, width=5)
    dashed_path(cr, [(s2x, s2y - 40), (s2x, 735), (590, 735)], qw, BLUE, alpha=pa, width=5)
    switch(cr, s1x, s1y, 0.8, GREEN, on=1.0 <= lt < 3.7, alpha=pa)
    switch(cr, s2x, s2y, 0.8, GREEN, on=1.0 <= lt < 3.7, alpha=pa)
    # người leo thang
    c = ease_io((lt - 1.3) / 2.0)
    if c <= 0: px, feet = lerp(200, sx0 - 40, ease((lt - 0.2) / 0.6)), ground
    else:
        px = lerp(sx0 + 10, sx1 + 40, c)
        k = clamp((px - sx0) / rw, 0, n)
        feet = ground - min(n, math.ceil(k)) * rh if px < sx1 else up
    reach1 = ease((lt - 0.7) / 0.25) * (1 - ease((lt - 1.15) / 0.25))
    reach2 = ease((lt - 3.4) / 0.25) * (1 - ease((lt - 3.85) / 0.25))
    pxx = px if c < 1 else lerp(sx1 + 40, s2x - 70, ease((lt - 3.3) / 0.3))
    person_side(cr, pxx, feet, h=200, alpha=pa, step=lt * 9 if 0.3 < lt < 3.4 and not (0.6 < lt < 1.3) else 0,
                reach=max(reach1, reach2), dirx=-1 if lt < 2 else 1)
    dark(cr, X0, Y0, X1 - X0, Y1 - Y0, 0.6 * pa * (1 - on))
    q1 = ease((lt - 1.0) / 0.3)
    label(cr, "BẬT\ndưới", s1x - 45, s1y + 60, GREEN, size=44, anchor="tl", alpha=q1)
    q2 = ease((lt - 3.7) / 0.3)
    label(cr, "TẮT trên", 790, s2y - 40, YEL, size=44, anchor="tr", alpha=q2)
    fix_chip(cr, lt, 4.0, "Công tắc 2 chiều trên – dưới")


def scene_bed(cr, lt, d):
    lesson_header(cr, lt, 3, "Đầu giường có công tắc", "Công tắc đèn chính ngay đầu giường.", label="3/3")
    pa = ease(lt / 0.5)
    X0, X1, Y0, Y1 = 150, 930, 720, 1440
    T = 20
    cr.save(); cr.set_source_rgba(*FLOOR, 0.9 * pa); cr.rectangle(X0, Y0, X1 - X0, Y1 - Y0); cr.fill(); cr.restore()
    # tường, cửa ở góc dưới trái
    wall(cr, X0 - T, Y0 - T, X1 + T, Y0, alpha=pa)
    wall(cr, X0 - T, Y0 - T, X0, Y1 + T, alpha=pa); wall(cr, X1, Y0 - T, X1 + T, Y1 + T, alpha=pa)
    dx0, dx1 = 200, 380
    wall(cr, X0 - T, Y1, dx0, Y1 + T, alpha=pa); wall(cr, dx1, Y1, X1 + T, Y1 + T, alpha=pa)
    cr.save(); cr.set_source_rgba(*WOOD, pa); cr.rectangle(dx0, Y1 - (dx1 - dx0), 10, dx1 - dx0); cr.fill()
    cr.set_source_rgba(*INK, 0.3 * pa); cr.set_line_width(4); cr.set_dash([10, 10]); cr.arc(dx0, Y1, dx1 - dx0, -math.pi / 2, 0); cr.stroke(); cr.restore()
    # giường đôi, đầu giường áp tường trên
    bx0, bx1, by0, by1 = 500, 800, Y0, Y0 + 400
    cr.save(); cr.set_source_rgba(*BEDC, pa); rrect(cr, bx0, by0, bx1 - bx0, by1 - by0, 14); cr.fill_preserve()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(6); cr.stroke()
    for px0 in (bx0 + 25, bx0 + 165):
        rrect(cr, px0, by0 + 22, 110, 60, 14); cr.stroke()
    cr.restore()
    off = ease((lt - 3.1) / 0.2)
    lamp(cr, 320, 1000, 1 - off, alpha=pa, glow=380)
    label(cr, "Đèn chính", 320, 1040, GREY, size=34, alpha=pa, font=F_BOLD)
    door_sw = (dx1 + 34, Y1 - 30)
    bed_sw = (bx1 + 40, Y0 + 30)
    switch_dot(cr, *door_sw, RED, alpha=pa)
    # đi bộ từ giường ra cửa (cách cũ)
    path = [(bx1 - 60, by0 + 200), (bx1 + 70, by0 + 200), (bx1 + 70, Y1 - 70), (door_sw[0], Y1 - 70), door_sw]
    pw = ease_io((lt - 0.5) / 1.4)
    fade_old = 1 - ease((lt - 2.2) / 0.3)
    end = dashed_path(cr, path, pw, RED, alpha=pa * fade_old)
    if end and fade_old > 0:
        person_top(cr, end[0], end[1], 1.8, alpha=pa * fade_old)
        label(cr, "Phải xuống giường", 540, 1220, RED, size=50, alpha=ease((lt - 1.0) / 0.3) * fade_old)
        if lt > 1.9: bad_x(cr, door_sw[0], door_sw[1] - 70, 26, alpha=ease((lt - 1.9) / 0.3) * fade_old)
    # cách đúng: công tắc ở đầu giường
    qn = ease((lt - 2.4) / 0.3)
    switch_dot(cr, *bed_sw, GREEN, alpha=pa * qn, r=24)
    if lt > 2.5:
        hand(cr, bed_sw[0] - 10, bed_sw[1] + 120 - 40 * ease((lt - 2.6) / 0.4), 0.8, alpha=qn)
    dark(cr, X0, Y0, X1 - X0, Y1 - Y0, 0.55 * off)
    if off > 0:
        tick_ok(cr, bed_sw[0] + 2, bed_sw[1] + 260, 24, alpha=off)
        label(cr, "Tắt đèn ngay trên giường", 540, 1220, YEL, size=50, alpha=off)
    fix_chip(cr, lt, 3.5, "Công tắc đèn chính ở đầu giường")


SCENES = [(scene_hook, 3.0), (scene_door, 5.0), (scene_stair, 5.0), (scene_bed, 5.0),
          (make_outro("Công tắc nhà bạn", "đặt đúng chưa?", "Comment Đúng hay Sai nhé"), 2.5)]
POPS = [(2.25, 660), (3.0 + 3.4, 990), (8.0 + 4.0, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
