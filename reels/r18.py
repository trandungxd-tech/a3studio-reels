"""Reel 18 - Mái 2 lớp: chống nóng tầng trên cùng"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

ORANGE = (0.96, 0.62, 0.1)
ROOF2 = (0.42, 0.40, 0.38)
LIGHT = (0.97, 0.96, 0.93)
INSUL = (1.0, 0.86, 0.45)


# ---------- helpers ----------
def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def ground_line(cr, x0, x1, y, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
    cr.set_line_width(4)
    for i in range(int(x0) + 10, int(x1), 36):
        cr.move_to(i, y + 4); cr.line_to(i - 24, y + 30)
    cr.stroke(); cr.restore()

def house(cr, x0, ground, w, fh, nf, slab_col=INK, alpha=1.0, tints=()):
    """Mặt cắt nhà nhiều tầng, mái bằng. tints: [(tầng từ dưới 0.., màu, độ đậm)]. Trả về cao độ mặt trên tường."""
    top = ground - fh * nf
    for (f, col, a) in tints:
        if a > 0:
            cr.save(); cr.set_source_rgba(*col, a * alpha); cr.rectangle(x0, ground - fh * (f + 1), w, fh); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(10)
    cr.move_to(x0, top); cr.line_to(x0, ground); cr.move_to(x0 + w, top); cr.line_to(x0 + w, ground); cr.stroke()
    for i in range(1, nf):
        cr.rectangle(x0, ground - fh * i - 10, w, 20); cr.fill()
    cr.set_source_rgba(*slab_col, alpha); cr.rectangle(x0 - 20, top - 26, w + 40, 30); cr.fill()
    cr.restore()
    ground_line(cr, x0 - 120, x0 + w + 120, ground, alpha)
    return top

def sun_rays(cr, sx, sy, targets, lt, alpha=1.0, speed=0.9):
    """Tia nắng chạy từ mặt trời tới các điểm đích."""
    if alpha <= 0: return
    n = len(targets)
    for i, (ex, ey) in enumerate(targets):
        ph = (lt * speed + i / n) % 1
        px, py = lerp(sx, ex, ph), lerp(sy, ey, ph)
        q = max(0, ph - 0.22)
        arrow(cr, lerp(sx, ex, q), lerp(sy, ey, q), px, py, ORANGE, width=8, head=24, alpha=alpha * 0.9)

def roof2(cr, xl, xr, y, pitch, col, alpha=1.0, th=18):
    """Lớp mái thứ hai dạng dốc 2 phía (đỉnh ở giữa, cao hơn mép pitch px)."""
    if alpha <= 0: return
    xm = (xl + xr) / 2
    cr.save(); cr.set_source_rgba(*col, alpha)
    cr.move_to(xl, y); cr.line_to(xm, y - pitch); cr.line_to(xr, y)
    cr.line_to(xr, y + th); cr.line_to(xm, y - pitch + th); cr.line_to(xl, y + th); cr.close_path(); cr.fill()
    cr.restore()

def roof2_y(xl, xr, y, pitch, x):
    xm = (xl + xr) / 2
    return y - pitch * (1 - abs(x - xm) / (xm - xl))

def posts(cr, xs, ybot, ytops, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(10)
    for x, yt in zip(xs, ytops):
        cr.move_to(x, ybot); cr.line_to(x, yt); cr.stroke()
    cr.restore()

def thermo(cr, x, y, h, lvl, alpha=1.0):
    """Nhiệt kế nhỏ, lvl 0..1."""
    if alpha <= 0: return
    cr.save()
    cr.set_source_rgba(*INK, alpha); rrect(cr, x - 24, y, 48, h, 24); cr.fill()
    cr.set_source_rgba(*PAPER, alpha); rrect(cr, x - 14, y + 10, 28, h - 20, 14); cr.fill()
    col = lerpc(BLUE, RED, lvl)
    hh = 30 + (h - 60) * lvl
    cr.set_source_rgba(*col, alpha); rrect(cr, x - 9, y + h - 12 - hh, 18, hh, 9); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.arc(x, y + h + 26, 44, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*col, alpha); cr.arc(x, y + h + 26, 32, 0, 2 * math.pi); cr.fill()
    cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Tầng trên cùng", F_BLACK, 116, INK)
    s2 = text_surf("nóng nhất nhà?", F_BLACK, 116, RED)
    s3 = text_surf("Xem lại mái.", F_SERIF, 86, INK, serif_w=b"Bold")
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 250 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.45) / 0.45)
    if lt > 0.45:
        highlight(cr, 80, 408, s2.get_width() - 8, 112, ease((lt - 0.75) / 0.35))
        draw_text(cr, s2, 80 + s2.get_width() / 2, 392 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
    p3 = ease((lt - 1.9) / 0.4); draw_text(cr, s3, 80, 560 + 30 * (1 - p3), alpha=p3)
    # mặt cắt nhà 3 tầng
    pa = ease((lt - 0.2) / 0.5)
    x0, ground, w, fh = 250, 1470, 480, 190
    heat = ease_io((lt - 0.5) / 1.6)
    tints = [(2, RED, 0.45 * heat), (1, RED, 0.16 * heat), (0, BLUE, 0.10 * heat)]
    roofc = lerpc(INK, RED, heat)
    if lt > 1.9:  # mái nhấp nháy khi nhắc "xem lại mái"
        roofc = lerpc(roofc, YEL, 0.5 + 0.5 * math.sin((lt - 1.9) * 14))
    top = house(cr, x0, ground, w, fh, 3, slab_col=roofc, alpha=pa, tints=tints)
    sun(cr, 900, 790, 62 * ease(lt / 0.7), lt, alpha=0.95)
    sun_rays(cr, 860, 830, [(x0 + 60 + i * 120, top - 30) for i in range(4)], lt, alpha=pa * ease((lt - 0.4) / 0.4))
    # nhiệt kế từng tầng
    for f, lv in ((2, 0.95), (1, 0.5), (0, 0.2)):
        yy = ground - fh * (f + 1) + 30
        thermo(cr, 860, yy, 90, lv * heat, alpha=pa * ease((lt - 0.6) / 0.4))
    if lt > 1.2:
        label(cr, "NÓNG NHẤT", x0 + w / 2, top + 60, RED, size=56, alpha=ease((lt - 1.2) / 0.3))
    for i in range(4):
        wavy_arrow(cr, x0 + 70 + i * 113, top + 130, top + fh - 20, RED, lt * 6 + i, alpha=0.8 * heat * pa)


def scene_layer(cr, lt, d):
    lesson_header(cr, lt, 1, "Lớp mái thứ hai", "Che nắng trực tiếp lên sàn mái.", label="1/3")
    x0, ground, w, fh = 240, 1470, 600, 210
    fix = ease((lt - 2.2) / 0.7)
    heat = ease_io((lt - 0.4) / 1.6) * (1 - fix)
    slab = lerpc(INK, RED, heat)
    tints = [(1, RED, 0.38 * heat), (1, BLUE, 0.14 * fix)]
    top = house(cr, x0, ground, w, fh, 2, slab_col=slab, tints=tints)
    # lớp mái 2 trượt xuống từ trên
    xl, xr, pitch = x0 - 70, x0 + w + 70, 70
    y2 = lerp(top - 420, top - 150, fix)
    sx, sy = 880, 700
    sun(cr, sx, sy, 60, lt, alpha=ease(lt / 0.5))
    xs = [x0 + 30 + i * 180 for i in range(4)]
    if fix < 0.98:
        sun_rays(cr, sx - 30, sy + 40, [(x, top - 30) for x in xs], lt, alpha=1 - fix)
    if fix > 0:
        # bóng râm trên sàn mái
        cr.save(); cr.set_source_rgba(*INK, 0.13 * fix); cr.rectangle(x0 - 20, top - 150, w + 40, 124); cr.fill(); cr.restore()
        posts(cr, [x0 + 10, x0 + w / 2, x0 + w - 10], top - 26,
              [roof2_y(xl, xr, y2, pitch, x) + 14 for x in (x0 + 10, x0 + w / 2, x0 + w - 10)], alpha=fix)
        roof2(cr, xl, xr, y2, pitch, ROOF2, alpha=fix)
        sun_rays(cr, sx - 30, sy + 40, [(x, roof2_y(xl, xr, y2, pitch, x) - 8) for x in xs], lt, alpha=fix)
        label(cr, "Lớp mái 2", x0 + w / 2 - 20, roof2_y(xl, xr, y2, pitch, x0 + w / 2) - 30, INK, size=40, anchor="br", alpha=ease((lt - 2.8) / 0.4), font=F_BOLD)
    label(cr, "Sàn mái", x0 - 30, top + 30, GREY if fix > 0.5 else RED, size=40, anchor="tr", alpha=ease((lt - 0.6) / 0.4), font=F_BOLD)
    if heat > 0.05:
        for i in range(4):
            wavy_arrow(cr, x0 + 90 + i * 140, top + 20, top + 150, RED, lt * 6 + i, alpha=heat)
        if 0.9 < lt < 2.6:
            label(cr, "Nắng đốt thẳng sàn mái", x0 + w / 2, ground - fh + 60, RED, size=46, alpha=ease((lt - 0.9) / 0.3) * (1 - fix))
    if fix > 0.5:
        label(cr, "Sàn mái được che bóng", x0 + w / 2, top + fh / 2 - 20, BLUE, size=46, alpha=ease((lt - 3.0) / 0.4))
    fix_chip(cr, lt, 3.4, "Mái trên che nắng cho sàn mái")


def scene_gap(cr, lt, d):
    lesson_header(cr, lt, 2, "Khe hở giữa hai lớp", "Khí nóng thoát ra ngoài, không dồn xuống nhà.", label="2/3")
    # cận cảnh: sàn mái dưới, mái trên, khe hở ở giữa
    xl, xr = 110, 970
    slab_y = 1260
    y2, pitch = 960, 90
    pa = ease(lt / 0.5)
    flow = ease((lt - 1.6) / 0.6)
    trap = ease_io((lt - 0.3) / 1.2) * (1 - 0.75 * flow)
    # vùng khí nóng trong khe
    cr.save(); cr.set_source_rgba(*RED, 0.32 * trap * pa)
    cr.move_to(xl + 40, slab_y - 26)
    for x in range(int(xl + 40), int(xr - 40) + 1, 20):
        cr.line_to(x, roof2_y(xl - 30, xr + 30, y2, pitch, x) + 18)
    cr.line_to(xr - 40, slab_y - 26); cr.close_path(); cr.fill(); cr.restore()
    # sàn mái + phòng bên dưới
    cr.save(); cr.set_source_rgba(*BLUE, 0.12 * flow * pa); cr.rectangle(xl + 40, slab_y + 4, xr - xl - 80, 240); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*INK, pa); cr.rectangle(xl, slab_y - 26, xr - xl, 30); cr.fill()
    cr.set_line_width(10); cr.move_to(xl + 40, slab_y); cr.line_to(xl + 40, slab_y + 250); cr.move_to(xr - 40, slab_y); cr.line_to(xr - 40, slab_y + 250); cr.stroke(); cr.restore()
    xs = [xl + 60, (xl + xr) / 2, xr - 60]
    posts(cr, xs, slab_y - 26, [roof2_y(xl - 30, xr + 30, y2, pitch, x) + 14 for x in xs], alpha=pa)
    roof2(cr, xl - 30, xr + 30, y2, pitch, lerpc(ROOF2, RED, 0.4 * ease((lt - 0.3) / 1.0)), alpha=pa)
    # nắng chiếu lên mái trên
    sx, sy = 880, 720
    sun(cr, sx, sy, 50, lt, alpha=pa)
    sun_rays(cr, sx - 30, sy + 40, [(x, roof2_y(xl - 30, xr + 30, y2, pitch, x) - 8) for x in (260, 420, 580)], lt, alpha=pa)
    # khí nóng bốc lên trong khe
    for i in range(5):
        x = xl + 150 + i * 150
        wavy_arrow(cr, x, slab_y - 50, roof2_y(xl - 30, xr + 30, y2, pitch, x) + 50, RED, lt * 6 + i, alpha=0.7 * pa * (1 - 0.6 * flow))
    # luồng gió: gió mát vào trái, khí nóng ra phải
    if flow > 0:
        ym = slab_y - 110
        for i in range(3):
            ph = (lt * 0.75 + i / 3) % 1
            px = lerp(xl - 100, xr + 120, ph)
            col = lerpc(BLUE, RED, clamp((px - xl) / (xr - xl)))
            arrow(cr, px - 110, ym + 30 * (i - 1), px, ym + 30 * (i - 1), col, width=10, head=28, alpha=flow * min(1, 2.5 * (1 - ph)))
        label(cr, "Gió mát vào", xl + 70, slab_y + 60, BLUE, size=42, anchor="tl", alpha=flow, font=F_BOLD)
        label(cr, "Khí nóng ra", xr - 70, slab_y + 60, RED, size=42, anchor="tr", alpha=ease((lt - 2.0) / 0.4), font=F_BOLD)
    if 0.6 < lt < 2.0:
        label(cr, "Nhiệt dồn trong khe", (xl + xr) / 2, slab_y + 60, RED, size=48, alpha=ease((lt - 0.6) / 0.3) * (1 - flow))
    # kích thước khe
    qd = ease((lt - 0.8) / 0.4)
    if qd > 0:
        x = xr - 150; yt = roof2_y(xl - 30, xr + 30, y2, pitch, x) + 20
        cr.save(); cr.set_source_rgba(*INK, qd); cr.set_line_width(5)
        cr.move_to(x, yt); cr.line_to(x, slab_y - 28)
        for yy in (yt, slab_y - 28):
            cr.move_to(x - 16, yy); cr.line_to(x + 16, yy)
        cr.stroke(); cr.restore()
        label(cr, "Khe thoáng", x - 20, (yt + slab_y) / 2 - 20, INK, size=38, anchor="mr", alpha=qd, font=F_BOLD)
    fix_chip(cr, lt, 3.3, "Để hở khe cho khí nóng thoát ra")


def mini_house(cr, cx, ground, w, h, roof_col, alpha=1.0, tint=None, ta=0.0):
    x0 = cx - w / 2
    if tint and ta > 0:
        cr.save(); cr.set_source_rgba(*tint, ta * alpha); cr.rectangle(x0, ground - h, w, h); cr.fill(); cr.restore()
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(10)
    cr.move_to(x0, ground - h); cr.line_to(x0, ground); cr.move_to(x0 + w, ground - h); cr.line_to(x0 + w, ground); cr.stroke()
    cr.set_source_rgba(*roof_col, alpha); cr.rectangle(x0 - 20, ground - h - 34, w + 40, 38); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(4); cr.rectangle(x0 - 20, ground - h - 34, w + 40, 38); cr.stroke()
    cr.restore()
    return ground - h - 34

def scene_insul(cr, lt, d):
    lesson_header(cr, lt, 3, "Cách nhiệt + mái sáng", "Mặt mái sáng phản xạ nắng; lớp cách nhiệt chặn nhiệt.", label="3/3")
    pa = ease(lt / 0.5)
    ground, w, h = 1430, 340, 330
    cl, cr_ = 285, 795
    sx, sy = 540, 760
    sun(cr, sx, sy, 58, lt, alpha=pa)
    heatL = ease_io((lt - 0.5) / 1.4)
    ins = ease((lt - 2.4) / 0.6)
    # trái: mái màu tối
    topL = mini_house(cr, cl, ground, w, h, INK, alpha=pa, tint=RED, ta=0.38 * heatL)
    # phải: mái sáng
    topR = mini_house(cr, cr_, ground, w, h, LIGHT, alpha=pa, tint=BLUE, ta=0.16 * ease((lt - 1.2) / 0.6))
    # lớp cách nhiệt dưới mái phải
    if ins > 0:
        x0 = cr_ - w / 2
        cr.save(); cr.rectangle(x0, topR + 38, w, 44 * ins); cr.clip()
        cr.set_source_rgb(*INSUL); cr.rectangle(x0, topR + 38, w, 44); cr.fill()
        cr.set_source_rgb(*INK); cr.set_line_width(4)
        cr.move_to(x0, topR + 60)
        for i in range(int(w / 20) + 1):
            cr.line_to(x0 + i * 20, topR + 44 + (32 if i % 2 else 0))
        cr.stroke(); cr.restore()
        label(cr, "Lớp cách nhiệt", cr_, topR + 100, INK, size=36, alpha=ease((lt - 2.8) / 0.4), font=F_BOLD)
    # tia nắng tới 2 mái
    for k, (xx, top) in enumerate(((cl - 90, topL), (cl + 60, topL), (cr_ - 60, topR), (cr_ + 90, topR))):
        ph = (lt * 0.9 + k * 0.27) % 1
        ex, ey = xx, top - 6
        s0x, s0y = sx + (-50 if xx < sx else 50), sy + 50
        if k < 2 or lt < 1.2 or ph < 0.55:
            u = ph / 0.55 if k >= 2 and lt >= 1.2 else ph
            u = min(1, u)
            px, py = lerp(s0x, ex, u), lerp(s0y, ey, u)
            q = max(0, u - 0.3)
            arrow(cr, lerp(s0x, ex, q), lerp(s0y, ey, q), px, py, ORANGE, width=8, head=24, alpha=pa * 0.9)
        else:
            # phản xạ ngược lên
            u = (ph - 0.55) / 0.45
            rx, ry = ex + (ex - s0x) * 0.6 * u, ey - (ey - s0y) * 0.6 * u
            arrow(cr, lerp(ex, rx, max(0, u - 0.35) / max(u, 1e-3)), lerp(ey, ry, max(0, u - 0.35) / max(u, 1e-3)), rx, ry, YEL, width=8, head=24, alpha=pa * (1 - u * 0.5))
    # nhiệt xuyên xuống nhà trái
    for i in range(3):
        wavy_arrow(cr, cl - 100 + i * 100, topL + 60, topL + 220, RED, lt * 6 + i, alpha=heatL * pa)
    # chỉ một chút nhiệt qua mái phải, bị lớp cách nhiệt chặn
    for i in range(2):
        wavy_arrow(cr, cr_ - 60 + i * 120, topR + 50, topR + 150, RED, lt * 6 + i, alpha=0.5 * ease((lt - 0.5) / 0.6) * (1 - ins) * pa)
    label(cr, "Mái tối", cl, ground + 40, INK, size=44, alpha=pa)
    label(cr, "Mái sáng", cr_, ground + 40, INK, size=44, alpha=pa)
    label(cr, "Hấp nhiệt", cl, topL + 240, RED, size=46, alpha=ease((lt - 1.0) / 0.3))
    label(cr, "Phản xạ nắng", cr_, topR - 150, INK, size=40, alpha=ease((lt - 1.5) / 0.3), font=F_BOLD)
    fix_chip(cr, lt, 3.5, "Cách nhiệt + mặt mái màu sáng")


SCENES = [(scene_hook, 3.0), (scene_layer, 5.0), (scene_gap, 5.0), (scene_insul, 5.0),
          (make_outro("Mái nhà bạn", "mấy lớp?", "Comment 1 hay 2 nhé"), 2.5)]
POPS = [(0.75, 660), (3.0 + 3.4, 990), (8.0 + 3.3, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
