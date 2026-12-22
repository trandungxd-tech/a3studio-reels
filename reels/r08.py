"""Reel 08 - Lam che nắng: ngang hay đứng?"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

SUNC = (0.96, 0.62, 0.1)
GLASS = (0.55, 0.78, 0.9)


def ground(cr, y, x1, x2, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x1, y); cr.line_to(x2, y); cr.stroke()
    cr.set_line_width(4)
    for x in range(int(x1) + 20, int(x2), 36):
        cr.move_to(x, y + 4); cr.line_to(x - 24, y + 30)
    cr.stroke(); cr.restore()

def ray(cr, lt, ex, ey, dx, dy, length, i, alpha=1.0):
    """Tia nắng chạy dọc đường thẳng, kết thúc tại (ex, ey). (dx, dy) là hướng đi (chuẩn hoá)."""
    sx, sy = ex - dx * length, ey - dy * length
    cr.save(); cr.set_source_rgba(*SUNC, 0.25 * alpha); cr.set_line_width(4)
    cr.set_dash([14, 14]); cr.move_to(sx, sy); cr.line_to(ex, ey); cr.stroke(); cr.restore()
    ph = (lt * 0.9 + i * 0.23) % 1
    px, py = lerp(sx, ex, ph), lerp(sy, ey, ph)
    tx, ty = lerp(sx, ex, max(0, ph - 0.22)), lerp(sy, ey, max(0, ph - 0.22))
    arrow(cr, tx, ty, px, py, SUNC, width=8, head=24, alpha=alpha * 0.95)

def norm(dx, dy):
    l = math.hypot(dx, dy); return dx / l, dy / l

def slat(cr, x, y, ang, L, th=12, alpha=1.0, col=INK):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*col, alpha); cr.rectangle(-L / 2, -th / 2, L, th); cr.fill(); cr.restore()

def small_label(cr, txt, x, y, anchor="tl", alpha=1.0, col=GREY, size=34):
    draw_text(cr, text_surf(txt, F_BLACK, size, col), x, y, anchor=anchor, alpha=alpha)


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Lắp lam", F_BLACK, 130, INK)
    s2 = text_surf("sai hướng", F_BLACK, 130, RED)
    s3 = text_surf("= chỉ để", F_SERIF, 92, INK, serif_w=b"Bold")
    s4 = text_surf("trang trí.", F_BLACK, 132, INK)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 600 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.4) / 0.35); draw_text(cr, s2, 80, 760 + 50 * (1 - p2), alpha=p2)
    p3 = ease((lt - 1.2) / 0.35); draw_text(cr, s3, 80, 1010 + 40 * (1 - p3), alpha=p3)
    p4 = back((lt - 1.6) / 0.45)
    if lt > 1.6:
        highlight(cr, 80, 1150, s4.get_width() - 8, 120, ease((lt - 1.9) / 0.4))
        draw_text(cr, s4, 80 + s4.get_width() / 2, 1135 + s4.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p4)
    # mặt tiền nhỏ: lam + nắng vẫn lọt qua
    sp = ease(lt / 0.6)
    sun(cr, 940, 360, 56 * sp, lt, alpha=0.95)
    fx, fy = 700, 560
    cr.set_source_rgba(*GLASS, sp); cr.rectangle(fx, fy, 200, 150); cr.fill()
    cr.set_source_rgba(*INK, sp); cr.set_line_width(8); cr.rectangle(fx, fy, 200, 150); cr.stroke()
    for k in range(4):
        slat(cr, fx + 100, fy + 25 + k * 34, 0, 240, 9, alpha=sp * 0.8)
    wob = math.sin(lt * 5) * 0.08
    cr.save(); cr.translate(fx + 100, fy + 75); cr.rotate(wob)
    if lt > 2.2:
        q = ease((lt - 2.2) / 0.3)
        cr.set_source_rgba(*RED, q); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(-50, -50); cr.line_to(50, 50); cr.move_to(50, -50); cr.line_to(-50, 50); cr.stroke()
    cr.restore()


def scene_south(cr, lt, d):
    lesson_header(cr, lt, 1, "Hướng Nam: nắng cao", "Nắng chiếu dốc từ trên xuống mặt nhà.", label="1/3")
    WXL = 600                     # mặt ngoài tường
    top, gy = 760, 1470
    g0, g1 = 960, 1270            # ô cửa kính
    fins = ease((lt - 2.0) / 0.7)
    small_label(cr, "MẶT CẮT", 980, 700, anchor="tr", alpha=ease((lt - 0.3) / 0.4))
    # phòng
    heat = ease_io((lt - 0.8) / 1.0) * (1 - fins)
    cr.set_source_rgba(*RED, 0.22 * heat); cr.rectangle(WXL + 30, top + 20, 980 - WXL - 30, gy - top - 20); cr.fill()
    cr.set_source_rgb(*INK)
    cr.rectangle(WXL, top, 30, g0 - top); cr.fill()
    cr.rectangle(WXL, g1, 30, gy - g1); cr.fill()
    cr.rectangle(WXL, top - 10, 980 - WXL, 22); cr.fill()
    cr.set_source_rgb(*GLASS); cr.rectangle(WXL + 9, g0, 12, g1 - g0); cr.fill()
    ground(cr, gy, 120, 980)
    draw_text(cr, text_surf("Trong nhà", F_BOLD, 34, GREY), 960, top + 50, anchor="tr")
    # mặt trời cao
    sp = ease(lt / 0.6)
    sun(cr, 230, 760, 56, lt, alpha=sp)
    draw_text(cr, text_surf("Nắng cao", F_BLACK, 40, SUNC), 320, 745, anchor="ml", alpha=sp)
    dx, dy = norm(1, 1.9)
    # lam ngang + mái đua
    fin_list = [(g0, 230), (g0 + 105, 120), (g0 + 210, 120)]
    if fins > 0:
        for k, (yf, L) in enumerate(fin_list):
            fk = ease((lt - 2.0 - k * 0.12) / 0.45)
            cr.set_source_rgba(*INK, fk); cr.rectangle(WXL - L * fk, yf - 8, L * fk, 16); cr.fill()
        draw_text(cr, text_surf("Mái đua", F_BOLD, 34, INK), WXL - 240, g0 - 20, anchor="bl", alpha=fins)
        draw_text(cr, text_surf("Lam ngang", F_BOLD, 34, INK), WXL - 150, g0 + 250, anchor="tr", alpha=ease((lt - 2.4) / 0.4))
    # tia nắng
    if lt > 0.5:
        a = ease((lt - 0.5) / 0.4)
        for i in range(4):
            yg = g0 + 40 + i * 65
            if fins < 0.5:
                # xuyên kính, rọi xuống sàn
                ex, ey = WXL + 15, yg
                ray(cr, lt, ex, ey, dx, dy, 400, i, alpha=a * (1 - fins * 2))
                fx = ex + (gy - 10 - ey) / dy * dx
                cr.set_source_rgba(*SUNC, 0.35 * a * (1 - fins * 2)); cr.set_line_width(6)
                cr.move_to(ex, ey); cr.line_to(fx, gy - 10); cr.stroke()
            else:
                yf = max(f for f, _ in fin_list if f < yg)
                ex = WXL - (yg - yf) / dy * dx
                ray(cr, lt, ex, yf - 10, dx, dy, 380, i, alpha=a * (fins - 0.5) * 2)
    if 0.9 < lt < 2.4:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 2.0) / 0.4))
        draw_text(cr, text_surf("Nắng rọi\nvào phòng", F_BLACK, 50, RED, lh=1.1), 960, 1060, anchor="tr", alpha=q)
    if lt > 2.9:
        draw_text(cr, text_surf("Kính\nđược che", F_BLACK, 50, GREEN, lh=1.1), 960, 1060, anchor="tr", alpha=ease((lt - 2.9) / 0.4))
    fix_chip(cr, lt, 3.4, "Hướng Nam → lam ngang, mái đua")


def scene_eastwest(cr, lt, d):
    lesson_header(cr, lt, 2, "Hướng Đông / Tây", "Nắng thấp, chiếu xiên vào mặt nhà.", label="2/3")
    small_label(cr, "NHÌN TỪ TRÊN XUỐNG", 980, 700, anchor="tr", alpha=ease((lt - 0.3) / 0.4))
    wy = 1180                    # mặt ngoài tường (phía trên là ngoài nhà)
    g0, g1 = 330, 790            # ô kính theo phương x
    fins = ease((lt - 1.9) / 0.6)
    rot = ease_io((lt - 3.0) / 0.7)
    # phòng
    heat = ease_io((lt - 0.8) / 1.0) * (1 - fins)
    cr.set_source_rgba(*RED, 0.22 * heat); cr.rectangle(140, wy + 30, 800, 290); cr.fill()
    cr.set_source_rgb(*INK)
    cr.rectangle(140, wy, g0 - 140, 30); cr.fill()
    cr.rectangle(g1, wy, 940 - g1, 30); cr.fill()
    cr.rectangle(126, wy, 28, 320); cr.fill(); cr.rectangle(926, wy, 28, 320); cr.fill()
    cr.set_source_rgb(*GLASS); cr.rectangle(g0, wy + 9, g1 - g0, 12); cr.fill()
    draw_text(cr, text_surf("Trong nhà", F_BOLD, 34, GREY), 540, wy + 270, anchor="bc")
    # mặt trời thấp, lệch bên
    sp = ease(lt / 0.6)
    sun(cr, 170, 800, 56, lt, alpha=sp)
    draw_text(cr, text_surf("Nắng xiên", F_BLACK, 40, SUNC), 250, 800, anchor="ml", alpha=sp)
    dx, dy = norm(1, 0.55)
    FD = 110                      # độ sâu lam
    fxs = [g0 + 10 + k * 64 for k in range(8)]
    ang = math.pi / 2 - 0.55 * rot   # lam đứng: vuông góc tường, rồi xoay chắn nắng
    if fins > 0:
        for k, fx in enumerate(fxs):
            fk = ease((lt - 1.9 - k * 0.05) / 0.35)
            cx_, cy_ = fx, wy - FD / 2
            slat(cr, cx_, cy_, ang, FD * fk, 14, alpha=fk)
        lab = "Lam đứng" if rot < 0.5 else "Lam xoay"
        draw_text(cr, text_surf(lab, F_BOLD, 38, INK), 860, wy - 150, anchor="br", alpha=fins)
    if lt > 0.5:
        a = ease((lt - 0.5) / 0.4)
        for i in range(5):
            gx = g0 + 60 + i * 85
            if fins < 0.5:
                ex, ey = gx, wy + 15
                ray(cr, lt, ex, ey, dx, dy, 480, i, alpha=a * (1 - fins * 2))
                cr.set_source_rgba(*SUNC, 0.35 * a * (1 - fins * 2)); cr.set_line_width(6)
                cr.move_to(ex, ey); cr.line_to(ex + 240 * dx, ey + 240 * dy); cr.stroke()
            else:
                f = max(x for x in fxs if x <= gx - 8)
                ey = wy - (gx - f) * dy / dx
                ray(cr, lt, f - 4, ey, dx, dy, 420, i, alpha=a * (fins - 0.5) * 2)
    if 0.9 < lt < 2.2:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 1.8) / 0.4))
        draw_text(cr, text_surf("Nắng lọt sâu vào phòng", F_BLACK, 46, RED), 540, wy + 70, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Đông / Tây → lam đứng hoặc lam xoay")


def scene_outside(cr, lt, d):
    lesson_header(cr, lt, 3, "Lam ngoài hay trong?", "Nắng đã qua kính thì nhiệt kẹt trong nhà.", label="3/3")
    small_label(cr, "MẶT CẮT", 980, 720, anchor="tr", alpha=ease((lt - 0.3) / 0.4))
    gx = 470
    top, gy = 840, 1460
    mv = ease_io((lt - 2.2) / 0.8)         # rèm/lam chuyển từ trong ra ngoài
    sx = lerp(gx + 90, gx - 90, mv)
    heat = ease_io((lt - 0.6) / 1.0) * (1 - mv)
    cr.set_source_rgba(*RED, 0.24 * heat); cr.rectangle(gx + 15, top + 12, 960 - gx - 15, gy - top - 12); cr.fill()
    cr.set_source_rgba(*BLUE, 0.12 * mv); cr.rectangle(gx + 15, top + 12, 960 - gx - 15, gy - top - 12); cr.fill()
    cr.set_source_rgb(*INK); cr.rectangle(gx - 10, top - 10, 960 - gx + 10, 22); cr.fill()
    cr.set_source_rgb(*GLASS); cr.rectangle(gx - 8, top + 12, 16, gy - top - 12); cr.fill()
    draw_text(cr, text_surf("Kính", F_BOLD, 34, BLUE), gx, gy + 40, anchor="tc")
    ground(cr, gy, 120, 960)
    draw_text(cr, text_surf("Trong nhà", F_BOLD, 34, GREY), 940, top + 40, anchor="tr")
    draw_text(cr, text_surf("Ngoài", F_BOLD, 34, GREY), 140, gy - 20, anchor="bl")
    sp = ease(lt / 0.6)
    sun(cr, 150, 880, 46, lt, alpha=sp)
    # lam
    for k in range(9):
        slat(cr, sx, top + 70 + k * 64, -0.6, 90, 12)
    lab = "Lam trong nhà" if mv < 0.5 else "Lam ngoài kính"
    draw_text(cr, text_surf(lab, F_BOLD, 36, RED if mv < 0.5 else GREEN), sx, top - 24, anchor="bc")
    dx, dy = norm(1, 0.75)
    if lt > 0.4:
        a = ease((lt - 0.4) / 0.4)
        for i in range(4):
            yy = top + 150 + i * 120
            ray(cr, lt, sx - 30, yy, dx, dy, 420, i, alpha=a)
    # sóng nhiệt
    if heat > 0.05:
        for i in range(4):
            wavy_arrow(cr, gx + 150 + i * 90, gy - 60, gy - 300, RED, lt * 6 + i, alpha=heat)
        draw_text(cr, text_surf("Nhiệt kẹt\ntrong phòng", F_BLACK, 48, RED, lh=1.1), 940, top + 110, anchor="tr", alpha=heat)
    if mv > 0.05:
        for i in range(3):
            wavy_arrow(cr, gx - 300 + i * 70, gy - 90, gy - 330, RED, lt * 6 + i, alpha=mv * 0.8)
        draw_text(cr, text_surf("Nhiệt dừng\nngoài kính", F_BLACK, 48, GREEN, lh=1.1), 940, top + 110, anchor="tr", alpha=ease((lt - 2.8) / 0.4))
    fix_chip(cr, lt, 3.5, "Lam đặt ngoài kính mới chặn được nhiệt")


SCENES = [(scene_hook, 3.0), (scene_south, 5.0), (scene_eastwest, 5.0), (scene_outside, 5.0),
          (make_outro("Nhà bạn", "hướng nào?", "Comment để A3 gợi ý loại lam"), 2.5)]
POPS = [(1.6, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
