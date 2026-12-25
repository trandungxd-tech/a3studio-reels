"""Reel 11 - Điện mặt trời áp mái: tính từ lúc thiết kế"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

PANEL = (0.16, 0.27, 0.45)
PANEL_LIT = (0.22, 0.42, 0.72)
CELL = (0.55, 0.72, 0.9)
WALL = (0.93, 0.90, 0.84)
WHITE = (1, 1, 1)

# ---------- helpers ----------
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

def bolt(cr, x, y, s, color, alpha=1.0):
    if alpha <= 0 or s <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(8, -40); cr.line_to(-22, 6); cr.line_to(-2, 6); cr.line_to(-10, 40); cr.line_to(22, -8); cr.line_to(2, -8); cr.close_path()
    cr.set_source_rgba(*color, alpha); cr.fill(); cr.restore()

def panel_front(cr, cx, cy, w, h, alpha=1.0, rot=0.0, lit=1.0):
    """Tấm pin nhìn chính diện (lưới cell)."""
    if alpha <= 0: return
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    rrect(cr, -w / 2, -h / 2, w, h, 10); cr.set_source_rgba(*lerpc(PANEL, PANEL_LIT, lit), alpha); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(7); cr.stroke()
    cr.set_source_rgba(*CELL, 0.75 * alpha); cr.set_line_width(3)
    for i in range(1, 6):
        x = -w / 2 + w * i / 6; cr.move_to(x, -h / 2 + 6); cr.line_to(x, h / 2 - 6)
    for j in range(1, 4):
        y = -h / 2 + h * j / 4; cr.move_to(-w / 2 + 6, y); cr.line_to(w / 2 - 6, y)
    cr.stroke(); cr.restore()

def panel_side(cr, x, ybase, L=150, tilt=0.26, leg=40, alpha=1.0, lit=1.0, shade=0.0):
    """Tấm pin mặt cắt: nghiêng hướng về bên trái (phía nắng). x = mép trái, ybase = mặt mái."""
    if alpha <= 0: return
    x2 = x + L * math.cos(tilt); y1 = ybase - leg; y2 = y1 - L * math.sin(tilt)
    cr.save()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(6)
    cr.move_to(x + 12, y1 - 3); cr.line_to(x + 12, ybase); cr.move_to(x2 - 12, y2 + 4); cr.line_to(x2 - 12, ybase); cr.stroke()
    col = lerpc(lerpc(PANEL, PANEL_LIT, lit), GREY, shade)
    cr.set_source_rgba(*col, alpha); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x, y1); cr.line_to(x2, y2); cr.stroke()
    cr.set_source_rgba(*CELL, 0.8 * alpha * (1 - shade)); cr.set_line_width(4)
    cr.move_to(x + 6, y1 - 4); cr.line_to(x2 - 6, y2 - 4); cr.stroke()
    cr.restore()
    return ((x + x2) / 2, (y1 + y2) / 2)

def slab(cr, x1, x2, y, th=30, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.rectangle(x1, y, x2 - x1, th); cr.fill(); cr.restore()

def rays(cr, sx, sy, targets, lt, alpha=1.0, color=YEL):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(6); cr.set_dash([18, 14], -lt * 80)
    for tx, ty in targets:
        cr.move_to(sx, sy); cr.line_to(tx, ty)
    cr.stroke(); cr.set_dash([]); cr.restore()

def wavy_down(cr, x, y1, y2, color, phase, alpha=1.0):
    wavy_arrow(cr, x, y1, y2, color, phase, alpha=alpha, amp=9, width=7)

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Muốn lắp", F_BLACK, 120, INK)
    s2 = text_surf("pin mặt trời?", F_BLACK, 132, PANEL_LIT)
    s3 = text_surf("Đừng đợi", F_SERIF, 78, INK, serif_w=b"Bold")
    s4 = text_surf("xây xong.", F_BLACK, 128, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 270 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.4) / 0.4)
    if lt > 0.4:
        draw_text(cr, s2, 80 + s2.get_width() / 2, 410 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
    p3 = ease((lt - 1.2) / 0.4); draw_text(cr, s3, 80, 640 + 30 * (1 - p3), alpha=p3)
    p4 = back((lt - 1.6) / 0.45)
    if lt > 1.6:
        highlight(cr, 80, 765, s4.get_width() - 8, 116, ease((lt - 1.9) / 0.35))
        draw_text(cr, s4, 80 + s4.get_width() / 2, 755 + s4.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p4))
    # nhà đã xây xong: tấm pin lơ lửng không biết đặt đâu
    pa = ease((lt - 0.2) / 0.5)
    x0, x1, yr, yg = 300, 860, 1230, 1480
    cr.save(); cr.set_source_rgba(*WALL, pa); cr.rectangle(x0, yr, x1 - x0, yg - yr); cr.fill(); cr.restore()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(12); cr.rectangle(x0, yr, x1 - x0, yg - yr); cr.stroke()
    slab(cr, x0 - 30, x1 + 30, yr - 26, 26, pa)
    # tum thang + bồn nước chiếm mái
    cr.set_source_rgba(*WALL, pa); cr.rectangle(620, 1080, 180, 124); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(10); cr.rectangle(620, 1080, 180, 124); cr.stroke()
    cr.set_source_rgba(*GREY, pa); rrect(cr, 650, 1010, 120, 70, 20); cr.fill()
    # cửa sổ
    for wx in (360, 520, 680):
        cr.set_source_rgba(*INK, pa * 0.8); cr.set_line_width(6); cr.rectangle(wx, 1300, 100, 110); cr.stroke()
    sun(cr, 170, 1050, 46, lt, alpha=pa)
    # tấm pin đung đưa
    pp = ease((lt - 0.7) / 0.6)
    bob = 18 * math.sin(lt * 4)
    panel_front(cr, 450, lerp(900, 1110, pp) + bob * pp, 230, 120, alpha=pp, rot=0.18 * math.sin(lt * 3))
    if lt > 1.3:
        q = back((lt - 1.3) / 0.4)
        draw_text(cr, text_surf("?", F_BLACK, 110, RED), 600, 960, anchor="mc", scale=max(0.05, q))

def scene_south(cr, lt, d):
    lesson_header(cr, lt, 1, "Chừa mái hướng Nam", "Không bị bóng bồn nước, tum thang.", label="1/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.9)
    yr = 1180; xl, xr = 140, 940
    sx, sy = 250, 700
    sun(cr, sx, sy, 48, lt, alpha=ease(lt / 0.6))
    # nhà bên dưới
    cr.set_source_rgba(*WALL, pa); cr.rectangle(xl + 20, yr + 30, xr - xl - 40, 270); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(12)
    cr.move_to(xl + 20, yr + 30); cr.line_to(xl + 20, yr + 300); cr.move_to(xr - 20, yr + 30); cr.line_to(xr - 20, yr + 300); cr.stroke()
    slab(cr, xl, xr, yr, 30, pa)
    # tum thang + bồn nước (phía Bắc)
    tx1, tx2, ty = 560, 740, 930
    cr.set_source_rgba(*WALL, pa); cr.rectangle(tx1, ty, tx2 - tx1, yr - ty); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(10); cr.rectangle(tx1, ty, tx2 - tx1, yr - ty); cr.stroke()
    bx1, bx2, by = 590, 710, 850
    cr.set_source_rgba(*GREY, pa); rrect(cr, bx1, by, bx2 - bx1, ty - by - 6, 22); cr.fill()
    draw_text(cr, text_surf("Bồn nước", F_BOLD, 32, INK), (bx1 + bx2) / 2, by - 12, anchor="bc", alpha=pa)
    draw_text(cr, text_surf("Tum thang", F_BOLD, 32, INK), (tx1 + tx2) / 2, ty + 40, anchor="tc", alpha=pa)
    # bóng đổ về phía Bắc
    ex = bx2 + (yr - by) * (bx2 - sx) / (by - sy)
    def ray_y(x): return by + (x - bx2) * (by - sy) / (bx2 - sx)
    sh = ease((lt - 0.4) / 0.5)
    cr.save(); cr.rectangle(xl, 0, xr - xl, yr); cr.clip()
    cr.set_source_rgba(*INK, 0.22 * sh * pa)
    cr.move_to(bx2, by); cr.line_to(xr, ray_y(xr)); cr.line_to(xr, yr); cr.line_to(tx2, yr); cr.line_to(tx2, ty); cr.line_to(bx2, ty); cr.close_path(); cr.fill()
    cr.restore()
    rays(cr, sx, sy, [(bx2, by), (xl + 90, yr), (xl + 330, yr)], lt, alpha=0.7 * pa)
    # hướng
    draw_text(cr, text_surf("NAM", F_BLACK, 40, GREEN if fix > 0.5 else GREY), xl, yr + 330, anchor="tl", alpha=pa)
    draw_text(cr, text_surf("BẮC", F_BLACK, 40, GREY), xr, yr + 330, anchor="tr", alpha=pa)
    # tấm pin: trong bóng (trước) -> trượt sang mái hướng Nam (sau)
    pp = ease((lt - 0.4) / 0.5)
    for i in range(2):
        px = lerp(760 + i * 0, 200 + i * 170, fix)
        if i == 1: px = lerp(760, 370, fix)
        if i == 0: px = lerp(760, 190, fix)
        yy = yr if i == 0 else yr
        if i == 1 and fix < 0.01: continue  # trước: 1 tấm trong bóng
        m = panel_side(cr, px, yy, L=150, alpha=pp if i == 0 else fix, lit=fix, shade=0.7 * (1 - fix))
        if fix > 0.95:
            pulse = 1 + 0.15 * math.sin(lt * 10 + i)
            bolt(cr, m[0], m[1] - 90, 0.8 * pulse, YEL, ease((lt - 2.8) / 0.3))
    if 0.8 < lt < 2.3:
        q = ease((lt - 0.8) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        bad_x(cr, 840, 1070, 28, alpha=q)
        draw_text(cr, text_surf("Bị bóng che", F_BLACK, 56, RED), W / 2, yr + 110, anchor="tc", alpha=q)
    if fix > 0.5:
        q = ease((lt - 2.7) / 0.4)
        s = text_surf("Nắng cả ngày", F_BLACK, 50, INK)
        highlight(cr, xl + 20, 905, s.get_width() - 8, 56, q)
        draw_text(cr, s, xl + 24, 900, alpha=q)
    fix_chip(cr, lt, 3.3, "Mái hướng Nam, không bị bóng che")

def scene_load(cr, lt, d):
    lesson_header(cr, lt, 2, "Tính tải mái", "Chừa sẵn ống luồn dây.", label="2/3")
    pa = ease(lt / 0.5)
    xl, xr, yr, ym, yg = 180, 900, 820, 1130, 1450
    # nhà mặt cắt 2 tầng
    cr.set_source_rgba(*WALL, pa); cr.rectangle(xl, yr + 30, xr - xl, yg - yr - 30); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(14)
    cr.move_to(xl, yr); cr.line_to(xl, yg); cr.move_to(xr, yr); cr.line_to(xr, yg); cr.stroke()
    slab(cr, xl - 30, xr + 30, yr, 30, pa); slab(cr, xl, xr, ym, 24, pa)
    cr.set_source_rgba(*INK, pa); cr.set_line_width(10); cr.move_to(xl - 60, yg); cr.line_to(xr + 60, yg); cr.stroke()
    # pin trên mái
    for i in range(3):
        panel_side(cr, 220 + i * 190, yr, L=160, alpha=ease((lt - 0.2 - 0.12 * i) / 0.4))
    # tải trọng
    la = ease((lt - 0.7) / 0.4)
    if la > 0:
        for i in range(5):
            x = 250 + i * 135
            off = 14 * math.sin(lt * 6 + i)
            arrow(cr, x, yr - 150 + off, x, yr - 6, RED, width=8, head=24, alpha=la * (1 - 0.6 * ease((lt - 2.0) / 0.4)))
        draw_text(cr, text_surf("Tải trọng tấm pin", F_BLACK, 46, RED), (xl + xr) / 2, yr - 170, anchor="bc", alpha=la * (1 - ease((lt - 2.0) / 0.4)))
    # dầm/cột tính đủ
    ok = ease((lt - 1.7) / 0.5)
    if ok > 0:
        cr.set_source_rgba(*GREEN, 0.9 * ok); cr.rectangle(xl - 30, yr, xr - xl + 60, 30); cr.fill()
        cr.rectangle(xl - 7, yr + 30, 14, yg - yr - 30); cr.fill(); cr.rectangle(xr - 7, yr + 30, 14, yg - yr - 30); cr.fill()
        good_check(cr, xl + 80, yr + 100, back((lt - 1.9) / 0.4))
        draw_text(cr, text_surf("Mái tính đủ tải", F_BOLD, 40, GREEN), xl + 130, yr + 100, anchor="ml", alpha=ok)
    # ống luồn dây chừa sẵn: từ mái xuống tủ điện
    cp = ease_io((lt - 2.2) / 1.0)
    px = xr - 70
    pts = [(xr - 90, yr - 60), (px, yr + 30), (px, yg - 150), (px - 140, yg - 150)]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(3)]; tot = sum(seg)
    if cp > 0:
        cr.save(); cr.set_source_rgba(*INK, 1); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        rem = cp * tot; cr.move_to(*pts[0])
        for i in range(3):
            f = clamp(rem / seg[i]); x = lerp(pts[i][0], pts[i + 1][0], f); y = lerp(pts[i][1], pts[i + 1][1], f)
            cr.line_to(x, y); rem -= seg[i]
            if rem <= 0: break
        cr.stroke_preserve(); cr.set_source_rgba(*YEL, 1); cr.set_line_width(6); cr.stroke(); cr.restore()
        # dòng điện chạy trong ống
        if cp >= 1:
            for k in range(4):
                ph = (lt * 0.8 + k / 4) % 1; r = ph * tot
                for i in range(3):
                    if r <= seg[i]:
                        f = r / seg[i]; x = lerp(pts[i][0], pts[i + 1][0], f); y = lerp(pts[i][1], pts[i + 1][1], f); break
                    r -= seg[i]
                cr.set_source_rgba(*RED, 1); cr.arc(x, y, 9, 0, 2 * math.pi); cr.fill()
    # tủ điện
    ta = ease((lt - 2.9) / 0.4)
    if ta > 0:
        bx, by = px - 250, yg - 210
        cr.set_source_rgba(*WHITE, ta); rrect(cr, bx, by, 110, 130, 12); cr.fill_preserve()
        cr.set_source_rgba(*INK, ta); cr.set_line_width(7); cr.stroke()
        bolt(cr, bx + 55, by + 65, 0.9, GREEN, ta)
        draw_text(cr, text_surf("Tủ điện", F_BOLD, 34, INK), bx + 55, by + 145, anchor="tc", alpha=ta)
        s = text_surf("Ống luồn dây", F_BLACK, 44, INK)
        highlight(cr, xl + 60, ym + 70, s.get_width() - 8, 50, ease((lt - 3.0) / 0.4), alpha=ta)
        draw_text(cr, s, xl + 64, ym + 66, alpha=ta)
    fix_chip(cr, lt, 3.4, "Tính tải mái + chừa sẵn ống luồn dây")

def scene_gap(cr, lt, d):
    lesson_header(cr, lt, 3, "Pin cách mái tạo khe gió", "Vừa phát điện, vừa che nắng.", label="3/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 1.9) / 0.8)
    xl, xr, yr, yg = 160, 920, 1020, 1450
    sx, sy = 230, 700
    sun(cr, sx, sy, 48, lt, alpha=ease(lt / 0.6))
    heat = ease_io((lt - 0.4) / 1.0) * (1 - fix)
    # phòng
    cr.set_source_rgba(*WALL, pa); cr.rectangle(xl, yr + 30, xr - xl, yg - yr - 30); cr.fill()
    cr.set_source_rgba(*RED, 0.28 * heat); cr.rectangle(xl, yr + 30, xr - xl, yg - yr - 30); cr.fill()
    cr.set_source_rgba(*BLUE, 0.14 * fix); cr.rectangle(xl, yr + 30, xr - xl, yg - yr - 30); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(14)
    cr.move_to(xl, yr); cr.line_to(xl, yg); cr.move_to(xr, yr); cr.line_to(xr, yg); cr.stroke()
    slab(cr, xl - 30, xr + 30, yr, 30, pa)
    cr.set_source_rgba(*INK, pa); cr.set_line_width(10); cr.move_to(xl - 60, yg); cr.line_to(xr + 60, yg); cr.stroke()
    # nắng chiếu
    leg = 110
    py_hit = lerp(yr, yr - leg - 25, fix)
    rays(cr, sx, sy, [(380, py_hit), (560, py_hit), (740, py_hit)], lt, alpha=0.75 * pa)
    # nhiệt xuyên xuống phòng (trước)
    for i in range(4):
        wavy_down(cr, 300 + i * 160, yr + 50, yr + 230, RED, lt * 6 + i, alpha=heat)
    if 0.8 < lt < 2.3:
        q = ease((lt - 0.8) / 0.3) * (1 - ease((lt - 1.9) / 0.3))
        draw_text(cr, text_surf("Mái hấp nắng → nóng", F_BLACK, 52, RED), (xl + xr) / 2, yr + 300, anchor="tc", alpha=q)
    # pin đặt cao, có khe gió (sau)
    if fix > 0:
        drop = (1 - fix) * 200
        for i in range(3):
            m = panel_side(cr, 220 + i * 230, yr - drop, L=210, tilt=0.18, leg=leg, alpha=fix)
            pulse = 1 + 0.15 * math.sin(lt * 10 + i)
            bolt(cr, m[0] + 20, m[1] - 80, 0.75 * pulse, YEL, ease((lt - 2.7) / 0.3))
        # gió luồn qua khe
        ga = ease((lt - 2.6) / 0.4)
        for k in range(3):
            ph = (lt * 0.7 + k / 3) % 1
            x = lerp(xl - 60, xr - 60, ph)
            arrow(cr, x, yr - 45 - 12 * (k % 2), x + 120, yr - 45 - 12 * (k % 2), BLUE, width=8, head=24, alpha=ga * math.sin(math.pi * ph))
        s = text_surf("Khe gió", F_BLACK, 46, BLUE)
        draw_text(cr, text_surf("↑ Khe gió", F_BLACK, 46, BLUE), xr - 30, yr + 50, anchor="tr", alpha=ga)
        s2 = text_surf("Phòng mát hơn", F_BLACK, 50, INK)
        q = ease((lt - 3.0) / 0.4)
        highlight(cr, (xl + xr) / 2 - s2.get_width() / 2, yr + 210, s2.get_width() - 8, 56, q, color=(0.62, 0.82, 0.95))
        draw_text(cr, s2, (xl + xr) / 2, yr + 205, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Vừa phát điện, vừa che nắng cho mái")


SCENES = [(scene_hook, 3.0), (scene_south, 5.0), (scene_load, 5.0), (scene_gap, 5.0),
          (make_outro("Nhà bạn có định", "lắp pin không?", "Comment Có / Chưa nhé"), 2.5)]
POPS = [(0.6, 660), (3.0 + 3.3, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

# Giọng đọc (viết theo cách đọc): (giây bắt đầu, câu, độ dài tối đa)
VO = [(0.2, "Muốn lắp pin mặt trời? Đừng đợi xây xong.", 2.7),
      (3.4, "Một. Chừa mái hướng Nam, không bị bóng bồn nước hay tum thang.", 4.4),
      (8.4, "Hai. Tính tải mái, chừa sẵn ống luồn dây.", 4.4),
      (13.4, "Ba. Pin đặt cách mái tạo khe gió, vừa phát điện vừa che nắng.", 4.4),
      (18.2, "Inbox A ba Studio để được tư vấn.", 2.1)]

if __name__ == "__main__":
    run(SCENES, POPS, vo=VO)
