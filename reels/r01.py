"""Reel 01 - Vì sao nhà phố nóng như lò? (mẫu tham chiếu phong cách)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Nhà bạn nóng", F_BLACK, 120, INK)
    s2 = text_surf("không phải do trời.", F_BLACK, 96, INK)
    s3 = text_surf("Mà do", F_SERIF, 92, INK, serif_w=b"Bold")
    s4 = text_surf("bản vẽ.", F_BLACK, 132, INK)
    p1 = ease(lt / 0.4); draw_text(cr, s1, 80, 620 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 780 + 50 * (1 - p2), alpha=p2)
    p3 = ease((lt - 1.5) / 0.4); draw_text(cr, s3, 80, 1010 + 40 * (1 - p3), alpha=p3)
    p4 = back((lt - 1.9) / 0.45)
    if lt > 1.9:
        highlight(cr, 80, 1145, s4.get_width() - 8, 120, ease((lt - 2.2) / 0.4))
        draw_text(cr, s4, 80 + s4.get_width() / 2, 1130 + s4.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p4)
    # little sun peeking
    sun(cr, 900, 470, 70 * ease(lt / 0.8), lt, alpha=0.95)

def scene_title(cr, lt, d):
    p = ease(lt / 0.45)
    s0 = text_surf("3", F_BLACK, 400, RED)
    draw_text(cr, s0, 80, 520 + 60 * (1 - p), alpha=p)
    s1 = text_surf("LỖI THIẾT KẾ", F_BLACK, 104, INK)
    p1 = ease((lt - 0.25) / 0.45); draw_text(cr, s1, 80, 1010 + 40 * (1 - p1), alpha=p1)
    s2 = text_surf("khiến nhà phố\nnóng như lò", F_SERIF, 84, INK, lh=1.2, serif_w=b"Bold")
    p2 = ease((lt - 0.6) / 0.45)
    highlight(cr, 80, 1257, 470, 86, ease((lt - 1.1) / 0.4), color=(1.0, 0.6, 0.45))
    draw_text(cr, s2, 80, 1150 + 40 * (1 - p2), alpha=p2)
    # thermometer
    tx, ty = 860, 640
    cr.set_source_rgb(*INK); rrect(cr, tx - 34, ty, 68, 520, 34); cr.fill()
    cr.set_source_rgb(*PAPER); rrect(cr, tx - 22, ty + 12, 44, 496, 22); cr.fill()
    lvl = ease_io((lt - 0.3) / 2.0)
    hh = 60 + 380 * lvl
    cr.set_source_rgb(*RED); rrect(cr, tx - 14, ty + 520 - 20 - hh, 28, hh, 14); cr.fill()
    cr.set_source_rgb(*INK); cr.arc(tx, ty + 560, 70, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*RED); cr.arc(tx, ty + 560, 52, 0, 2 * math.pi); cr.fill()
    deg = int(lerp(29, 39, lvl))
    draw_text(cr, text_surf(f"{deg}°C", F_BLACK, 56, INK), tx, ty - 30, anchor="bc")

def house_section(cr, x0, ground, w, fh, nf, roof_col, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(10)
    top = ground - fh * nf
    cr.rectangle(x0, top, w, fh * nf); cr.stroke()
    for i in range(1, nf):
        cr.rectangle(x0, ground - fh * i - 10, w, 20); cr.fill()
    cr.set_source_rgba(*roof_col, alpha); cr.rectangle(x0 - 20, top - 26, w + 40, 30); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x0 - 120, ground); cr.line_to(x0 + w + 120, ground); cr.stroke()
    # hatch ground
    cr.set_line_width(4)
    for i in range(-110, w + 120, 36):
        cr.move_to(x0 + i, ground + 4); cr.line_to(x0 + i - 24, ground + 30)
    cr.stroke(); cr.restore()
    return top

def scene_roof(cr, lt, d):
    lesson_header(cr, lt, 1, "Mái bê tông phẳng", "Hấp nắng cả ngày, đêm tỏa nhiệt ngược xuống phòng ngủ.")
    x0, ground, w, fh = 270, 1450, 540, 190
    heat = ease_io((lt - 1.0) / 2.0)
    night = ease_io((lt - 3.4) / 0.8) * (1 - ease_io((lt - 6.0) / 0.6))
    # night tint behind house
    if night > 0:
        cr.set_source_rgba(0.16, 0.2, 0.32, 0.10 * night); cr.paint()
        cr.set_source_rgba(1.0, 0.93, 0.6, night); cr.arc(860, 800, 46, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.88, 0.86, 0.82, night); cr.arc(888, 782, 40, 0, 2 * math.pi); cr.fill()
    day = 1 - night
    if lt < 6.0:
        sun(cr, 860, 800, 60, lt, alpha=day * ease(lt / 0.6))
    top = ground - fh * 3
    # sun rays hitting roof
    if lt > 0.8 and day > 0.05:
        for i in range(4):
            ph = (lt * 0.9 + i / 4) % 1
            sx, sy = 820, 860
            ex, ey = 340 + i * 140, top - 30
            px, py = lerp(sx, ex, ph), lerp(sy, ey, ph)
            arrow(cr, lerp(sx, ex, max(0, ph - 0.25)), lerp(sy, ey, max(0, ph - 0.25)), px, py, (0.96, 0.62, 0.1), width=8, head=24, alpha=day * 0.9)
    # top floor heat fill
    hot = heat * (0.35 + 0.5 * night)
    cr.set_source_rgba(*RED, 0.32 * hot); cr.rectangle(x0, top, w, fh - 10); cr.fill()
    roof_col = lerpc(INK, RED, heat)
    # fix: second roof layer
    fixp = ease((lt - 6.2) / 0.6)
    if fixp > 0:
        cool = fixp
        roof_col = lerpc(roof_col, INK, cool)
    house_section(cr, x0, ground, w, fh, 3, roof_col)
    # bed icon top floor
    cr.set_source_rgba(*INK, 0.8); rrect(cr, x0 + 60, top + fh - 70, 200, 40, 8); cr.fill(); rrect(cr, x0 + 60, top + fh - 105, 54, 40, 10); cr.fill()
    # night heat waves down
    if night > 0.05 and fixp < 1:
        for i in range(4):
            wavy_arrow(cr, x0 + 90 + i * 120, top + 6, top + 140, RED, lt * 6 + i, alpha=night * (1 - fixp))
    if lt > 3.6 and lt < 6.2:
        draw_text(cr, text_surf("Đêm vẫn nóng!", F_BLACK, 52, RED), x0 - 20, top - 60, anchor="bl", alpha=ease((lt - 3.8) / 0.4) * (1 - fixp))
    if fixp > 0:
        y2 = lerp(top - 220, top - 120, fixp)
        cr.set_source_rgba(*INK, fixp); cr.set_line_width(8)
        cr.move_to(x0 - 50, y2 + 30); cr.line_to(x0 + w / 2, y2 - 30); cr.line_to(x0 + w + 50, y2 + 30); cr.stroke()
        for px in (x0 + 20, x0 + w - 20):
            cr.move_to(px, top - 26); cr.line_to(px, y2 + 30 - abs(px - (x0 + w / 2)) / (w / 2 + 50) * 60 + 10); cr.stroke()
        # air flowing out of the gap
        for i in range(3):
            ph = (lt * 0.8 + i / 3) % 1
            arrow(cr, x0 + 80 + ph * 160, top - 60, x0 + 140 + ph * 160, top - 60, BLUE, width=7, head=20, alpha=fixp * (1 - ph))
            arrow(cr, x0 + w - 80 - ph * 160, top - 60, x0 + w - 140 - ph * 160, top - 60, BLUE, width=7, head=20, alpha=0)
        for side in (-1, 1):
            ph = (lt * 0.8) % 1
            bx = x0 - 30 if side < 0 else x0 + w + 30
            arrow(cr, bx - side * 10, top - 60, bx + side * (40 + 60 * ph), top - 60, BLUE, width=8, head=22, alpha=fixp * 0.9)
    fix_chip(cr, lt, 6.4, "Mái 2 lớp + lớp cách nhiệt")

def scene_west(cr, lt, d):
    lesson_header(cr, lt, 2, "Mặt tiền hướng Tây không che nắng", "Nắng chiều xiên thấp, chiếu thẳng vào kính.")
    # plan view
    cx, cy = 600, 1150
    hw, hh = 300, 360
    fins = ease((lt - 4.6) / 0.8)
    # compass
    draw_text(cr, text_surf("TÂY", F_BLACK, 40, GREY), 90, cy - 300, anchor="tl")
    draw_text(cr, text_surf("ĐÔNG", F_BLACK, 40, GREY), W - 90, cy - 300, anchor="tr")
    # sun low on west
    sp = ease(lt / 1.0)
    sun(cr, 150, cy - 160 + 60 * (1 - sp), 56, lt, alpha=sp)
    # house
    x0 = cx - hw / 2
    cr.set_source_rgba(*RED, 0.28 * ease_io((lt - 1.2) / 2.0) * (1 - 0.8 * fins)); cr.rectangle(x0, cy - hh / 2, hw, hh); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(14); cr.rectangle(x0, cy - hh / 2, hw, hh); cr.stroke()
    # glass on west facade
    cr.set_source_rgb(0.55, 0.78, 0.9); cr.rectangle(x0 - 9, cy - 120, 18, 240); cr.fill()
    draw_text(cr, text_surf("Kính", F_BOLD, 34, BLUE), x0 + 30, cy, anchor="ml")
    # rays
    if lt > 0.8:
        for i in range(5):
            yy = cy - 110 + i * 55
            ph = (lt * 1.1 + i * 0.21) % 1
            endx = lerp(x0 - 12, x0 - 120, fins)
            sx = 150
            px = lerp(sx + 60, endx, ph)
            arrow(cr, max(sx + 60, px - 90), lerp(cy - 140, yy, (max(sx + 60, px - 90) - sx) / (x0 - sx)), px, lerp(cy - 140, yy, (px - sx) / (x0 - sx)), (0.96, 0.62, 0.1), width=8, head=24, alpha=0.9)
    # fins
    if fins > 0:
        for i in range(7):
            yy = cy - 150 + i * 50
            ff = ease((lt - 4.6 - i * 0.06) / 0.4)
            cr.save(); cr.translate(x0 - 70, yy); cr.rotate(-0.6)
            cr.set_source_rgba(*INK, ff); cr.rectangle(-40 * ff, -6, 80 * ff, 12); cr.fill(); cr.restore()
        cr.set_source_rgba(*INK, fins * 0.5); cr.set_line_width(4); cr.move_to(x0 - 70, cy - 170); cr.line_to(x0 - 70, cy + 170); cr.stroke()
        draw_text(cr, text_surf("Lam đứng", F_BOLD, 34, INK), x0 - 70, cy + 200, anchor="tc", alpha=fins)
    # thermometer readout
    lvl = ease_io((lt - 1.2) / 2.0) * (1 - 0.7 * fins)
    deg = lerp(28, 37, lvl)
    col = lerpc(INK, RED, lvl)
    draw_text(cr, text_surf("Trong nhà", F_MED, 34, GREY), cx, cy + hh / 2 + 40, anchor="tc")
    draw_text(cr, text_surf(f"{deg:.0f}°C", F_BLACK, 84, col), cx, cy + hh / 2 + 86, anchor="tc")
    fix_chip(cr, lt, 5.2, "Lam đứng / lớp vỏ thứ 2 đặt ngoài kính")

def scene_wind(cr, lt, d):
    lesson_header(cr, lt, 3, "Nhà ống kín hai đầu", "Gió vào được mà không có lối ra.")
    x0, ground, w, fh = 170, 1420, 740, 230
    top = ground - fh * 2
    fixp = ease((lt - 4.2) / 0.7)
    # stale air tint
    cr.set_source_rgba(*RED, 0.18 * ease_io((lt - 1.0) / 1.5) * (1 - fixp)); cr.rectangle(x0, top, w, fh * 2); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(10)
    # walls with openings
    # left (front) wall: opening on each floor
    for f in range(2):
        yb = ground - f * fh
        cr.move_to(x0, yb); cr.line_to(x0, yb - 60); cr.stroke()
        cr.move_to(x0, yb - 170); cr.line_to(x0, yb - fh); cr.stroke()
    # right (back) wall closed, opens with fix
    for f in range(2):
        yb = ground - f * fh
        if fixp > 0:
            cr.move_to(x0 + w, yb); cr.line_to(x0 + w, yb - 60); cr.stroke()
            cr.move_to(x0 + w, yb - 60 - 110 * (1 - fixp)); cr.line_to(x0 + w, yb - fh); cr.stroke()
        else:
            cr.move_to(x0 + w, yb); cr.line_to(x0 + w, yb - fh); cr.stroke()
    # slabs (with lightwell gap when fixed)
    wx = x0 + w * 0.5; ww = 110
    gap = ww * fixp
    for yy in (ground - fh, top):
        cr.rectangle(x0 - (20 if yy == top else 0), yy - 12, (wx - gap / 2) - x0 + (20 if yy == top else 0), 24); cr.fill()
        cr.rectangle(wx + gap / 2, yy - 12, x0 + w + (20 if yy == top else 0) - (wx + gap / 2), 24); cr.fill()
    cr.set_line_width(8); cr.move_to(x0 - 120, ground); cr.line_to(x0 + w + 120, ground); cr.stroke()
    cr.set_line_width(4)
    for i in range(-110, w + 120, 36):
        cr.move_to(x0 + i, ground + 4); cr.line_to(x0 + i - 24, ground + 30)
    cr.stroke()
    # wind
    for f in range(2):
        yy = ground - f * fh - 115
        for i in range(3):
            ph = (lt * 0.7 + i / 3) % 1
            if fixp < 0.5:
                # stops near middle, bunches
                endx = x0 + 260
                px = lerp(x0 - 140, endx, ph)
                arrow(cr, px - 100, yy, px, yy, BLUE, width=9, head=26, alpha=(1 - ph * 0.6) * (1 - fixp * 2))
            else:
                a = (fixp - 0.5) * 2
                px = lerp(x0 - 140, x0 + w + 140, ph)
                # floor 1 goes up the lightwell partly
                arrow(cr, px - 110, yy, px, yy, BLUE, width=9, head=26, alpha=a * 0.95)
    if 1.2 < lt < 4.4:
        q = ease((lt - 1.2) / 0.35) * (1 - fixp)
        cxx, cyy = x0 + 380, ground - fh - 10
        cr.set_source_rgba(*RED, q); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        r = 46
        cr.move_to(cxx - r, cyy - r); cr.line_to(cxx + r, cyy + r); cr.move_to(cxx + r, cyy - r); cr.line_to(cxx - r, cyy + r); cr.stroke()
        draw_text(cr, text_surf("Không khí tù, nóng", F_BLACK, 42, RED), x0 + w - 20, top + 30, anchor="tr", alpha=q)
    if fixp > 0:
        # hot air rising through lightwell
        for i in range(3):
            ph = (lt * 0.6 + i / 3) % 1
            yy = lerp(ground - 60, top - 160, ph)
            arrow(cr, wx, yy + 80, wx, yy, RED, width=12, head=30, alpha=fixp * min(1, 2.2 * (1 - ph)))
        draw_text(cr, text_surf("Giếng trời", F_BOLD, 34, INK), wx, top - 190, anchor="bc", alpha=fixp)
    fix_chip(cr, lt, 4.8, "Cửa 2 đầu nhà + giếng trời thoát nhiệt")

def scene_outro(cr, lt, d):
    p = ease(lt / 0.45)
    s1 = text_surf("Nhà bạn dính", F_BLACK, 104, INK)
    s2 = text_surf("mấy lỗi?", F_BLACK, 150, RED)
    draw_text(cr, s1, 80, 560 + 40 * (1 - p), alpha=p)
    p2 = back((lt - 0.4) / 0.45)
    if lt > 0.4:
        draw_text(cr, s2, 80 + s2.get_width() / 2, 700 + s2.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p2)
    s3 = text_surf("Comment số lỗi bên dưới 👇".replace(" 👇", ""), F_SERIF, 54, INK, serif_w=b"Medium")
    p3 = ease((lt - 1.0) / 0.4); draw_text(cr, s3, 80, 900, alpha=p3)
    # card
    p4 = ease((lt - 1.6) / 0.5)
    if p4 > 0:
        y = 1100 + 60 * (1 - p4)
        cr.save(); cr.push_group()
        rrect(cr, 80, y, W - 160, 300, 28); cr.set_source_rgb(*INK); cr.fill()
        draw_text(cr, text_surf("A3 STUDIO", F_BLACK, 72, YEL), 130, y + 50)
        draw_text(cr, text_surf("Thiết kế & thi công nhà ở", F_SEMI, 46, (1, 1, 1)), 130, y + 140)
        draw_text(cr, text_surf("Inbox để được tư vấn", F_MED, 38, (0.8, 0.8, 0.8)), 130, y + 210)
        cr.pop_group_to_source(); cr.paint_with_alpha(p4); cr.restore()


def sped(fn, k):
    return lambda cr, lt, d: fn(cr, lt * k, d * k)

SCENES = [(sped(scene_hook, 1.33), 3.0), (sped(scene_roof, 1.6), 5.5), (sped(scene_west, 1.55), 5.0),
          (sped(scene_wind, 1.55), 5.0), (sped(scene_outro, 1.6), 2.5)]
POPS = [(1.45, 660), (3.0 + 6.4 / 1.6, 990), (8.5 + 5.2 / 1.55, 990), (13.5 + 4.8 / 1.55, 990), (18.5 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
