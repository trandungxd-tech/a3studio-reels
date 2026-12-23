"""Reel 09 - Phòng ngủ bao nhiêu m² là đủ?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WOOD = (0.80, 0.66, 0.48)
LINEN = (1.0, 1.0, 1.0)

# ---------- helpers (mặt bằng nhìn từ trên xuống) ----------
def dim(cr, x1, y1, x2, y2, color, p=1.0, width=6, tick=18, alpha=1.0):
    if p <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang), math.cos(ang)
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(ex, ey); cr.stroke()
    for (px, py) in ((x1, y1), (ex, ey)):
        cr.move_to(px - nx * tick, py - ny * tick); cr.line_to(px + nx * tick, py + ny * tick)
    cr.stroke(); cr.restore()

def walls(cr, x, y, w, h, alpha=1.0, color=INK, width=16, dash=None, sides="tlrb"):
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_join(cairo.LINE_JOIN_MITER)
    if dash: cr.set_dash(dash)
    if sides == "tlrb":
        cr.rectangle(x, y, w, h); cr.stroke()
    else:
        pts = {"t": ((x, y), (x + w, y)), "b": ((x, y + h), (x + w, y + h)),
               "l": ((x, y), (x, y + h)), "r": ((x + w, y), (x + w, y + h))}
        for s in sides:
            a, b = pts[s]; cr.move_to(*a); cr.line_to(*b)
        cr.stroke()
    cr.restore()

def bed(cr, x, y, w, h, alpha=1.0, color=INK):
    """Giường nhìn từ trên: đầu giường ở cạnh trên (y)."""
    cr.save()
    cr.set_source_rgba(*LINEN, alpha); rrect(cr, x, y, w, h, 18); cr.fill()
    cr.set_source_rgba(*color, alpha); cr.set_line_width(8); rrect(cr, x, y, w, h, 18); cr.stroke()
    # headboard
    cr.rectangle(x, y, w, 0.06 * h); cr.fill()
    # pillows
    pw = w * 0.38; ph = h * 0.13
    cr.set_line_width(6)
    for px in (x + w * 0.07, x + w * 0.55):
        rrect(cr, px, y + 0.10 * h, pw, ph, 14); cr.stroke()
    # blanket fold
    cr.set_source_rgba(*BLUE, 0.22 * alpha); cr.rectangle(x + 4, y + 0.36 * h, w - 8, h * 0.64 - 4); cr.fill()
    cr.set_source_rgba(*color, alpha); cr.set_line_width(6)
    cr.move_to(x, y + 0.36 * h); cr.line_to(x + w, y + 0.36 * h); cr.stroke()
    cr.restore()

def person(cr, x, y, S, ang=0.0, alpha=1.0, color=INK):
    """Người nhìn từ trên: vai ~45 cm, đầu tròn. ang = hướng nhìn."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*color, alpha)
    cr.save(); cr.scale(22.5 * S, 12 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*YEL, alpha); cr.arc(0, 0, 9 * S, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*color, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()

def wardrobe(cr, x, y, w, d, S, openp=0.0, alpha=1.0, door_col=INK, n=4):
    """Tủ áo sát tường dưới; mặt trước ở cạnh trên (y). Cánh mở lên trên theo openp."""
    cr.save()
    cr.set_source_rgba(*WOOD, 0.6 * alpha); cr.rectangle(x, y, w, d); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.rectangle(x, y, w, d); cr.stroke()
    cr.set_line_width(4)
    cr.move_to(x + 10, y + d * 0.5); cr.line_to(x + w - 10, y + d * 0.5); cr.stroke()  # thanh treo
    dw = w / n
    for i in range(n):
        left = (i % 2 == 0)
        hx = x + i * dw if left else x + (i + 1) * dw
        a = openp * math.pi / 2
        if openp > 0:
            cr.set_source_rgba(*door_col, 0.35 * alpha); cr.set_line_width(4); cr.set_dash([14, 10])
            if left: cr.arc_negative(hx, y, dw, 0, -a)
            else: cr.arc(hx, y, dw, math.pi, math.pi + a)
            cr.stroke(); cr.set_dash([])
        ex = hx + (dw * math.cos(a) if left else -dw * math.cos(a))
        ey = y - dw * math.sin(a)
        cr.set_source_rgba(*door_col, alpha); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(hx, y); cr.line_to(ex, ey); cr.stroke()
    cr.restore()

def bad_x(cr, x, y, r, alpha=1.0):
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def tick_ok(cr, x, y, r, alpha=1.0):
    cr.save(); cr.set_source_rgba(*GREEN, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - r, y); cr.line_to(x - r * 0.3, y + r * 0.7); cr.line_to(x + r, y - r * 0.7); cr.stroke(); cr.restore()

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Phòng ngủ to", F_BLACK, 120, INK)
    s2 = text_surf("không bằng", F_SERIF, 84, INK, serif_w=b"Bold")
    s3 = text_surf("phòng ngủ đúng.", F_BLACK, 112, INK)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 280 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.6) / 0.35); draw_text(cr, s2, 80, 440 + 40 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.2) / 0.45)
    if lt > 1.2:
        highlight(cr, 80, 590, s3.get_width() - 8, 112, ease((lt - 1.6) / 0.4))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 570 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # mặt bằng: phòng rộng thênh thang co lại vừa khít giường + tủ
    S = 2.0
    cx = 540
    bw, bh = 180 * S, 200 * S
    by = 850
    fit = ease_io((lt - 1.4) / 1.0)
    pa = ease(lt / 0.5)
    big_w, big_h = 880, 680
    fit_w, fit_h = 330 * S, 330 * S
    rw, rh = lerp(big_w, fit_w, fit), lerp(big_h, fit_h, fit)
    rx, ry = cx - rw / 2, by - 30
    col = lerpc(RED, GREEN, fit)
    bed(cr, cx - bw / 2, by, bw, bh, alpha=pa)
    wy = by + bh + 90 * S * lerp(1.8, 1.0, fit)
    wardrobe(cr, cx - 90 * S, min(wy, ry + rh - 60 * S), 180 * S, 60 * S - 8, S, alpha=pa)
    walls(cr, rx, ry, rw, rh, alpha=pa, color=col, width=14, dash=None if fit > 0.5 else [30, 18])
    if 0.3 < lt < 1.9:
        q = ease((lt - 0.3) / 0.3) * (1 - ease((lt - 1.5) / 0.3))
        draw_text(cr, text_surf("thừa, phí", F_BLACK, 52, RED), rx + rw - 30, ry + 30, anchor="tr", alpha=q)
    if lt > 2.3:
        tick_ok(cr, rx + rw - 60, ry + 60, 30, alpha=ease((lt - 2.3) / 0.3))

def scene_aisle(cr, lt, d):
    lesson_header(cr, lt, 1, "Lối đi quanh giường", "Tối thiểu ~60 cm.", label="1/3")
    S = 2.4
    bw, bh = 180 * S, 200 * S
    bx, by = 540 - bw / 2, 680
    fix = ease_io((lt - 1.7) / 0.9)
    aisle = lerp(25, 60, fix) * S
    rx, rw = bx - aisle, bw + 2 * aisle
    ry, rh = by, bh + aisle
    pa = ease(lt / 0.5)
    col = lerpc(RED, INK, fix)
    # vùng lối đi
    cr.save(); cr.set_source_rgba(*lerpc(RED, BLUE, fix), 0.12 * pa)
    cr.rectangle(rx, ry, rw, rh); cr.fill(); cr.restore()
    bed(cr, bx, by, bw, bh, alpha=pa)
    walls(cr, rx, ry, rw, rh, alpha=pa, color=col, width=16)
    # người đi quanh giường trong lối đi: trái -> chân giường -> phải
    path = [(rx + aisle / 2, by + 120), (rx + aisle / 2, by + bh + aisle / 2),
            (rx + rw - aisle / 2, by + bh + aisle / 2), (rx + rw - aisle / 2, by + 120)]
    segs = [math.dist(path[i], path[i + 1]) for i in range(3)]
    L = sum(segs)
    if lt < 1.7:
        u = 0.18 + 0.03 * math.sin(lt * 18) * ease((lt - 0.6) / 0.3)  # kẹt, lắc lư
    else:
        u = ((lt - 1.7) * 0.32 + 0.18) % 1.0
    dist = u * L; i = 0
    while i < 2 and dist > segs[i]: dist -= segs[i]; i += 1
    f = dist / segs[i]
    px, py = lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f)
    ang = math.atan2(path[i + 1][1] - path[i][1], path[i + 1][0] - path[i][0]) + math.pi / 2
    person(cr, px, py, S, ang=ang, alpha=pa)
    if lt < 2.0:
        q = ease((lt - 0.7) / 0.3) * (1 - ease((lt - 1.7) / 0.3))
        # đụng tường + chân giường
        for k in range(3):
            a = 0.5 + 0.5 * math.sin(lt * 14 + k)
            cr.set_source_rgba(*RED, q * a); cr.set_line_width(7)
            cr.arc(px, py, 70 + k * 22, math.pi * 0.8, math.pi * 1.2); cr.stroke()
        draw_text(cr, text_surf("Quá hẹp → đi nghiêng người", F_BLACK, 50, RED), 540, by + bh + aisle + 50, anchor="tc", alpha=q)
    # kích thước
    pd = ease((lt - 2.4) / 0.4)
    if pd > 0:
        yy = by + 70
        dim(cr, rx + 8, yy, bx - 4, yy, BLUE, pd)
        dim(cr, bx + bw + 4, yy, rx + rw - 8, yy, BLUE, pd)
        dim(cr, 540 + 120, by + bh + 4, 540 + 120, ry + rh - 8, BLUE, pd)
        s = text_surf("≥60 cm", F_BLACK, 34, BLUE)
        for (tx, ty, an) in ((rx + aisle / 2, yy + 34, "tc"), (rx + rw - aisle / 2, yy + 34, "tc")):
            draw_text(cr, s, tx, ty, anchor=an, alpha=pd)
        s2 = text_surf("≥ 60 cm", F_BLACK, 44, BLUE)
        highlight(cr, 540 + 140, by + bh + aisle / 2 - 24, s2.get_width() - 8, 48, ease((lt - 2.7) / 0.4), alpha=pd)
        draw_text(cr, s2, 540 + 140, by + bh + aisle / 2, anchor="ml", alpha=pd)
    fix_chip(cr, lt, 3.5, "Lối đi quanh giường tối thiểu ~60 cm")

def scene_wardrobe(cr, lt, d):
    lesson_header(cr, lt, 2, "Trước tủ áo ~90 cm", "Chừa chỗ mở cánh, đứng thay đồ.", label="2/3")
    S = 3.0
    ww, wd = 180 * S, 60 * S
    wx = 540 - ww / 2
    back_wall = 1470
    wy = back_wall - wd
    fix = ease_io((lt - 2.0) / 0.9)
    gap = lerp(40, 90, fix) * S
    pa = ease(lt / 0.5)
    # tường
    walls(cr, 110, 620, 860, back_wall - 620, alpha=pa, width=16, sides="lrb")
    # giường (chân giường) phía trên
    bw = 180 * S
    bfoot = wy - gap
    cr.save(); cr.rectangle(110, 620, 860, back_wall - 620); cr.clip()
    bed(cr, 540 - bw / 2, bfoot - 200 * S, bw, 200 * S, alpha=pa)
    cr.restore()
    # vùng trước tủ
    cr.save(); cr.set_source_rgba(*lerpc(RED, BLUE, fix), 0.14 * pa); cr.rectangle(wx, bfoot, ww, gap); cr.fill(); cr.restore()
    # cánh tủ mở
    if lt < 2.0:
        op = ease((lt - 0.7) / 0.5)
        op = min(op, 0.62 + 0.04 * math.sin(lt * 20) if lt > 1.2 else op)
    else:
        op = lerp(0.65, 1.0, ease((lt - 2.5) / 0.5))
    hit = lt < 2.2 and lt > 1.1
    wardrobe(cr, wx, wy, ww, wd, S, openp=op, alpha=pa, door_col=RED if hit else INK)
    if hit:
        q = ease((lt - 1.1) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        bad_x(cr, wx + 135, bfoot + 10, 26, alpha=q)
        bad_x(cr, wx + ww - 135, bfoot + 10, 26, alpha=q)
        draw_text(cr, text_surf("Cánh tủ vướng giường", F_BLACK, 50, RED), 540, bfoot - 130, anchor="mc", alpha=q)
    # người đứng thay đồ
    pp = ease((lt - 3.0) / 0.4)
    if pp > 0:
        sway = 6 * math.sin(lt * 3)
        person(cr, 540 + sway, wy - 50 * S, S, ang=math.pi, alpha=pp)
    # kích thước
    pd = ease((lt - 2.6) / 0.4)
    if pd > 0:
        dx = wx - 50
        dim(cr, dx, wy, dx, bfoot, BLUE, pd)
        s = text_surf("~90 cm", F_BLACK, 52, BLUE)
        tx = 140
        highlight(cr, tx, (wy + bfoot) / 2 - 30, s.get_width() - 8, 58, ease((lt - 2.9) / 0.4), alpha=pd)
        draw_text(cr, s, tx, (wy + bfoot) / 2, anchor="ml", alpha=pd)
    draw_text(cr, text_surf("TỦ ÁO", F_BLACK, 40, INK), 540, wy + wd / 2 + 26, anchor="tc", alpha=pa * 0.8)
    fix_chip(cr, lt, 3.6, "Trước tủ áo chừa ~90 cm")

def scene_room(cr, lt, d):
    lesson_header(cr, lt, 3, "~3,3 × 3,6 m là thoải mái", "Giường 1m8 + lối đi + tủ áo.", label="3/3")
    S = 2.15
    RW, RH = 330 * S, 360 * S
    rx, ry = 540 - RW / 2, 700
    pr = ease(lt / 0.5)
    walls(cr, rx, ry, RW, RH, alpha=pr, width=16)
    # cửa phòng
    cr.save(); cr.set_source_rgba(*PAPER, pr); cr.rectangle(rx + RW - 8 - 90 * S, ry + RH - 10, 80 * S, 20); cr.fill(); cr.restore()
    # các món xuất hiện dần
    bw, bh = 180 * S, 200 * S
    bx, by = 540 - bw / 2, ry + 8
    pb = ease((lt - 0.4) / 0.4)
    pa_ = ease((lt - 0.9) / 0.4)
    pw = ease((lt - 1.4) / 0.4)
    pf = ease((lt - 1.9) / 0.4)
    # lối đi
    if pa_ > 0:
        cr.save(); cr.set_source_rgba(*BLUE, 0.12 * pa_)
        cr.rectangle(rx + 8, by, bx - rx - 8, bh); cr.rectangle(bx + bw, by, rx + RW - 8 - bx - bw, bh); cr.fill(); cr.restore()
        draw_text(cr, text_surf("lối đi", F_BOLD, 32, BLUE), (rx + bx) / 2, by + bh / 2, anchor="mc", alpha=pa_)
        draw_text(cr, text_surf("lối đi", F_BOLD, 32, BLUE), (bx + bw + rx + RW) / 2, by + bh / 2, anchor="mc", alpha=pa_)
    bed(cr, bx, by + 60 * (1 - pb), bw, bh, alpha=pb)
    if pb > 0:
        draw_text(cr, text_surf("Giường 1m8", F_BLACK, 40, INK), 540, by + bh * 0.68, anchor="mc", alpha=pb)
    # tủ áo ở chân giường, sát tường dưới
    ww, wd = 180 * S, 60 * S - 8
    wy = ry + RH - 8 - wd
    if pw > 0:
        wardrobe(cr, 540 - ww / 2, wy + 40 * (1 - pw), ww, wd, S, alpha=pw)
        draw_text(cr, text_surf("Tủ áo", F_BLACK, 34, INK), 540, wy + wd / 2 + 4, anchor="mc", alpha=pw)
    if pf > 0:
        cr.save(); cr.set_source_rgba(*BLUE, 0.12 * pf); cr.rectangle(540 - ww / 2, by + bh, ww, wy - by - bh); cr.fill(); cr.restore()
    # kích thước tổng
    pd = ease((lt - 2.4) / 0.5)
    if pd > 0:
        dim(cr, rx, ry - 44, rx + RW, ry - 44, GREEN, pd, width=7)
        s = text_surf("3,3 m", F_BLACK, 50, GREEN)
        draw_text(cr, s, 540, ry - 64, anchor="bc", alpha=pd)
        dim(cr, rx - 44, ry, rx - 44, ry + RH, GREEN, pd, width=7)
        s2 = text_surf("3,6 m", F_BLACK, 50, GREEN)
        cr.save(); cr.translate(rx - 70, ry + RH / 2); cr.rotate(-math.pi / 2)
        draw_text(cr, s2, 0, 0, anchor="bc", alpha=pd); cr.restore()
    # nhịp "vừa khít"
    if lt > 3.0:
        k = ease((lt - 3.0) / 0.5)
        pulse = 0.5 + 0.5 * math.sin((lt - 3.0) * 6)
        walls(cr, rx, ry, RW, RH, alpha=k * (0.4 + 0.6 * pulse), color=GREEN, width=16)
    fix_chip(cr, lt, 3.5, "Giường 1m8 + lối đi + tủ: ~3,3 × 3,6 m")


SCENES = [(scene_hook, 3.0), (scene_aisle, 5.0), (scene_wardrobe, 5.0), (scene_room, 5.0),
          (make_outro("Phòng ngủ bạn", "rộng mấy mét?", "Comment kích thước nhé"), 2.5)]
POPS = [(1.2, 660), (3.0 + 3.5, 990), (8.0 + 3.6, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
