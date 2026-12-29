"""Reel 15 - Thông gió xuyên phòng"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

GLASS = (0.55, 0.78, 0.9)
FLOOR = (0.93, 0.89, 0.81)

# ---------- helpers ----------
def label(cr, txt, x, y, color, size=50, anchor="tc", alpha=1.0, font=F_BLACK):
    if alpha <= 0: return
    draw_text(cr, text_surf(txt, font, size, color), x, y, anchor=anchor, alpha=alpha)

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def vwall(cr, x, y0, y1, gaps, alpha=1.0, thick=22):
    """Tường đứng (mặt bằng hoặc mặt cắt) từ y0 tới y1, chừa các ô cửa gaps=[(ya, yb), ...] có kính."""
    cr.save(); cr.set_source_rgba(*INK, alpha)
    ys = [y0]
    for a, b in sorted(gaps):
        if b - a > 1: ys += [a, b]
    ys.append(y1)
    for i in range(0, len(ys), 2):
        if ys[i + 1] > ys[i]:
            cr.rectangle(x - thick / 2, ys[i], thick, ys[i + 1] - ys[i]); cr.fill()
    cr.set_source_rgba(*GLASS, alpha)
    for a, b in gaps:
        if b - a > 1:
            cr.rectangle(x - 4, a, 8, b - a); cr.fill()
    cr.restore()

def hwall(cr, y, x0, x1, alpha=1.0, thick=22):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.rectangle(x0 - thick / 2, y - thick / 2, x1 - x0 + thick, thick); cr.fill(); cr.restore()

def wind_stream(cr, pts_fn, ph, color=BLUE, width=9, head=26, alpha=1.0, seg=0.12):
    """Mũi tên gió chạy theo đường cong pts_fn(u), u ∈ [0,1], vị trí đầu mũi tên = ph."""
    if alpha <= 0: return
    u1 = ph; u0 = max(0.0, ph - seg)
    if u1 - u0 < 0.02: return
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    n = 8
    for i in range(n + 1):
        x, y = pts_fn(lerp(u0, u1, i / n))
        (cr.move_to if i == 0 else cr.line_to)(x, y)
    cr.stroke(); cr.restore()
    xa, ya = pts_fn(max(0.0, u1 - 0.02)); xb, yb = pts_fn(u1)
    arrow(cr, xa, ya, xb, yb, color, width=width, head=head, alpha=alpha)

def person_side(cr, x, ground, h, alpha=1.0, color=INK):
    """Người đứng nhìn ngang (mặt cắt), cao h px."""
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*color, alpha)
    r = h * 0.075
    cr.arc(x, ground - h + r, r, 0, 2 * math.pi); cr.fill()
    rrect(cr, x - h * 0.11, ground - h + 2.3 * r, h * 0.22, h * 0.42, h * 0.06); cr.fill()
    cr.rectangle(x - h * 0.09, ground - h * 0.45, h * 0.075, h * 0.45); cr.fill()
    cr.rectangle(x + h * 0.015, ground - h * 0.45, h * 0.075, h * 0.45); cr.fill()
    cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Một cửa sổ", F_BLACK, 124, INK)
    s2 = text_surf("thì gió", F_SERIF, 92, INK, serif_w=b"Bold")
    s3 = text_surf("không vào được.", F_BLACK, 108, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 260 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 420 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.1) / 0.45)
    if lt > 1.1:
        highlight(cr, 80, 572, s3.get_width() - 8, 110, ease((lt - 1.4) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 556 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # mặt bằng phòng, chỉ một cửa sổ bên trái
    pa = ease((lt - 0.2) / 0.5)
    x0, x1, y0, y1 = 250, 890, 820, 1400
    cy = (y0 + y1) / 2
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.restore()
    hwall(cr, y0, x0, x1, alpha=pa); hwall(cr, y1, x0, x1, alpha=pa)
    vwall(cr, x0, y0, y1, [(cy - 90, cy + 90)], alpha=pa)
    vwall(cr, x1, y0, y1, [], alpha=pa)
    # gió đến, chạm cửa rồi dội ngược
    if lt > 0.4:
        for i in range(4):
            ph = (lt * 0.9 + i / 4) % 1
            yy = cy - 120 + i * 80
            if ph < 0.6:
                px = lerp(-40, x0 + 40 if abs(yy - cy) < 90 else x0 - 30, ph / 0.6)
                arrow(cr, px - 110, yy, px, yy, BLUE, width=9, head=26, alpha=pa * 0.95)
            else:
                q = (ph - 0.6) / 0.4
                bx = (x0 + 40 if abs(yy - cy) < 90 else x0 - 30) - 160 * q
                arrow(cr, bx + 60, yy + 30 * q, bx - 20, yy + 50 * q, BLUE, width=7, head=20, alpha=pa * (1 - q) * 0.7)
    if lt > 1.6:
        q = ease((lt - 1.6) / 0.3)
        bad_x(cr, 640, cy, 46, alpha=q)
        label(cr, "Gió không có lối ra", 570, cy + 80, RED, size=48, alpha=q)

def scene_two_sides(cr, lt, d):
    lesson_header(cr, lt, 1, "Hai phía, hai cửa", "Gió cần cửa vào và cửa ra ở hai phía khác nhau.", label="1/3")
    pa = ease(lt / 0.5)
    x0, x1, y0, y1 = 200, 880, 820, 1400
    cy = (y0 + y1) / 2
    fix = ease_io((lt - 2.0) / 0.7)
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.restore()
    # bị kẹt: không khí tù
    cr.save(); cr.set_source_rgba(*RED, 0.16 * ease_io((lt - 0.6) / 1.0) * (1 - fix)); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.restore()
    hwall(cr, y0, x0, x1, alpha=pa); hwall(cr, y1, x0, x1, alpha=pa)
    vwall(cr, x0, y0, y1, [(cy - 100, cy + 100)], alpha=pa)
    og = 100 * fix
    vwall(cr, x1, y0, y1, [(cy - og, cy + og)], alpha=pa)
    for i in range(4):
        yy = cy - 75 + i * 50
        ph = (lt * 0.8 + i * 0.27) % 1
        if fix < 0.5:
            a = pa * (1 - fix * 2)
            px = lerp(20, x0 + 220, ph)
            arrow(cr, px - 110, yy, px, yy, BLUE, width=9, head=26, alpha=a * (1 - ph * 0.7))
        else:
            a = (fix - 0.5) * 2
            px = lerp(20, W + 60, ph)
            arrow(cr, px - 120, yy, px, yy, BLUE, width=9, head=26, alpha=a * 0.95)
    if 0.9 < lt < 2.4:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 2.1) / 0.3))
        bad_x(cr, x1 - 140, cy, 40, alpha=q)
        label(cr, "Gió bị chặn lại", (x0 + x1) / 2, y1 - 110, RED, size=52, alpha=q)
    q = ease((lt - 0.4) / 0.4)
    label(cr, "Cửa vào", x0, y0 - 80, BLUE, size=46, alpha=q)
    q2 = ease((lt - 2.4) / 0.4)
    label(cr, "Cửa ra", x1, y0 - 80, GREEN, size=46, alpha=q2)
    label(cr, "Gió xuyên phòng", (x0 + x1) / 2, y1 - 110, GREEN, size=52, alpha=ease((lt - 2.8) / 0.4))
    fix_chip(cr, lt, 3.4, "Mở cửa ở hai phía khác nhau")

def scene_low_high(cr, lt, d):
    lesson_header(cr, lt, 2, "Cửa vào thấp, cửa ra cao", "Gió đi qua đúng vùng người ở, không lướt trên đầu.", label="2/3")
    pa = ease(lt / 0.5)
    x0, x1, top, ground = 170, 910, 800, 1420
    fix = ease_io((lt - 2.0) / 0.8)
    # mặt cắt phòng
    cr.save(); cr.set_source_rgba(*FLOOR, 0.6 * pa); cr.rectangle(x0, top, x1 - x0, ground - top); cr.fill(); cr.restore()
    # vùng người ở
    zone_top = ground - 330
    cr.save(); cr.set_source_rgba(*GREEN, 0.12 * fix); cr.rectangle(x0 + 11, zone_top, x1 - x0 - 22, ground - zone_top - 11); cr.fill(); cr.restore()
    label(cr, "Vùng người ở", x1 - 30, ground - 30, GREEN, size=38, anchor="br", alpha=fix, font=F_BOLD)
    # cửa vào: cao → hạ thấp; cửa ra luôn cao
    in_a = lerp(top + 70, ground - 300, fix); in_b = in_a + 170
    out_a, out_b = top + 70, top + 240
    hwall(cr, top, x0, x1, alpha=pa)
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(x0 - 120, ground); cr.line_to(x1 + 120, ground); cr.stroke()
    cr.set_line_width(4)
    for i in range(-110, int(x1 - x0) + 120, 36):
        cr.move_to(x0 + i, ground + 4); cr.line_to(x0 + i - 24, ground + 30)
    cr.stroke(); cr.restore()
    vwall(cr, x0, top, ground, [(in_a, in_b)], alpha=pa)
    vwall(cr, x1, top, ground, [(out_a, out_b)], alpha=pa)
    person_side(cr, 560, ground - 4, 300, alpha=pa)
    yi = (in_a + in_b) / 2; yo = (out_a + out_b) / 2
    for k in range(3):
        off = (k - 1) * 45
        def path(u, off=off):
            x = lerp(-20, W + 40, u)
            # ngoài nhà: đi ngang; trong nhà: từ cao độ cửa vào sang cửa ra
            t = clamp((x - x0) / (x1 - x0))
            if fix < 0.02:
                y = yi + off
            else:
                yin, yout = yi + off * 0.8, yo + off * 0.6
                # đi thấp qua vùng người ở rồi mới vọt lên cửa ra
                s = t ** 2.4
                y = lerp(yin, yout, s) if x > x0 else yin
                if x > x1: y = yout
            return x, y
        ph = (lt * 0.55 + k / 3) % 1
        wind_stream(cr, path, ph, alpha=pa * 0.95)
    if 0.9 < lt < 2.2:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        label(cr, "Gió lướt trên đầu", x0 + 40, top + 235, RED, size=52, anchor="tl", alpha=q)
    fix_chip(cr, lt, 3.4, "Cửa vào thấp, cửa ra cao")

def scene_bigger_out(cr, lt, d):
    lesson_header(cr, lt, 3, "Cửa ra lớn hơn cửa vào", "Gió trong phòng mạnh hơn.", label="3/3")
    pa = ease(lt / 0.5)
    x0, x1, y0, y1 = 200, 880, 760, 1340
    cy = (y0 + y1) / 2
    grow = ease_io((lt - 1.8) / 0.9)
    hin = 70
    hout = lerp(70, 220, grow)
    cr.save(); cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.restore()
    hwall(cr, y0, x0, x1, alpha=pa); hwall(cr, y1, x0, x1, alpha=pa)
    vwall(cr, x0, y0, y1, [(cy - hin, cy + hin)], alpha=pa)
    vwall(cr, x1, y0, y1, [(cy - hout, cy + hout)], alpha=pa)
    # pha tích phân: gió nhanh dần khi cửa ra lớn lên
    phi = 0.45 * lt + 0.5 * max(0.0, lt - 2.2)
    wdt = lerp(7, 11, grow)
    for k in range(5):
        kk = (k - 2) / 2
        def path(u, kk=kk):
            x = lerp(-20, W + 40, u)
            if x < x0: y = cy + kk * lerp(150, 50, clamp((x + 20) / (x0 + 20)))
            elif x < x1:
                t = clamp((x - x0) / (x1 - x0))
                y = cy + kk * lerp(50, hout - 30, t ** 1.5)
            else: y = cy + kk * (hout - 30)
            return x, y
        ph = (phi + k * 0.19) % 1
        wind_stream(cr, path, ph, width=wdt, head=lerp(22, 30, grow), alpha=pa * 0.95, seg=lerp(0.10, 0.16, grow))
    q = ease((lt - 0.4) / 0.4)
    label(cr, "Cửa vào", x0, y0 - 80, BLUE, size=46, alpha=q)
    label(cr, "Cửa ra", x1, y0 - 80, GREEN if grow > 0.5 else BLUE, size=46, alpha=q)
    # thanh "sức gió"
    bx, by, bw, bh = 200, y1 + 80, 680, 34
    label(cr, "Sức gió trong phòng", bx, by - 6, INK, size=38, anchor="bl", alpha=pa, font=F_BOLD)
    cr.save(); cr.set_source_rgba(*INK, 0.12 * pa); rrect(cr, bx, by + 10, bw, bh, 17); cr.fill()
    lvl = lerp(0.35, 0.9, grow)
    cr.set_source_rgba(*lerpc(BLUE, GREEN, grow), pa); rrect(cr, bx, by + 10, bw * lvl, bh, 17); cr.fill(); cr.restore()
    fix_chip(cr, lt, 3.4, "Cửa ra lớn hơn → gió mạnh hơn")


SCENES = [(scene_hook, 3.0), (scene_two_sides, 5.0), (scene_low_high, 5.0), (scene_bigger_out, 5.0),
          (make_outro("Phòng bạn có", "gió xuyên phòng?", "Comment Có hoặc Chưa nhé"), 2.5)]
POPS = [(1.1, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
