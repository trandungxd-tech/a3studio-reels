"""Reel 12 - Ánh sáng tự nhiên: tắt đèn ban ngày"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WALL = (0.93, 0.90, 0.84)
DARKWALL = (0.36, 0.33, 0.31)
NIGHT = (0.10, 0.11, 0.18)
LIGHT = (1.0, 0.86, 0.38)
FROST = (0.86, 0.92, 0.95)

# ---------- helpers ----------
def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def bulb(cr, x, y, on, alpha=1.0, t=0.0):
    """Bóng đèn treo trần: on = 0..1 (sáng)."""
    if alpha <= 0: return
    cr.save()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.move_to(x, y - 70); cr.line_to(x, y - 30); cr.stroke()
    if on > 0.02:
        g = cairo.RadialGradient(x, y, 10, x, y, 150)
        g.add_color_stop_rgba(0, 1.0, 0.85, 0.3, 0.55 * on * alpha * (0.9 + 0.1 * math.sin(t * 9)))
        g.add_color_stop_rgba(1, 1.0, 0.85, 0.3, 0)
        cr.set_source(g); cr.arc(x, y, 150, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*lerpc((0.8, 0.78, 0.74), YEL, on), alpha); cr.arc(x, y, 30, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(6); cr.stroke()
    cr.rectangle(x - 16, y - 44, 32, 18); cr.fill()
    cr.restore()

def room_shell(cr, xl, xr, yc, yf, alpha=1.0, wall_col=INK, win=None, inner=None):
    """Mặt cắt phòng: tường trái có ô cửa sổ win=(y1, y2); inner = màu lớp trát trong (tường, trần)."""
    cr.save()
    if inner is not None:
        cr.set_source_rgba(*inner, alpha)
        cr.rectangle(xl, yc, xr - xl, 22); cr.fill()               # trần
        cr.rectangle(xr - 22, yc, 22, yf - yc); cr.fill()            # tường phải
        if win:
            cr.rectangle(xl, yc, 22, win[0] - yc); cr.fill(); cr.rectangle(xl, win[1], 22, yf - win[1]); cr.fill()
        else:
            cr.rectangle(xl, yc, 22, yf - yc); cr.fill()
    cr.set_source_rgba(*wall_col, alpha); cr.set_line_width(14)
    cr.move_to(xl - 40, yc); cr.line_to(xr + 7, yc); cr.line_to(xr + 7, yf); cr.stroke()
    if win:
        cr.move_to(xl - 7, yc); cr.line_to(xl - 7, win[0]); cr.move_to(xl - 7, win[1]); cr.line_to(xl - 7, yf); cr.stroke()
        # khung kính
        cr.set_source_rgba(0.6, 0.8, 0.9, 0.6 * alpha); cr.rectangle(xl - 12, win[0], 10, win[1] - win[0]); cr.fill()
        cr.set_source_rgba(*INK, alpha); cr.set_line_width(4); cr.rectangle(xl - 14, win[0], 14, win[1] - win[0]); cr.stroke()
    else:
        cr.move_to(xl - 7, yc); cr.line_to(xl - 7, yf); cr.stroke()
    # sàn
    cr.set_line_width(12); cr.move_to(xl - 60, yf); cr.line_to(xr + 40, yf); cr.stroke()
    cr.set_line_width(4)
    for i in range(int(xl) - 50, int(xr) + 40, 36):
        cr.move_to(i, yf + 6); cr.line_to(i - 22, yf + 30)
    cr.stroke(); cr.restore()

def beam(cr, xw, y1, y2, yf, xr, slope, alpha):
    """Vệt nắng từ ô cửa (xw, y1..y2) chiếu xuống sàn yf, cắt ở tường phải xr. Trả về x chạm sàn xa nhất."""
    if alpha <= 0: return xw
    xa = xw + (yf - y1) / slope; xb = xw + (yf - y2) / slope
    cr.save(); cr.rectangle(xw, 0, xr - xw, yf); cr.clip()
    g = cairo.LinearGradient(xw, y1, xa, yf)
    g.add_color_stop_rgba(0, *LIGHT, 0.75 * alpha); g.add_color_stop_rgba(1, *LIGHT, 0.45 * alpha)
    cr.set_source(g)
    cr.move_to(xw, y1); cr.line_to(xw, y2); cr.line_to(xb, yf); cr.line_to(xa, yf); cr.close_path(); cr.fill()
    cr.restore()
    # mảng sáng trên sàn
    cr.save(); cr.set_source_rgba(*YEL, alpha); cr.rectangle(min(xb, xr), yf - 10, max(0, min(xa, xr) - xb), 12); cr.fill(); cr.restore()
    return min(xa, xr)

def dark(cr, x, y, w, h, a):
    if a <= 0: return
    cr.save(); cr.set_source_rgba(*NIGHT, a); cr.rectangle(x, y, w, h); cr.fill(); cr.restore()

def path_arrows(cr, pts, prog, color, alpha=1.0, width=9):
    """Vẽ đường gấp khúc pts tới tiến độ prog (0..len-1), mỗi đoạn một mũi tên."""
    for i in range(len(pts) - 1):
        f = clamp(prog - i)
        if f <= 0: break
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        arrow(cr, x1, y1, lerp(x1, x2, f), lerp(y1, y2, f), color, width=width, head=26, alpha=alpha)

def stairs(cr, x1, x2, ybot, ytop, n=7, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(7)
    cr.move_to(x1, ybot)
    for i in range(n):
        x = lerp(x1, x2, i / n); y = lerp(ybot, ytop, (i + 1) / n)
        cr.line_to(x, y); cr.line_to(lerp(x1, x2, (i + 1) / n), y)
    cr.stroke(); cr.restore()

def frosted(cr, x, y, w, h, alpha=1.0):
    cr.save(); cr.set_source_rgba(*FROST, alpha); cr.rectangle(x, y, w, h); cr.fill()
    cr.rectangle(x, y, w, h); cr.clip()
    cr.set_source_rgba(1, 1, 1, 0.9 * alpha); cr.set_line_width(4)
    for k in range(-int(h), int(w), 16):
        cr.move_to(x + k, y + h); cr.line_to(x + k + h, y)
    cr.stroke(); cr.reset_clip()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(5); cr.rectangle(x, y, w, h); cr.stroke(); cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Ban ngày", F_BLACK, 132, INK)
    s2 = text_surf("nhà bạn vẫn", F_SERIF, 86, INK, serif_w=b"Bold")
    s3 = text_surf("phải bật đèn?", F_BLACK, 124, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 270 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 440 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.2) / 0.45)
    if lt > 1.2:
        highlight(cr, 80, 590, s3.get_width() - 8, 116, ease((lt - 1.5) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 580 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # phòng tối giữa ban ngày, đèn vẫn bật
    pa = ease((lt - 0.2) / 0.5)
    xl, xr, yc, yf = 300, 940, 930, 1440
    sun(cr, 150, 900, 56, lt, alpha=pa)
    dark(cr, xl, yc, xr - xl, yf - yc, 0.55 * pa)
    on = ease((lt - 0.9) / 0.3)
    room_shell(cr, xl, xr, yc, yf, alpha=pa, win=(1260, 1380))
    bulb(cr, 640, yc + 110, on, alpha=pa, t=lt)
    beam(cr, xl, 1260, 1380, yf, xr, 0.9, 0.8 * pa)
    if lt > 1.8:
        q = back((lt - 1.8) / 0.4)
        draw_text(cr, text_surf("Tối", F_BLACK, 64, (1, 1, 1)), 830, 1180, anchor="mc", scale=max(0.05, q))

def scene_window(cr, lt, d):
    lesson_header(cr, lt, 1, "Cửa sổ đặt cao", "Đưa ánh sáng sâu vào phòng.", label="1/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.9)
    xl, xr, yc, yf = 200, 940, 800, 1340
    sun(cr, 110, 680, 46, lt, alpha=ease(lt / 0.6))
    wy1 = lerp(1120, 840, fix); wy2 = wy1 + 150
    dark(cr, xl, yc, xr - xl, yf - yc, (0.42 - 0.3 * fix) * pa)
    room_shell(cr, xl, xr, yc, yf, alpha=pa, win=(wy1, wy2))
    reach = beam(cr, xl, wy1, wy2, yf, xr - 7, 0.72, pa)
    bulb(cr, 760, yc + 100, (1 - fix) * ease((lt - 0.5) / 0.3), alpha=pa, t=lt)
    # chiều sâu ánh sáng trên sàn
    if lt > 0.8:
        q = ease((lt - 0.8) / 0.4)
        yy = yf + 70
        arrow(cr, xl, yy, reach, yy, GREEN if fix > 0.5 else RED, width=9, head=26, alpha=q)
        lab = "Sáng sâu" if fix > 0.5 else "Sáng nông"
        draw_text(cr, text_surf(lab, F_BLACK, 44, GREEN if fix > 0.5 else RED), xl, yy + 24, alpha=q)
    if 0.9 < lt < 2.3:
        q = ease((lt - 0.9) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        draw_text(cr, text_surf("Góc trong tối", F_BLACK, 46, (1, 1, 1)), xr - 40, yc + 230, anchor="tr", alpha=q)
    if fix > 0.6:
        q = back((lt - 2.9) / 0.4)
        if lt > 2.9:
            draw_text(cr, text_surf("Tắt đèn", F_BLACK, 50, INK), 760, yc + 190, anchor="tc", scale=max(0.05, q))
    fix_chip(cr, lt, 3.4, "Cửa sổ cao – sáng vào sâu")

def scene_reflect(cr, lt, d):
    lesson_header(cr, lt, 2, "Tường, trần màu sáng", "Giúp phản xạ ánh sáng khắp phòng.", label="2/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 2.1) / 0.8)
    xl, xr, yc, yf = 200, 940, 800, 1360
    sun(cr, 110, 680, 46, lt, alpha=ease(lt / 0.6))
    dark(cr, xl, yc, xr - xl, yf - yc, (0.38 - 0.3 * fix) * pa)
    inner = lerpc(DARKWALL, (0.99, 0.98, 0.95), fix)
    room_shell(cr, xl, xr, yc, yf, alpha=pa, win=(840, 990), inner=inner)
    beam(cr, xl, 840, 990, yf, xr - 7, 0.9, 0.8 * pa)
    pts = [(xl + 20, 900), (590, 1345), (720, 825), (918, 1060), (700, 1345), (420, 825)]
    if lt < 2.1:
        # tường tối: ánh sáng bị hút, dừng ở sàn
        pr = clamp((lt - 0.7) / 0.7) * 1.0
        path_arrows(cr, pts[:2], pr, (0.96, 0.62, 0.1), alpha=pa)
        if lt > 1.4:
            q = ease((lt - 1.4) / 0.3) * (1 - ease((lt - 1.9) / 0.2))
            bad_x(cr, 590, 1300, 26, alpha=q)
            draw_text(cr, text_surf("Màu tối hút sáng", F_BLACK, 50, RED), W / 2, yf + 60, anchor="tc", alpha=q)
    else:
        pr = clamp((lt - 2.3) / 1.6) * (len(pts) - 1)
        path_arrows(cr, pts, pr, (0.96, 0.62, 0.1), alpha=pa)
        q = ease((lt - 2.6) / 0.4)
        draw_text(cr, text_surf("Ánh sáng dội khắp phòng", F_BLACK, 48, GREEN), W / 2, yf + 60, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Sơn tường, trần màu sáng")

def scene_well(cr, lt, d):
    lesson_header(cr, lt, 3, "Giếng trời, kính mờ", "Cho cầu thang và WC.", label="3/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.6) / 0.9)
    x0, x1, ground, fh = 160, 920, 1450, 190
    top = ground - 3 * fh
    sx1, sx2 = 470, 650           # ô cầu thang + giếng trời
    wx1 = 700                     # WC tầng 2, bên phải
    sun(cr, 820, 640, 46, lt, alpha=ease(lt / 0.6))
    # bên trong tối dần sáng
    dark(cr, x0, top, x1 - x0, 3 * fh, (0.45 - 0.33 * fix) * pa)
    # cột sáng giếng trời
    if fix > 0:
        g = cairo.LinearGradient(0, top, 0, ground)
        g.add_color_stop_rgba(0, *LIGHT, 0.85 * fix); g.add_color_stop_rgba(1, *LIGHT, 0.25 * fix)
        cr.set_source(g); cr.move_to(sx1, top); cr.line_to(sx2, top); cr.line_to(sx2 + 20, ground); cr.line_to(sx1 - 20, ground); cr.close_path(); cr.fill()
        for i in range(3):
            ph = (lt * 0.7 + i / 3) % 1
            yy = lerp(top - 90, ground - 80, ph)
            arrow(cr, sx1 + 40 + i * 50, yy - 70, sx1 + 40 + i * 50, yy, (0.96, 0.62, 0.1), width=8, head=22, alpha=fix * min(1, 2.5 * (1 - ph)))
    # khung nhà
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(12)
    cr.move_to(x0, ground); cr.line_to(x0, top); cr.move_to(x1, ground); cr.line_to(x1, top); cr.stroke()
    # mái: đặc, chừa ô giếng trời có kính
    cr.rectangle(x0 - 30, top - 26, sx1 - x0 + 30, 30); cr.fill(); cr.rectangle(sx2, top - 26, x1 - sx2 + 30, 30); cr.fill()
    cr.set_source_rgba(0.6, 0.8, 0.9, pa * fix + 0.0); cr.rectangle(sx1, top - 60, sx2 - sx1, 10); cr.fill()
    cr.set_source_rgba(*INK, pa * fix); cr.set_line_width(5)
    cr.move_to(sx1, top - 26); cr.line_to(sx1, top - 60); cr.line_to(sx2, top - 60); cr.line_to(sx2, top - 26); cr.stroke()
    cr.set_source_rgba(*INK, pa * (1 - fix)); cr.rectangle(sx1, top - 26, sx2 - sx1, 30); cr.fill()
    # sàn các tầng, chừa lỗ thông tầng ở ô cầu thang
    cr.set_source_rgba(*INK, pa)
    for i in range(1, 3):
        y = ground - fh * i - 10
        cr.rectangle(x0, y, sx1 - x0, 20); cr.fill(); cr.rectangle(sx2, y, x1 - sx2, 20); cr.fill()
    cr.set_line_width(8); cr.move_to(x0 - 100, ground); cr.line_to(x1 + 100, ground); cr.stroke()
    cr.restore()
    for i in range(3):
        stairs(cr, sx1 + 10, sx2 - 10, ground - fh * i - (10 if i else 0), ground - fh * (i + 1) + 10, alpha=pa)
    # WC tầng 2: vách + cửa sổ kính mờ ở tường ngoài
    yb, yt = ground - fh, ground - 2 * fh
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(wx1, yb - 10); cr.line_to(wx1, yt + 10); cr.stroke()
    if fix > 0:
        g = cairo.RadialGradient(x1, (yb + yt) / 2, 10, x1, (yb + yt) / 2, 230)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.75 * fix); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        cr.save(); cr.rectangle(wx1, yt + 10, x1 - wx1, fh - 20); cr.clip(); cr.set_source(g); cr.paint(); cr.restore()
    frosted(cr, x1 - 10, yt + 50, 20, 90, alpha=pa * max(0.25, fix))
    if fix > 0.3:
        q = ease((lt - 2.4) / 0.4)
        draw_text(cr, text_surf("Giếng trời", F_BLACK, 40, INK), (sx1 + sx2) / 2, top - 72, anchor="bc", alpha=q)
        draw_text(cr, text_surf("Cầu thang", F_BOLD, 34, INK), x0 + 30, ground - fh + 40, alpha=q)
        draw_text(cr, text_surf("WC", F_BLACK, 40, INK), (wx1 + x1) / 2, yt + 40, anchor="tc", alpha=q)
        draw_text(cr, text_surf("Kính mờ:\nsáng, vẫn kín", F_BOLD, 32, BLUE, lh=1.1), x1 - 24, yb + 30, anchor="tr", alpha=q)
    if 0.7 < lt < 1.9:
        q = ease((lt - 0.7) / 0.3) * (1 - ease((lt - 1.5) / 0.3))
        draw_text(cr, text_surf("Thang, WC tối om", F_BLACK, 50, (1, 1, 1)), W / 2, top + 60, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Giếng trời cho thang, kính mờ cho WC")


SCENES = [(scene_hook, 3.0), (scene_window, 5.0), (scene_reflect, 5.0), (scene_well, 5.0),
          (make_outro("Ban ngày nhà bạn", "có bật đèn?", "Comment Có / Không nhé"), 2.5)]
POPS = [(1.2, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
