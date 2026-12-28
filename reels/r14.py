"""Reel 14 - Bàn ăn bao nhiêu chỗ ngồi là vừa?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WOOD = (0.80, 0.66, 0.48)
CHAIR = (0.55, 0.42, 0.30)
FLOOR = (0.93, 0.89, 0.81)

# ---------- helpers (mặt bằng nhìn từ trên xuống) ----------
def dim(cr, x1, y1, x2, y2, color, p=1.0, width=6, tick=18, alpha=1.0):
    if p <= 0 or alpha <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang), math.cos(ang)
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(ex, ey); cr.stroke()
    for (px, py) in ((x1, y1), (ex, ey)):
        cr.move_to(px - nx * tick, py - ny * tick); cr.line_to(px + nx * tick, py + ny * tick)
    cr.stroke(); cr.restore()

def table(cr, x, y, w, h, alpha=1.0, edge=INK):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*WOOD, alpha); rrect(cr, x, y, w, h, 14); cr.fill()
    cr.set_source_rgba(*edge, alpha); cr.set_line_width(8); rrect(cr, x, y, w, h, 14); cr.stroke(); cr.restore()

def chair(cr, cx, cy, s, ang=0.0, alpha=1.0, col=CHAIR):
    """Ghế nhìn từ trên, tựa lưng ở phía ngược hướng ang (ang = hướng mặt người ngồi)."""
    if alpha <= 0: return
    cr.save(); cr.translate(cx, cy); cr.rotate(ang)
    cr.set_source_rgba(1, 1, 1, alpha); rrect(cr, -s / 2, -s / 2, s, s, 10); cr.fill_preserve()
    cr.set_source_rgba(*col, alpha); cr.set_line_width(6); cr.stroke()
    cr.rectangle(-s / 2, -s / 2 - 4, s, 12); cr.fill()   # tựa lưng (phía -y)
    cr.restore()

def person(cr, x, y, S, ang=0.0, alpha=1.0, color=INK, body=YEL):
    """Người nhìn từ trên: vai ~45 cm. ang: hướng nhìn (0 = nhìn xuống +y)."""
    if alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*color, alpha)
    cr.save(); cr.scale(22.5 * S, 11 * S); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*body, alpha); cr.arc(0, 0, 9 * S, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*color, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def tick_ok(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*GREEN, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - r, y); cr.line_to(x - r * 0.3, y + r * 0.7); cr.line_to(x + r, y - r * 0.7); cr.stroke(); cr.restore()

def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Bàn ăn 6 người", F_BLACK, 116, INK)
    s2 = text_surf("mà ngồi 4", F_SERIF, 88, INK, serif_w=b"Bold")
    s3 = text_surf("đã chật?", F_BLACK, 132, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 260 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 420 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.1) / 0.45)
    if lt > 1.1:
        highlight(cr, 80, 570, s3.get_width() - 8, 124, ease((lt - 1.4) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 556 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # bàn nhỏ, 4 người chen nhau
    pa = ease((lt - 0.2) / 0.5)
    S = 2.6
    tx, ty, tw, th = 540 - 60 * S, 1110 - 45 * S, 120 * S, 90 * S
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); rrect(cr, 120, 820, 840, 620, 24); cr.fill(); cr.restore()
    table(cr, tx, ty, tw, th, alpha=pa)
    label(cr, "6 người", 540, 1110 - 28, INK, size=52, alpha=pa)
    squeeze = ease((lt - 1.0) / 0.6)
    shake = 6 * math.sin(lt * 30) * squeeze
    for k, (dx, side) in enumerate([(-0.28, -1), (0.28, -1), (-0.28, 1), (0.28, 1)]):
        px = 540 + dx * tw * lerp(1.5, 1.0, squeeze) + shake * (1 if k % 2 else -1)
        py = 1110 + side * (th / 2 + 28 * S)
        ang = 0 if side < 0 else math.pi
        chair(cr, px, py + side * 4, 44 * S, ang=ang, alpha=pa)
        person(cr, px, py, S, ang=ang, alpha=pa, body=lerpc(YEL, RED, squeeze))
    # va chạm khuỷu tay
    if lt > 1.6:
        q = ease((lt - 1.6) / 0.3)
        for side in (-1, 1):
            yy = 1110 + side * (th / 2 + 28 * S)
            draw_text(cr, text_surf("!", F_BLACK, 96, RED), 540, yy - 50, anchor="tc", alpha=q, scale=0.8 + 0.2 * math.sin(lt * 10))

def scene_width(cr, lt, d):
    lesson_header(cr, lt, 1, "Mỗi người ~60 cm", "Chiều ngang mặt bàn cho một chỗ ngồi.", label="1/3")
    pa = ease(lt / 0.5)
    S = 4.0
    tx, ty = 540 - 120 * S, 900          # bàn dài 240 cm vẽ một đoạn, nhìn từ trên
    tw, th = 240 * S, 60 * S
    # mặt bàn (một cạnh dài)
    table(cr, tx, ty, tw, th, alpha=pa)
    # trước: chỗ ngồi hẹp, người chen; sau: các ô 60 cm
    fix = ease_io((lt - 2.0) / 0.7)
    n_bad, n_ok = 5, 4
    slot_bad = tw / n_bad; slot_ok = 60 * S
    ycs = ty + th + 34 * S
    if fix < 1:
        for i in range(n_bad):
            px = tx + slot_bad * (i + 0.5)
            chair(cr, px, ycs + 4, 40 * S * 0.8, ang=math.pi, alpha=pa * (1 - fix))
            person(cr, px, ycs, S * 0.85, ang=math.pi, alpha=pa * (1 - fix), body=RED)
        if 0.8 < lt < 2.2:
            q = ease((lt - 0.8) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
            for i in range(1, n_bad):
                bad_x(cr, tx + slot_bad * i, ycs - 60, 18, alpha=q)
            label(cr, "Khuỷu tay va nhau", W / 2, ycs + 120, RED, size=54, alpha=q)
    if fix > 0:
        x0 = tx + (tw - n_ok * slot_ok) / 2
        for i in range(n_ok):
            px = x0 + slot_ok * (i + 0.5)
            q = ease((fix - i * 0.15) / 0.5)
            cr.save(); cr.set_source_rgba(*GREEN, 0.10 * q); cr.rectangle(x0 + slot_ok * i + 4, ty + 4, slot_ok - 8, th - 8); cr.fill(); cr.restore()
            chair(cr, px, ycs + 4, 44 * S * 0.8, ang=math.pi, alpha=pa * q)
            person(cr, px, ycs, S * 0.85, ang=math.pi, alpha=pa * q)
            cr.save(); cr.set_source_rgba(*INK, 0.5 * q); cr.set_line_width(4); cr.set_dash([10, 8])
            cr.move_to(x0 + slot_ok * i, ty - 10); cr.line_to(x0 + slot_ok * i, ty + th + 10); cr.stroke(); cr.restore()
        cr.save(); cr.set_source_rgba(*INK, 0.5 * fix); cr.set_line_width(4); cr.set_dash([10, 8])
        cr.move_to(x0 + slot_ok * n_ok, ty - 10); cr.line_to(x0 + slot_ok * n_ok, ty + th + 10); cr.stroke(); cr.restore()
        q = ease((lt - 2.7) / 0.4)
        dim(cr, x0 + slot_ok, ty - 50, x0 + slot_ok * 2, ty - 50, GREEN, p=q)
        label(cr, "~60 cm", x0 + slot_ok * 1.5, ty - 130, GREEN, size=60, alpha=q)
        label(cr, "Ăn thoải mái", W / 2, ycs + 120, GREEN, size=54, alpha=q)
    fix_chip(cr, lt, 3.4, "Mỗi chỗ ngồi ~60 cm mặt bàn")

def scene_back(cr, lt, d):
    lesson_header(cr, lt, 2, "Sau ghế ~75–90 cm", "Chừa sau lưng ghế để kéo ghế ra, đi lại.", label="2/3")
    pa = ease(lt / 0.5)
    S = 3.2
    fix = ease_io((lt - 2.0) / 0.8)
    tx, tw, th = 140, 800, 80 * S * 0.9
    ty = 880
    chair_d = 44 * S
    # tường phía sau ghế: lúc đầu sát, sau lùi ra 75–90 cm
    edge = ty + th
    gap_bad, gap_ok = 45, 85
    wall_y = edge + lerp(gap_bad, gap_ok, fix) * S
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(100, ty - 40, 880, wall_y - ty + 40); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.rectangle(80, wall_y, 920, 22); cr.fill(); cr.restore()
    label(cr, "Tường", 920, wall_y + 34, GREY, size=40, anchor="tr", alpha=pa, font=F_BOLD)
    table(cr, tx, ty, tw, th, alpha=pa)
    # kéo ghế ra
    pull = ease((lt - 0.8) / 0.6) if lt < 2.0 else ease((lt - 3.0) / 0.6)
    max_pull = (wall_y - edge - chair_d) / S
    want = 35
    real = min(want, max_pull) if fix < 0.5 else want
    for i, px in enumerate([560, 800]):
        off = (real * pull * S) if i == 0 else 0
        cy = edge + chair_d / 2 - 14 + off
        chair(cr, px, cy, chair_d * 0.85, ang=math.pi, alpha=pa)
        if i == 0 and fix > 0.5:
            person(cr, px, cy - 10, S * 0.8, ang=math.pi, alpha=pa * ease((lt - 3.4) / 0.3))
    if fix < 0.5:
        if lt > 1.2:
            q = ease((lt - 1.2) / 0.3) * (1 - ease((lt - 1.9) / 0.2))
            bad_x(cr, 560, wall_y - 10, 30, alpha=q)
            label(cr, "Kẹt tường, không ra được", W / 2, wall_y + 100, RED, size=52, alpha=q)
    else:
        q = ease((lt - 2.7) / 0.4)
        dim(cr, 180, edge + 8, 180, wall_y - 4, GREEN, p=q)
        label(cr, "~75–90 cm", 205, (edge + wall_y) / 2 - 28, GREEN, size=48, anchor="tl", alpha=q)
        # lối đi sau lưng ghế
        if lt > 3.0:
            q4 = ease((lt - 3.0) / 0.4)
            yy = wall_y - 48
            arrow(cr, 970, yy, 690, yy, BLUE, width=10, head=28, alpha=q4)
            label(cr, "Đi lại", 960, yy - 70, BLUE, size=46, anchor="tr", alpha=q4)
    fix_chip(cr, lt, 3.4, "Sau lưng ghế chừa ~75–90 cm")

def scene_room(cr, lt, d):
    lesson_header(cr, lt, 3, "Bàn 6 người ~1,6–1,8 m", "Nên phòng ăn cần rộng ≥ ~3 m.", label="3/3")
    pa = ease(lt / 0.5)
    S = 2.8
    cx, cy = 540, 1060
    tl, tw = 170 * S, 90 * S          # bàn dọc: dài theo trục y
    tx, ty = cx - tw / 2, cy - tl / 2
    roomw = 300 * S
    rx = cx - roomw / 2
    # phòng
    pr = ease((lt - 1.8) / 0.6)
    if pr > 0:
        cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pr); cr.rectangle(rx, ty - 70, roomw, tl + 140); cr.fill()
        cr.set_source_rgba(*INK, pr); cr.set_line_width(16)
        cr.move_to(rx, ty - 70); cr.line_to(rx, ty + tl + 70); cr.move_to(rx + roomw, ty - 70); cr.line_to(rx + roomw, ty + tl + 70); cr.stroke()
        cr.restore()
    table(cr, tx, ty, tw, tl, alpha=pa)
    # 6 ghế + người, 3 mỗi bên
    for k in range(6):
        side = -1 if k < 3 else 1
        j = k % 3
        q = ease((lt - 0.3 - k * 0.1) / 0.4)
        py = ty + tl * (j + 0.5) / 3
        px = cx + side * (tw / 2 + 26 * S)
        ang = -math.pi / 2 if side < 0 else math.pi / 2
        chair(cr, px + side * 4, py, 44 * S * 0.85, ang=ang, alpha=pa * q)
        person(cr, px, py, S * 0.8, ang=ang, alpha=pa * q)
    # kích thước dài bàn
    q1 = ease((lt - 1.0) / 0.5)
    dim(cr, tx + tw / 2, ty + 10, tx + tw / 2, ty + tl - 10, INK, p=q1, width=6)
    if q1 > 0:
        cr.save(); cr.translate(cx + 14, cy); cr.rotate(-math.pi / 2)
        draw_text(cr, text_surf("~1,6–1,8 m", F_BLACK, 50, INK), 0, 0, anchor="mc", alpha=q1); cr.restore()
    # kích thước rộng phòng
    q2 = ease((lt - 2.4) / 0.5)
    dim(cr, rx + 8, ty + tl + 110, rx + roomw - 8, ty + tl + 110, GREEN, p=q2)
    label(cr, "Phòng ăn rộng ≥ ~3 m", cx, ty + tl + 140, GREEN, size=56, alpha=q2)
    fix_chip(cr, lt, 3.4, "Chọn bàn trước, thiết kế phòng sau")


SCENES = [(scene_hook, 3.0), (scene_width, 5.0), (scene_back, 5.0), (scene_room, 5.0),
          (make_outro("Bàn ăn nhà bạn", "mấy chỗ?", "Comment số chỗ ngồi nhé"), 2.5)]
POPS = [(1.1, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
