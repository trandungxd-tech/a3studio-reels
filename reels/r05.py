"""Reel 05 - Giếng trời: hút nóng hay làm mát?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

SUNC = (0.96, 0.62, 0.1)
GLASS = (0.55, 0.78, 0.9)

# Mặt cắt nhà phố 3 tầng, giếng trời ở giữa
X0, X1, GY, FH, NF = 200, 880, 1420, 190, 3
TOP = GY - FH * NF          # 850
WX0, WX1 = 475, 605         # lòng giếng trời
WC = (WX0 + WX1) / 2


# ---------- helpers ----------
def ground(cr, y, x1, x2, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x1, y); cr.line_to(x2, y); cr.stroke()
    cr.set_line_width(4)
    for x in range(int(x1) + 20, int(x2), 36):
        cr.move_to(x, y + 4); cr.line_to(x - 24, y + 30)
    cr.stroke(); cr.restore()

def house(cr, a=1.0):
    """Khung mặt cắt: sàn (chừa lỗ giếng trời), tường trước/sau có cửa sổ."""
    if a <= 0: return
    cr.save(); cr.set_source_rgba(*INK, a)
    for i in range(1, NF + 1):
        y = GY - FH * i
        ext = 20 if i == NF else 0
        cr.rectangle(X0 - ext, y - 12, WX0 - X0 + ext, 24); cr.fill()
        cr.rectangle(WX1, y - 12, X1 - WX1 + ext, 24); cr.fill()
    cr.set_line_width(12)
    for f in range(NF):
        yb = GY - f * FH
        for x in (X0, X1):
            cr.move_to(x, yb); cr.line_to(x, yb - 45); cr.stroke()
            cr.move_to(x, yb - 145); cr.line_to(x, yb - FH); cr.stroke()
    cr.restore()
    ground(cr, GY, 60, W - 60, alpha=a)

def wind_in(cr, lt, a):
    """Gió mát vào từ cửa 2 đầu nhà, đi về phía giếng trời."""
    if a <= 0: return
    for f in range(NF):
        yy = GY - f * FH - 95
        for i in range(2):
            ph = (lt * 0.8 + i / 2 + f * 0.17) % 1
            px = lerp(X0 - 110, WX0 - 25, ph)
            arrow(cr, px - 90, yy, px, yy, BLUE, width=8, head=24, alpha=a * min(1, 3 * (1 - ph)))
            qx = lerp(X1 + 110, WX1 + 25, ph)
            arrow(cr, qx + 90, yy, qx, yy, BLUE, width=8, head=24, alpha=a * min(1, 3 * (1 - ph)))

def rising(cr, lt, a, ytop, n=3, exit_side=False):
    """Khí nóng bốc lên trong giếng trời. ytop: điểm dừng (bị chặn) hoặc thoát."""
    if a <= 0: return
    for i in range(n):
        ph = (lt * 0.6 + i / n) % 1
        y = lerp(GY - 40, ytop, ph)
        arrow(cr, WC + 18 * math.sin(i * 2.1), y + 80, WC + 18 * math.sin(i * 2.1), y, RED, width=12, head=30,
              alpha=a * min(1, 2.5 * (1 - ph)) * min(1, ph * 6))

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def good_check(cr, x, y, p):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(max(0.05, p), max(0.05, p))
    cr.set_source_rgb(*GREEN); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-14, 0); cr.line_to(-3, 12); cr.line_to(16, -12); cr.stroke(); cr.restore()

def glass_cap(cr, y, a=1.0, posts=False):
    """Tấm kính trên đỉnh giếng trời ở cao độ y."""
    if a <= 0: return
    cr.save()
    if posts:
        cr.set_source_rgba(*INK, a); cr.set_line_width(8)
        for x in (WX0 - 30, WX1 + 30):
            cr.move_to(x, TOP - 12); cr.line_to(x, y); cr.stroke()
    cr.set_source_rgba(*GLASS, a); cr.rectangle(WX0 - 50, y - 10, WX1 - WX0 + 100, 18); cr.fill()
    cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.rectangle(WX0 - 50, y - 10, WX1 - WX0 + 100, 18); cr.stroke()
    cr.restore()

def thermo(cr, x, y, h, lvl, a=1.0, t0=29, t1=38):
    if a <= 0: return
    cr.save(); cr.push_group()
    cr.set_source_rgb(*INK); rrect(cr, x - 26, y, 52, h, 26); cr.fill()
    cr.set_source_rgb(*PAPER); rrect(cr, x - 16, y + 10, 32, h - 20, 16); cr.fill()
    hh = 30 + (h - 70) * lvl
    cr.set_source_rgb(*lerpc(BLUE, RED, lvl)); rrect(cr, x - 10, y + h - 20 - hh, 20, hh, 10); cr.fill()
    cr.set_source_rgb(*INK); cr.arc(x, y + h + 30, 52, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*lerpc(BLUE, RED, lvl)); cr.arc(x, y + h + 30, 38, 0, 2 * math.pi); cr.fill()
    draw_text(cr, text_surf(f"{lerp(t0, t1, lvl):.0f}°C", F_BLACK, 50, lerpc(INK, RED, lvl)), x, y - 20, anchor="bc")
    cr.pop_group_to_source(); cr.paint_with_alpha(a); cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Giếng trời", F_BLACK, 136, INK)
    s2 = text_surf("có thể biến nhà bạn thành", F_SERIF, 64, INK, serif_w=b"Bold")
    s3 = text_surf("lò sưởi.", F_BLACK, 150, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 300 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.6) / 0.4); draw_text(cr, s2, 80, 480 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.3) / 0.45)
    if lt > 1.3:
        highlight(cr, 80, 610, s3.get_width() - 8, 140, ease((lt - 1.6) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 590 + s3.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p3)
    # nhà nhỏ: giếng trời lợp kín kính, nhiệt kẹt lại
    pa = ease((lt - 0.2) / 0.5)
    heat = ease_io((lt - 0.6) / 2.0)
    s = 0.7
    cr.save(); cr.translate(-60, 1480 - 1420 * s); cr.scale(s, s)
    cr.set_source_rgba(*RED, 0.35 * heat * pa); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    house(cr, pa)
    glass_cap(cr, TOP - 12, pa)
    sun(cr, 760, 690, 60, lt, alpha=pa)
    if lt > 0.5:
        for i in range(3):
            ph = (lt * 1.0 + i / 3) % 1
            y = lerp(700, TOP - 30, ph)
            arrow(cr, WC - 60 + i * 60, y - 80, WC - 60 + i * 60, y, SUNC, width=12, head=32, alpha=pa * 0.9)
        rising(cr, lt, pa * ease((lt - 0.8) / 0.4), TOP + 40)
    cr.restore()
    thermo(cr, 860, 1080, 300, heat, a=pa)


def scene_stack(cr, lt, d):
    lesson_header(cr, lt, 1, "Hiệu ứng ống khói", "Khí nóng bốc lên, thoát ra ở đỉnh.", label="1/3")
    pa = ease((lt - 0.2) / 0.6)
    cool = ease((lt - 2.4) / 1.2)
    # nhà từ nóng chuyển mát khi luồng khí chạy
    cr.set_source_rgba(*RED, 0.25 * pa * (1 - cool)); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    cr.set_source_rgba(*BLUE, 0.10 * cool); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    house(cr, pa)
    ra = ease((lt - 0.8) / 0.5)
    # khí nóng lên và thoát ở đỉnh
    rising(cr, lt, ra, TOP - 130, n=4)
    if ra > 0:
        for side in (-1, 1):
            ph = (lt * 0.6) % 1
            arrow(cr, WC + side * 30, TOP - 120, WC + side * (90 + 50 * ph), TOP - 160 - 30 * ph, RED, width=10, head=26, alpha=ra * (1 - ph))
        draw_text(cr, text_surf("Khí nóng thoát ra", F_BLACK, 40, RED), WC, TOP - 200, anchor="bc", alpha=ra)
    # gió mát được hút vào thay thế
    wind_in(cr, lt, ease((lt - 1.8) / 0.5))
    draw_text(cr, text_surf("Gió mát vào", F_BOLD, 36, BLUE), X0 - 20, GY + 50, anchor="tl", alpha=ease((lt - 2.0) / 0.4))
    fix_chip(cr, lt, 3.2, "Giếng trời = ống khói hút khí nóng")


def scene_vent(cr, lt, d):
    lesson_header(cr, lt, 2, "Phải có cửa thoát gió phía trên", "Không lợp kín bằng kính.", label="2/3")
    pa = ease((lt - 0.2) / 0.6)
    fix = ease((lt - 2.6) / 0.7)
    trap = ease_io((lt - 0.7) / 1.6) * (1 - fix)
    # nhiệt kẹt: đậm ở tầng trên cùng
    cr.set_source_rgba(*RED, 0.40 * trap); cr.rectangle(X0, TOP, X1 - X0, FH - 12); cr.fill()
    cr.set_source_rgba(*RED, 0.18 * trap); cr.rectangle(X0, TOP + FH, X1 - X0, GY - TOP - FH); cr.fill()
    cr.set_source_rgba(*BLUE, 0.10 * fix); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    house(cr, pa)
    sun(cr, 140, 740, 50, lt, alpha=ease(lt / 0.6))
    # tấm kính: kín sát đỉnh -> nâng lên chừa khe thoát gió
    gy_ = lerp(TOP - 12, TOP - 115, fix)
    glass_cap(cr, gy_, pa, posts=fix > 0.02)
    ra = ease((lt - 0.6) / 0.4)
    if fix < 0.5:
        rising(cr, lt, ra * (1 - 2 * fix), TOP + 30)
        bad_x(cr, WC, TOP - 70, 36, alpha=ease((lt - 1.4) / 0.3) * (1 - 2 * fix))
        draw_text(cr, text_surf("Kẹt nhiệt!", F_BLACK, 50, RED), X1 + 10, TOP - 40, anchor="br",
                  alpha=ease((lt - 1.4) / 0.3) * (1 - 2 * fix))
    else:
        a = (fix - 0.5) * 2
        rising(cr, lt, a, TOP - 60)
        for side in (-1, 1):
            for i in range(2):
                ph = (lt * 0.8 + i / 2) % 1
                y = TOP - 60
                arrow(cr, WC + side * (20 + 120 * ph), y, WC + side * (100 + 160 * ph), y - 20 * ph, RED, width=10, head=26, alpha=a * (1 - ph))
        draw_text(cr, text_surf("Khe thoát gió", F_BLACK, 40, GREEN), WC, TOP - 140, anchor="bc", alpha=a)
        good_check(cr, X1 - 40, TOP - 60, back((lt - 3.3) / 0.35) if lt > 3.3 else 0)
    fix_chip(cr, lt, 3.6, "Chừa cửa thoát gió trên đỉnh")


def scene_shade(cr, lt, d):
    lesson_header(cr, lt, 3, "Che nắng trực tiếp", "Lam hoặc lưới – vẫn giữ đường thoát khí.", label="3/3")
    pa = ease((lt - 0.2) / 0.6)
    fix = ease((lt - 2.5) / 0.7)
    sx, sy = 660, 655
    sun(cr, sx, sy, 46, lt, alpha=ease(lt / 0.6))
    hot = ease_io((lt - 0.8) / 1.2) * (1 - fix)
    # mảng nắng đốt nóng sàn tầng trệt + nóng lan ra
    cr.set_source_rgba(*RED, 0.22 * hot); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    cr.set_source_rgba(*SUNC, 0.6 * hot); cr.rectangle(WX0, GY - 16, WX1 - WX0, 14); cr.fill()
    cr.set_source_rgba(*BLUE, 0.10 * fix); cr.rectangle(X0, TOP, X1 - X0, GY - TOP); cr.fill()
    house(cr, pa)
    LY = TOP - 70
    # lam che nắng trên đỉnh giếng trời
    if fix > 0:
        cr.save(); cr.set_source_rgba(*INK, fix); cr.set_line_width(8)
        for x in (WX0 - 30, WX1 + 30):
            cr.move_to(x, TOP - 12); cr.line_to(x, LY); cr.stroke()
        cr.restore()
        for i in range(7):
            ff = ease((lt - 2.5 - i * 0.05) / 0.35)
            x = WX0 - 30 + i * (WX1 - WX0 + 60) / 6.0
            cr.save(); cr.translate(x, LY); cr.rotate(-0.9)
            cr.set_source_rgba(*INK, ff); cr.rectangle(-26 * ff, -5, 52 * ff, 10); cr.fill(); cr.restore()
        draw_text(cr, text_surf("Lam / lưới", F_BLACK, 40, GREEN), WX1 + 70, LY - 10, anchor="ml", alpha=fix)
    # tia nắng chiếu thẳng xuống giếng trời
    if lt > 0.5:
        a = ease((lt - 0.5) / 0.3)
        for i in range(5):
            bx = WX0 + 10 + i * 27
            fy_stop = lerp(GY - 20, LY - 20, fix)
            ph = (lt * 1.0 + i * 0.27) % 1
            ey = lerp(sy + 60, fy_stop, ph)
            t1 = (ey - sy) / (GY - sy); t0 = max(0.0, (ey - 90 - sy) / (GY - sy))
            ex, qx = lerp(sx, bx, t1), lerp(sx, bx, t0)
            qy = sy + t0 * (GY - sy)
            if ey > sy + 60:
                arrow(cr, qx, max(qy, sy + 60), ex, ey, SUNC, width=10, head=28, alpha=0.95 * a)
    if hot > 0.05:
        draw_text(cr, text_surf("Nắng đốt thẳng vào nhà", F_BLACK, 42, RED), W / 2, GY + 50, anchor="tc", alpha=hot)
    # khí nóng vẫn thoát qua khe lam
    if fix > 0.4:
        a = (fix - 0.4) / 0.6
        for i in range(3):
            ph = (lt * 0.6 + i / 3) % 1
            x = WC - 50 + i * 50
            y = lerp(GY - 60, LY - 120, ph)
            arrow(cr, x, y + 80, x, y, RED, width=10, head=26, alpha=a * min(1, 2.5 * (1 - ph)) * min(1, ph * 6))
        draw_text(cr, text_surf("Khí nóng vẫn thoát", F_BOLD, 36, RED), WX0 - 70, LY - 10, anchor="mr", alpha=a)
        good_check(cr, X1 - 40, GY - 100, back((lt - 3.2) / 0.35) if lt > 3.2 else 0)
    fix_chip(cr, lt, 3.5, "Che nắng, vẫn giữ đường thoát khí")


SCENES = [(scene_hook, 3.0), (scene_stack, 5.0), (scene_vent, 5.0), (scene_shade, 5.0),
          (make_outro("Giếng trời nhà bạn", "loại nào?", "Mát hay nóng – comment nhé"), 2.5)]
POPS = [(0.4, 660), (1.3, 780), (3.0 + 0.8, 880), (3.0 + 3.2, 990),
        (8.0 + 1.4, 700), (8.0 + 2.6, 880), (8.0 + 3.6, 990),
        (13.0 + 2.5, 880), (13.0 + 3.2, 930), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
