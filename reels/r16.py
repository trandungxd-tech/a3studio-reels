"""Reel 16 - Hành lang & cửa đi rộng bao nhiêu?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WOOD = (0.80, 0.66, 0.48)
FLOOR = (0.93, 0.89, 0.81)
FRIDGE = (0.86, 0.90, 0.93)

# ---------- helpers ----------
def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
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
    """Tường (mặt bằng) dạng hình chữ nhật đặc."""
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.rectangle(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)); cr.fill(); cr.restore()

def person_top(cr, x, y, S, ang=0.0, alpha=1.0):
    """Người nhìn từ trên; S = px/cm, vai ~45 cm."""
    if alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*INK, alpha)
    cr.save(); cr.scale(22.5 * S, 11 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*YEL, alpha); cr.arc(0, 0, 9 * S, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()

def fridge_top(cr, cx, cy, w, h, alpha=1.0, edge=INK):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*FRIDGE, alpha); rrect(cr, cx - w / 2, cy - h / 2, w, h, 12); cr.fill_preserve()
    cr.set_source_rgba(*edge, alpha); cr.set_line_width(8); cr.stroke(); cr.restore()
    label(cr, "TỦ LẠNH", cx, cy, INK, size=40, anchor="mc", alpha=alpha)

def item_icon(cr, txt, cx, cy, color, alpha=1.0):
    if alpha <= 0: return
    s = text_surf(txt, F_BLACK, 34, (1, 1, 1))
    w, h = s.get_width() + 40, s.get_height() + 24
    cr.save(); cr.set_source_rgba(*color, alpha); rrect(cr, cx - w / 2, cy - h / 2, w, h, 16); cr.fill(); cr.restore()
    draw_text(cr, s, cx, cy, anchor="mc", alpha=alpha)

def dashed_path(cr, pts, p, color, alpha=1.0, width=7):
    """Vẽ đường gấp khúc pts tới tỉ lệ p (0..1) theo chiều dài, nét đứt."""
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


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Chuyển tủ lạnh", F_BLACK, 116, INK)
    s2 = text_surf("vào nhà mà", F_SERIF, 88, INK, serif_w=b"Bold")
    s3 = text_surf("không lọt cửa?", F_BLACK, 118, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 260 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 420 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.1) / 0.45)
    if lt > 1.1:
        highlight(cr, 80, 572, s3.get_width() - 8, 112, ease((lt - 1.4) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 556 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # mặt bằng: tường có ô cửa hẹp, tủ lạnh đẩy tới bị kẹt
    pa = ease((lt - 0.2) / 0.5)
    wy, gx0, gx1 = 960, 450, 630
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(120, 760, 840, 200); cr.fill(); cr.restore()
    label(cr, "Trong phòng", 290, 800, GREY, size=40, alpha=pa, font=F_BOLD)
    wall(cr, 120, wy - 13, gx0, wy + 13, alpha=pa); wall(cr, gx1, wy - 13, 960, wy + 13, alpha=pa)
    # cánh cửa mở 90°
    cr.save(); cr.set_source_rgba(*WOOD, pa); cr.rectangle(gx1 - 10, wy - (gx1 - gx0), 10, gx1 - gx0); cr.fill()
    cr.set_source_rgba(*INK, 0.35 * pa); cr.set_line_width(4); cr.set_dash([10, 10])
    cr.arc_negative(gx1, wy, gx1 - gx0, math.pi, -math.pi / 2); cr.stroke(); cr.restore()
    fw, fh = 260, 190
    stop_y = wy + 13 + fh / 2 + 4
    mv = ease_io((lt - 0.3) / 1.0)
    cy = lerp(1480, stop_y, mv)
    stuck = ease((lt - 1.3) / 0.3)
    shake = 8 * math.sin(lt * 38) * stuck * (1 - ease((lt - 2.2) / 0.3))
    fridge_top(cr, 540 + shake, cy, fw, fh, alpha=pa, edge=lerpc(INK, RED, stuck))
    person_top(cr, 540 + shake, cy + fh / 2 + 70, 2.4, alpha=pa)
    if lt > 1.5:
        q = ease((lt - 1.5) / 0.3)
        bad_x(cr, gx0 - 10, wy, 36, alpha=q); bad_x(cr, gx1 + 10, wy, 36, alpha=q)
        label(cr, "Kẹt cửa!", 540, 1420, RED, size=60, alpha=q)


def scene_corridor(cr, lt, d):
    lesson_header(cr, lt, 1, "Hành lang đủ rộng", "Hành lang nhà ở khoảng 0,9–1,2 m.", label="1/3")
    pa = ease(lt / 0.5)
    yc = 1150
    fix = ease_io((lt - 1.7) / 0.9)
    gap = lerp(170, 340, fix)
    ya, yb = yc - gap / 2, yc + gap / 2
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(60, ya, 960, gap); cr.fill(); cr.restore()
    # vùng hành lang chật tô đỏ nhạt
    cr.save(); cr.set_source_rgba(*RED, 0.14 * pa * (1 - fix)); cr.rectangle(60, ya, 960, gap); cr.fill(); cr.restore()
    wall(cr, 60, ya - 24, 1020, ya, alpha=pa); wall(cr, 60, yb, 1020, yb + 24, alpha=pa)
    # người đi dọc hành lang (nhìn từ trên, hướng sang phải)
    px = lerp(150, 700, (lt / d))
    sq = 1 - fix
    ang = -math.pi / 2 + 0.55 * sq * (0.5 + 0.5 * math.sin(lt * 7))   # nghiêng người khi chật
    person_top(cr, px, yc, 3.0, ang=ang, alpha=pa)
    if 0.6 < lt < 2.0:
        q = ease((lt - 0.6) / 0.3) * (1 - ease((lt - 1.7) / 0.3))
        label(cr, "Chật, phải lách", 540, ya - 100, RED, size=54, alpha=q)
    q2 = ease((lt - 2.3) / 0.4)
    dim(cr, 880, ya, 880, yb, GREEN, p=q2)
    label(cr, "0,9 – 1,2 m", 540, ya - 110, GREEN, size=72, alpha=q2)
    fix_chip(cr, lt, 3.4, "Nhớ: hành lang ~0,9–1,2 m")


def door_elev(cr, cx, ground, clear_w, h, open_p, alpha=1.0):
    """Cửa nhìn chính diện: khung (đen) bao quanh phần thông thủy; cánh gỗ xoay mở theo open_p."""
    fr = 26
    x0, x1, top = cx - clear_w / 2, cx + clear_w / 2, ground - h
    cr.save(); cr.set_source_rgba(*INK, alpha)
    cr.rectangle(x0 - fr, top - fr, fr, h + fr); cr.rectangle(x1, top - fr, fr, h + fr); cr.rectangle(x0, top - fr, clear_w, fr); cr.fill()
    # lòng cửa
    cr.set_source_rgba(*FLOOR, 0.9 * alpha); cr.rectangle(x0, top, clear_w, h); cr.fill()
    # cánh cửa (bản lề trái), co lại khi mở
    lw = clear_w * math.cos(open_p * math.pi * 0.42)
    cr.set_source_rgba(*WOOD, alpha); cr.rectangle(x0, top, lw, h); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(4); cr.rectangle(x0, top, lw, h); cr.stroke()
    cr.arc(x0 + lw - 22 * (lw / clear_w), top + h * 0.52, 8, 0, 2 * math.pi); cr.fill()
    cr.restore()

def scene_doors(cr, lt, d):
    lesson_header(cr, lt, 2, "Cửa đi: đo thông thủy", "Cửa phòng ngủ ~0,8–0,9 m; cửa WC ~0,7 m.", label="2/3")
    pa = ease(lt / 0.5)
    ground = 1430
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(70, ground); cr.line_to(1010, ground); cr.stroke(); cr.restore()
    op = ease_io((lt - 0.8) / 0.8)
    S = 300  # px / m
    w1, w2, h = 0.85 * S, 0.7 * S, 560
    c1, c2 = 300, 790
    q0 = ease((lt - 0.3) / 0.4)
    label(cr, "Phòng ngủ", c1, ground - h - 110, INK, size=48, alpha=q0)
    label(cr, "WC", c2, ground - h - 110, INK, size=48, alpha=q0)
    door_elev(cr, c1, ground, w1, h, op, alpha=pa)
    door_elev(cr, c2, ground, w2, h, op, alpha=pa)
    # kích thước thông thủy (lọt lòng khung)
    q1 = ease((lt - 1.7) / 0.5); q2 = ease((lt - 2.3) / 0.5)
    yd = ground - h * 0.3
    dim(cr, c1 - w1 / 2, yd, c1 + w1 / 2, yd, GREEN, p=q1)
    label(cr, "0,8–0,9 m", c1, ground + 24, GREEN, size=50, alpha=q1)
    dim(cr, c2 - w2 / 2, yd, c2 + w2 / 2, yd, BLUE, p=q2)
    label(cr, "~0,7 m", c2, ground + 24, BLUE, size=50, alpha=q2)
    fix_chip(cr, lt, 3.4, "Đo lọt lòng khung, không tính khung")


def scene_route(cr, lt, d):
    lesson_header(cr, lt, 3, "Tính đường vận chuyển", "Tủ, giường, máy giặt đi lối nào vào phòng?", label="3/3")
    pa = ease(lt / 0.5)
    X0, X1, Y0, Y1 = 130, 950, 790, 1440
    cx0, cx1 = 470, 610          # hành lang giữa
    ym = 1110                    # vách ngăn phòng trên/dưới
    T = 18
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(X0, Y0, X1 - X0, Y1 - Y0); cr.fill(); cr.restore()
    # tường ngoài (chừa lối vào dưới hành lang)
    wall(cr, X0 - T, Y0 - T, X1 + T, Y0, alpha=pa)
    wall(cr, X0 - T, Y0 - T, X0, Y1 + T, alpha=pa); wall(cr, X1, Y0 - T, X1 + T, Y1 + T, alpha=pa)
    wall(cr, X0 - T, Y1, cx0, Y1 + T, alpha=pa); wall(cr, cx1, Y1, X1 + T, Y1 + T, alpha=pa)
    # tường hành lang có ô cửa
    for a, b in [(Y0, 880), (1000, 1240), (1340, Y1)]:
        wall(cr, cx0 - T / 2, a, cx0 + T / 2, b, alpha=pa)
    for a, b in [(Y0, 880), (1000, 1240), (1340, Y1)]:
        wall(cr, cx1 - T / 2, a, cx1 + T / 2, b, alpha=pa)
    wall(cr, X0, ym - T / 2, cx0, ym + T / 2, alpha=pa); wall(cr, cx1, ym - T / 2, X1, ym + T / 2, alpha=pa)
    q = ease((lt - 0.3) / 0.4)
    label(cr, "Bếp", (X0 + cx0) / 2, Y0 + 40, GREY, size=40, alpha=q, font=F_BOLD)
    label(cr, "Giặt", (cx1 + X1) / 2, Y0 + 40, GREY, size=40, alpha=q, font=F_BOLD)
    label(cr, "Phòng ngủ", (cx1 + X1) / 2, Y1 - 80, GREY, size=40, alpha=q, font=F_BOLD)
    label(cr, "Phòng khách", (X0 + cx0) / 2, Y1 - 80, GREY, size=40, alpha=q, font=F_BOLD)
    label(cr, "Lối vào", (cx0 + cx1) / 2, Y1 + 30, INK, size=36, alpha=q, font=F_BOLD)
    mx = (cx0 + cx1) / 2
    routes = [("Tủ lạnh", [(mx, Y1 + 10), (mx, 940), ((X0 + cx0) / 2, 940), ((X0 + cx0) / 2, 1010)], 0.7),
              ("Máy giặt", [(mx, Y1 + 10), (mx, 940), ((cx1 + X1) / 2, 940), ((cx1 + X1) / 2, 1010)], 1.6),
              ("Giường", [(mx, Y1 + 10), (mx, 1290), ((cx1 + X1) / 2, 1290), ((cx1 + X1) / 2, 1250)], 2.5)]
    for name, pts, st in routes:
        p = ease_io((lt - st) / 1.0)
        if p <= 0: continue
        done = p >= 1
        end = dashed_path(cr, pts, p, GREEN if done else BLUE, alpha=pa)
        item_icon(cr, name, end[0], end[1], GREEN if done else BLUE, alpha=pa)
        if done:
            tick_ok(cr, end[0] + 120, end[1] - 6, 18, alpha=ease((lt - st - 1.0) / 0.3))
    fix_chip(cr, lt, 3.6, "Vẽ đường đi của đồ to từ bản vẽ")


SCENES = [(scene_hook, 3.0), (scene_corridor, 5.0), (scene_doors, 5.0), (scene_route, 5.0),
          (make_outro("Cửa nhà bạn rộng", "bao nhiêu?", "Comment số đo nhé"), 2.5)]
POPS = [(1.1, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.6, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
