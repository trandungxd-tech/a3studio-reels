"""Reel 19 - Cây xanh & mặt nước làm mát nhà"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

ORANGE = (0.96, 0.62, 0.1)
LEAF = (0.20, 0.52, 0.29)
LEAF2 = (0.30, 0.62, 0.36)
TRUNK = (0.42, 0.30, 0.20)
WATER = (0.42, 0.70, 0.82)
SOIL = (0.80, 0.70, 0.55)
LEAFY = (0.85, 0.66, 0.22)


# ---------- helpers ----------
def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def good_v(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*GREEN, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - r, y); cr.line_to(x - r * 0.3, y + r * 0.7); cr.line_to(x + r, y - r * 0.8); cr.stroke(); cr.restore()

def ground_line(cr, x0, x1, y, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
    cr.set_line_width(4)
    for i in range(int(x0) + 10, int(x1), 36):
        cr.move_to(i, y + 4); cr.line_to(i - 24, y + 30)
    cr.stroke(); cr.restore()

def tree(cr, cx, ground, h, r, grow=1.0, alpha=1.0, t=0.0):
    """Cây: thân + tán nhiều vòng tròn. grow 0..1 cho cây mọc lên. Trả về (tâm tán x, y, bán kính)."""
    if alpha <= 0 or grow <= 0: return cx, ground - h, 0
    g = ease(grow)
    th = h * g
    cr.save(); cr.set_source_rgba(*TRUNK, alpha)
    cr.move_to(cx - 16, ground); cr.line_to(cx - 9, ground - th); cr.line_to(cx + 9, ground - th); cr.line_to(cx + 16, ground); cr.close_path(); cr.fill()
    cr.restore()
    rr = r * back(clamp((grow - 0.25) / 0.75))
    if rr <= 1: return cx, ground - th, 0
    sway = 6 * math.sin(t * 1.6)
    ccx, ccy = cx + sway, ground - th - rr * 0.35
    blobs = [(0, 0, 1.0), (-0.62, 0.25, 0.68), (0.62, 0.25, 0.68), (-0.35, -0.45, 0.66), (0.38, -0.42, 0.62)]
    cr.save()
    for dx, dy, k in blobs:
        cr.set_source_rgba(*LEAF, alpha); cr.arc(ccx + dx * rr, ccy + dy * rr, rr * k, 0, 2 * math.pi); cr.fill()
    for dx, dy, k in blobs[3:]:
        cr.set_source_rgba(*LEAF2, alpha); cr.arc(ccx + dx * rr - rr * 0.1, ccy + dy * rr - rr * 0.1, rr * k * 0.5, 0, 2 * math.pi); cr.fill()
    cr.restore()
    return ccx, ccy, rr

def house_box(cr, x0, ground, w, h, alpha=1.0, tint=None, ta=0.0, win=None, wall_col=INK):
    """Mặt cắt nhà 1 khối mái bằng. win = (cạnh 'L'/'R', y trên, y dưới) là lỗ cửa."""
    if tint and ta > 0:
        cr.save(); cr.set_source_rgba(*tint, ta * alpha); cr.rectangle(x0, ground - h, w, h); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(12)
    for side, xx in (("L", x0), ("R", x0 + w)):
        if win and win[0] == side:
            cr.move_to(xx, ground - h); cr.line_to(xx, win[1]); cr.move_to(xx, win[2]); cr.line_to(xx, ground)
        else:
            cr.move_to(xx, ground - h); cr.line_to(xx, ground)
    cr.stroke()
    cr.rectangle(x0 - 20, ground - h - 26, w + 40, 30); cr.fill()
    cr.restore()
    if wall_col is not INK:  # tô màu tường (nóng) bên phải
        cr.save(); cr.set_source_rgba(*wall_col, alpha); cr.set_line_width(16)
        cr.move_to(x0 + w, ground - h); cr.line_to(x0 + w, ground); cr.stroke(); cr.restore()

def ripples(cr, x0, x1, y, t, alpha=1.0):
    cr.save(); cr.set_source_rgba(*WATER, alpha); rrect(cr, x0, y, x1 - x0, 60, 30); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.8 * alpha); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(2):
        yy = y + 20 + k * 20
        cr.move_to(x0 + 40, yy)
        for x in range(int(x0 + 40), int(x1 - 40), 10):
            cr.line_to(x, yy + 5 * math.sin(x / 26 + t * 4 + k * 2))
        cr.stroke()
    cr.restore()

def wind(cr, pts, lt, cols, alpha=1.0, speed=0.55, n=3, dy=44, width=10):
    """Mũi tên gió chạy theo đường gấp khúc pts; màu đổi theo cols (danh sách màu ứng với từng điểm)."""
    if alpha <= 0: return
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg)
    def at(u):
        d = u * L
        for i, s in enumerate(seg):
            if d <= s or i == len(seg) - 1:
                f = clamp(d / s)
                return (lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f), lerpc(cols[i], cols[i + 1], f))
            d -= s
    for j in range(n):
        ph = (lt * speed + j / n) % 1
        x2, y2, c = at(ph)
        x1, y1, _ = at(max(0, ph - 0.12))
        off = dy * (j - (n - 1) / 2)
        a = alpha * min(1, ph * 8) * min(1, (1 - ph) * 6)
        arrow(cr, x1, y1 + off, x2, y2 + off, c, width=width, head=28, alpha=a)


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Cây xanh", F_BLACK, 130, INK)
    s2 = text_surf("không chỉ để đẹp.", F_BLACK, 112, LEAF)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 250 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.45) / 0.45)
    if lt > 0.45:
        highlight(cr, 80, 418, s2.get_width() - 8, 110, ease((lt - 0.75) / 0.35))
        draw_text(cr, s2, 80 + s2.get_width() / 2, 400 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
    s3 = text_surf("Nó còn làm mát nhà.", F_SERIF, 66, INK, serif_w=b"Bold")
    p3 = ease((lt - 1.8) / 0.4); draw_text(cr, s3, 80, 570 + 30 * (1 - p3), alpha=p3)
    # nhà + cây mọc lên, nhà chuyển từ nóng sang mát
    ground = 1450
    pa = ease((lt - 0.2) / 0.5)
    grow = clamp((lt - 0.9) / 1.0)
    cool = ease_io((lt - 1.4) / 1.0)
    house_box(cr, 180, ground, 440, 420, alpha=pa, tint=lerpc(RED, BLUE, cool), ta=0.28 - 0.14 * cool)
    ground_line(cr, 80, 1000, ground, pa)
    sx, sy = 930, 760
    sun(cr, sx, sy, 58 * ease(lt / 0.7), lt, alpha=0.95)
    ccx, ccy, rr = tree(cr, 790, ground, 300, 140, grow=grow, t=lt)
    # tia nắng: trước khi có cây thì vào tường; có cây thì dừng ở tán
    for i in range(3):
        ph = (lt * 0.9 + i / 3) % 1
        ex, ey = 625, ground - 330 + i * 110
        if rr > 40:
            ex, ey = ccx + 60, ccy - 60 + i * 60
        px, py = lerp(sx - 30, ex, ph), lerp(sy + 30, ey, ph)
        q = max(0, ph - 0.25)
        arrow(cr, lerp(sx - 30, ex, q), lerp(sy + 30, ey, q), px, py, ORANGE, width=8, head=24, alpha=pa * 0.9)
    if cool < 0.5:
        for i in range(3):
            wavy_arrow(cr, 280 + i * 120, ground - 340, ground - 120, RED, lt * 6 + i, alpha=pa * (1 - 2 * cool) * 0.8)
    label(cr, "MÁT HƠN", 400, ground - 250, BLUE, size=60, alpha=ease((lt - 2.0) / 0.3))


def scene_west(cr, lt, d):
    lesson_header(cr, lt, 1, "Che nắng hướng Tây", "Cây che nắng cho tường, cửa phía Tây.", label="1/3")
    ground = 1440
    x0, w, h = 110, 500, 560
    pa = ease(lt / 0.5)
    grow = clamp((lt - 1.9) / 1.0)
    heat = ease_io((lt - 0.3) / 1.2) * (1 - ease((lt - 2.5) / 0.8))
    cool = ease((lt - 2.6) / 0.8)
    wall = lerpc(INK, RED, heat)
    tint = RED if heat >= cool else BLUE
    ta = 0.32 * heat if heat >= cool else 0.15 * cool
    house_box(cr, x0, ground, w, h, alpha=pa, tint=tint, ta=ta, win=("R", ground - 380, ground - 180), wall_col=wall)
    ground_line(cr, 40, 1040, ground, pa)
    # mặt trời chiều thấp bên phải
    sx, sy = 960, 840
    sun(cr, sx, sy, 56, lt, alpha=pa)
    label(cr, "Nắng chiều Tây", sx - 10, sy - 130, ORANGE, size=40, anchor="tr", alpha=ease((lt - 0.5) / 0.4), font=F_BOLD)
    ccx, ccy, rr = tree(cr, 800, ground, 330, 150, grow=grow, t=lt)
    # bóng râm đổ lên tường
    if rr > 20:
        cr.save(); cr.set_source_rgba(*INK, 0.12 * cool); cr.rectangle(x0 + w - 220, ground - h, 220, h); cr.fill(); cr.restore()
    targets = [(x0 + w + 6, ground - h + 90), (x0 + w + 6, ground - 290), (x0 + w + 6, ground - 120)]
    for i, (ex, ey) in enumerate(targets):
        ph = (lt * 0.85 + i / 3) % 1
        if rr > 60:
            ex, ey = ccx + rr * 0.55, ccy - rr * 0.5 + i * rr * 0.5
        px, py = lerp(sx - 40, ex, ph), lerp(sy + 20, ey, ph)
        q = max(0, ph - 0.25)
        arrow(cr, lerp(sx - 40, ex, q), lerp(sy + 20, ey, q), px, py, ORANGE, width=8, head=24, alpha=pa * 0.9)
    if heat > 0.05:
        for i in range(3):
            wavy_arrow(cr, x0 + w - 60 - i * 130, ground - 470, ground - 220, RED, lt * 6 + i, alpha=heat * pa)
        label(cr, "Tường, cửa nóng rát", x0 + w / 2 - 20, ground - 150, RED, size=44, alpha=ease((lt - 0.9) / 0.3) * (1 - cool))
    if cool > 0:
        label(cr, "Tường trong bóng cây", x0 + w / 2 - 20, ground - 150, BLUE, size=44, alpha=cool)
    label(cr, "TÂY", 1000, ground + 44, INK, size=40, anchor="tr", alpha=pa, font=F_BOLD)
    fix_chip(cr, lt, 3.5, "Trồng cây chắn nắng phía Tây")


def scene_breeze(cr, lt, d):
    lesson_header(cr, lt, 2, "Gió qua cây & mặt nước", "Gió sẽ dịu hơn trước khi vào nhà.", label="2/3")
    ground = 1440
    pa = ease(lt / 0.5)
    ground_line(cr, 40, 1040, ground, pa)
    # nhà bên phải có cửa sổ bên trái
    x0, w, h = 640, 380, 420
    cool = ease((lt - 2.2) / 0.8)
    house_box(cr, x0, ground, w, h, alpha=pa, tint=BLUE, ta=0.18 * cool, win=("L", ground - 300, ground - 120))
    sun(cr, 140, 760, 50, lt, alpha=pa * 0.9)
    # cây + mặt nước trước nhà
    grow = clamp((lt - 0.2) / 0.8)
    tree(cr, 250, ground, 300, 125, grow=grow, t=lt)
    wa = ease((lt - 0.6) / 0.5)
    if wa > 0:
        ripples(cr, 360, 600, ground - 60, lt, alpha=wa)
        label(cr, "Mặt nước", 480, ground + 44, BLUE, size=40, alpha=wa, font=F_BOLD)
    label(cr, "Bóng cây", 250, ground + 44, LEAF, size=40, alpha=ease((lt - 0.6) / 0.4), font=F_BOLD)
    # gió: nóng từ trái → qua bóng cây & mặt nước → dịu → vào nhà
    fa = ease((lt - 1.2) / 0.5)
    pts = [(-40, ground - 200), (360, ground - 200), (600, ground - 200), (x0 + w - 60, ground - 210)]
    wind(cr, pts, lt, [RED, lerpc(RED, BLUE, 0.4), BLUE, BLUE], alpha=fa, n=4, dy=40, width=12)
    if fa > 0:
        label(cr, "Gió nóng", 40, ground - 120, RED, size=42, anchor="tl", alpha=fa, font=F_BOLD)
        label(cr, "Gió dịu", x0 + w / 2 + 20, ground - 390, BLUE, size=46, alpha=ease((lt - 2.0) / 0.4))
    # hơi mát bốc từ mặt nước
    if wa > 0:
        for i in range(3):
            wavy_arrow(cr, 410 + i * 80, ground - 80, ground - 170, BLUE, lt * 5 + i, alpha=0.6 * wa * fa, amp=6, width=6)
    fix_chip(cr, lt, 3.4, "Đón gió đi qua cây & mặt nước")


def scene_choose(cr, lt, d):
    lesson_header(cr, lt, 3, "Chọn cây đúng loại", "Ít rụng lá, rễ không phá móng.", label="3/3")
    pa = ease(lt / 0.5)
    ground = 1180
    # đất
    cr.save(); cr.set_source_rgba(*SOIL, 0.55 * pa); cr.rectangle(60, ground, 960, 330); cr.fill(); cr.restore()
    ground_line(cr, 60, 1020, ground, pa)
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(4); cr.move_to(540, 780); cr.line_to(540, 1500); cr.stroke(); cr.restore()
    for cx, ok in ((300, False), (780, True)):
        # móng nhà bên cạnh cây
        fx = cx + 130
        cr.save(); cr.set_source_rgba(*GREY, pa); cr.rectangle(fx, ground, 80, 220); cr.fill()
        cr.set_source_rgba(*INK, pa); cr.rectangle(fx - 30, ground + 220, 140, 40); cr.fill()
        cr.set_line_width(10); cr.move_to(fx + 40, ground); cr.line_to(fx + 40, ground - 200); cr.stroke(); cr.restore()
        label(cr, "Móng", fx + 40, ground + 280, INK, size=36, alpha=pa, font=F_BOLD)
        g = clamp((lt - 0.3) / 0.8)
        ccx, ccy, rr = tree(cr, cx, ground, 180, 95, grow=g, t=lt + (0 if ok else 1))
        # rễ
        ra = ease((lt - 1.0) / 1.2)
        cr.save(); cr.set_source_rgba(*TRUNK, pa); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if not ok:
            for ang, ln in ((-0.2, 1.0), (0.6, 0.8), (1.6, 0.7), (2.5, 0.75)):
                L = 200 * ln * ra
                ex, ey = cx + L * math.cos(ang), ground + 20 + L * math.sin(ang) * 0.9 + 30
                if ang == -0.2: ex, ey = cx + 140 * ra, ground + 120 * ra
                cr.move_to(cx, ground + 10); cr.curve_to(cx + (ex - cx) * 0.3, ground + 60, ex, ey - 40, ex, ey)
            cr.stroke()
        else:
            for dx in (-55, -20, 20, 55):
                cr.move_to(cx, ground + 10); cr.curve_to(cx + dx * 0.5, ground + 50, cx + dx, ground + 80 * ra, cx + dx * 0.8, ground + 110 * ra)
            cr.stroke()
        cr.restore()
        # lá rụng
        if not ok:
            for k in range(6):
                ph = (lt * 0.5 + k / 6) % 1
                lx = cx - 90 + (k * 37) % 180 + 20 * math.sin(lt * 3 + k)
                ly = lerp(ccy + 40, ground - 12, ph)
                cr.save(); cr.set_source_rgba(*LEAFY, pa * ease((lt - 0.9) / 0.4)); cr.translate(lx, ly); cr.rotate(lt * 2 + k)
                cr.scale(1, 0.5); cr.arc(0, 0, 14, 0, 2 * math.pi); cr.fill(); cr.restore()
        # vết nứt móng
        if not ok:
            cka = ease((lt - 2.0) / 0.4)
            if cka > 0:
                cr.save(); cr.set_source_rgba(*RED, cka); cr.set_line_width(6)
                cr.move_to(fx + 10, ground + 60); cr.line_to(fx + 35, ground + 95); cr.line_to(fx + 20, ground + 130); cr.line_to(fx + 50, ground + 170)
                cr.stroke(); cr.restore()
    label(cr, "Rụng lá nhiều", 235, 1430, RED, size=38, alpha=ease((lt - 1.0) / 0.4), font=F_BOLD)
    label(cr, "Rễ lan phá móng", 235, 1370, RED, size=38, alpha=ease((lt - 2.0) / 0.4), font=F_BOLD)
    label(cr, "Ít rụng lá", 735, 1430, GREEN, size=38, alpha=ease((lt - 2.3) / 0.4), font=F_BOLD)
    label(cr, "Rễ gọn", 735, 1370, GREEN, size=38, alpha=ease((lt - 2.3) / 0.4), font=F_BOLD)
    bad_x(cr, 300, 820, 40, alpha=ease((lt - 2.2) / 0.3))
    good_v(cr, 780, 820, 42, alpha=ease((lt - 2.6) / 0.3))
    fix_chip(cr, lt, 3.5, "Cây ít rụng lá, rễ không phá móng")


SCENES = [(scene_hook, 3.0), (scene_west, 5.0), (scene_breeze, 5.0), (scene_choose, 5.0),
          (make_outro("Nhà bạn có", "mảng xanh?", "Comment góc xanh nhà bạn nhé"), 2.5)]
POPS = [(0.75, 660), (3.0 + 3.5, 990), (8.0 + 3.4, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
