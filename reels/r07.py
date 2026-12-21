"""Reel 07 - Bếp chuẩn kích thước – nấu không mỏi lưng"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WOOD = (0.80, 0.66, 0.48)
STONE = (0.42, 0.42, 0.42)

# ---------- helpers ----------
def dim(cr, x1, y1, x2, y2, color, p=1.0, width=6, tick=18):
    """Đường kích thước có gạch hai đầu, vẽ dần theo p."""
    if p <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang), math.cos(ang)
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    cr.save(); cr.set_source_rgb(*color); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(ex, ey); cr.stroke()
    for (px, py) in ((x1, y1), (ex, ey)):
        cr.move_to(px - nx * tick, py - ny * tick); cr.line_to(px + nx * tick, py + ny * tick)
    cr.stroke(); cr.restore()

def ground_line(cr, x1, x2, y):
    cr.save(); cr.set_source_rgb(*INK); cr.set_line_width(8); cr.move_to(x1, y); cr.line_to(x2, y); cr.stroke()
    cr.set_line_width(4)
    for i in range(int(x1) + 20, int(x2), 36):
        cr.move_to(i, y + 4); cr.line_to(i - 24, y + 30)
    cr.stroke(); cr.restore()

def counter(cr, x, G, depth, h, S, alpha=1.0):
    """Mặt cắt tủ bếp dưới: thân gỗ + mặt đá. x = mép trước (bên trái), tủ chạy sang phải."""
    top = G - h
    cr.save()
    cr.set_source_rgba(*WOOD, 0.55 * alpha); cr.rectangle(x + 4, top + 4 * S, depth - 4, h - 4 * S); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.rectangle(x + 4, top + 4 * S, depth - 4, h - 4 * S); cr.stroke()
    # toe kick
    cr.set_source_rgba(*PAPER, alpha); cr.rectangle(x, G - 10 * S, 7 * S, 10 * S - 4); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(6)
    cr.move_to(x + 4, G - 10 * S); cr.line_to(x + 7 * S, G - 10 * S); cr.line_to(x + 7 * S, G); cr.stroke()
    # stone top
    cr.set_source_rgba(*STONE, alpha); cr.rectangle(x - 2 * S, top, depth + 2 * S, 4 * S); cr.fill()
    cr.restore()
    return top

def cook(cr, fx, G, S, height_cm, lean, alpha=1.0, strain=0.0, t=0.0):
    """Người nấu nhìn nghiêng, quay mặt sang phải. lean = góc cúi lưng (rad)."""
    hip_y = G - 0.53 * height_cm * S
    torso = 0.30 * height_cm * S
    hr = 0.065 * height_cm * S
    hx, hy = fx, hip_y
    sx, sy = hx + torso * math.sin(lean), hy - torso * math.cos(lean)
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(26)
    # legs
    cr.move_to(fx - 10, G - 6); cr.line_to(hx, hy); cr.line_to(fx + 16, G - 6); cr.stroke()
    # torso (curved when straining)
    col = lerpc(INK, RED, strain)
    cr.set_source_rgba(*col, alpha)
    mx, my = (hx + sx) / 2 - 26 * math.sin(lean) * strain * 1.3, (hy + sy) / 2 - 20 * strain
    cr.move_to(hx, hy); cr.curve_to(mx, my, mx, my, sx, sy); cr.stroke()
    # head
    nx_, ny_ = sx + (hr + 14) * math.sin(lean * 0.8), sy - (hr + 14) * math.cos(lean * 0.8)
    cr.set_source_rgba(*INK, alpha); cr.arc(nx_, ny_, hr, 0, 2 * math.pi); cr.fill()
    # arm towards counter
    cr.set_line_width(20)
    ex, ey = sx + 0.20 * height_cm * S * math.sin(0.5 + lean * 0.6), sy + 0.20 * height_cm * S * math.cos(0.5 + lean * 0.6)
    cr.move_to(sx, sy); cr.line_to(ex, ey)
    cr.line_to(ex + 0.17 * height_cm * S * math.cos(0.25), ey + 0.17 * height_cm * S * math.sin(0.25)); cr.stroke()
    # strain marks on the lower back
    if strain > 0.05:
        bx, by = hx - 30 - 10 * math.sin(lean), (hy + sy) / 2 + 20
        for i in range(3):
            a = 0.6 + 0.35 * math.sin(t * 10 + i)
            cr.set_source_rgba(*RED, alpha * strain * a); cr.set_line_width(8)
            cr.arc(bx, by, 30 + i * 22, math.pi * 0.7, math.pi * 1.3); cr.stroke()
    cr.restore()
    return ex + 0.17 * height_cm * S * math.cos(0.25), ey + 0.17 * height_cm * S * math.sin(0.25)

def pot(cr, x, y, t, alpha=1.0, w=110, h=70):
    cr.save()
    cr.set_source_rgba(*INK, alpha); rrect(cr, x - w / 2, y - h, w, h, 10); cr.fill()
    cr.rectangle(x - w / 2 - 22, y - h + 10, 22, 10); cr.fill(); cr.rectangle(x + w / 2, y - h + 10, 22, 10); cr.fill()
    cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        cr.set_source_rgba(*GREY, alpha * (1 - ph) * 0.8)
        xx = x - 30 + i * 30
        cr.move_to(xx, y - h - 10 - ph * 60)
        cr.curve_to(xx + 14, y - h - 30 - ph * 60, xx - 14, y - h - 50 - ph * 60, xx, y - h - 70 - ph * 60); cr.stroke()
    cr.restore()

def bad_x(cr, x, y, r, alpha=1.0):
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Nấu ăn", F_BLACK, 120, INK)
    s2 = text_surf("mỏi lưng?", F_BLACK, 150, RED)
    s3 = text_surf("Có thể mặt bếp", F_SERIF, 76, INK, serif_w=b"Bold")
    s4 = text_surf("sai chiều cao.", F_BLACK, 104, INK)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 300 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.35) / 0.4)
    if lt > 0.35:
        draw_text(cr, s2, 80 + s2.get_width() / 2, 430 + s2.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p2))
    p3 = ease((lt - 1.2) / 0.35); draw_text(cr, s3, 80, 620 + 40 * (1 - p3), alpha=p3)
    p4 = ease((lt - 1.6) / 0.35)
    if p4 > 0:
        highlight(cr, 80, 745, s4.get_width() - 8, 104, ease((lt - 1.9) / 0.35))
        draw_text(cr, s4, 80, 725 + 30 * (1 - p4), alpha=p4)
    # cook bending over a low counter
    S, G = 4.0, 1480
    pa = ease(lt / 0.5)
    ground_line(cr, 120, 980, G)
    top = counter(cr, 560, G, 300, 70 * S, S, alpha=pa)
    pot(cr, 700, top, lt, alpha=pa)
    strain = ease((lt - 0.6) / 0.6)
    cook(cr, 380, G, S, 165, lerp(0.35, 0.85, strain), alpha=pa, strain=strain, t=lt)

def scene_height(cr, lt, d):
    lesson_header(cr, lt, 1, "Mặt bếp cao ~85–90 cm", "Chỉnh theo người nấu chính.", label="1/3")
    S, G = 4.6, 1450
    ground_line(cr, 120, 980, G)
    rise = ease_io((lt - 1.6) / 0.9)
    # after fix: cook height varies a little, counter follows within 85–90
    var = 0.5 + 0.5 * math.sin((lt - 3.0) * 2.2) if lt > 3.0 else 0.5
    k = ease((lt - 3.0) / 0.4)
    hc = lerp(165, lerp(158, 172, var), k)
    ok_h = lerp(87.5, lerp(85, 90, var), k)
    ch = lerp(70, ok_h, rise)
    top = counter(cr, 560, G, 300, ch * S, S)
    pot(cr, 700, top, lt)
    strain = 1 - rise
    cook(cr, 380, G, S, hc, lerp(0.85, 0.12, rise), strain=strain, t=lt)
    # bad label
    if lt < 2.4:
        q = ease((lt - 0.7) / 0.35) * (1 - ease((lt - 1.6) / 0.4))
        draw_text(cr, text_surf("Quá thấp → cúi lưng", F_BLACK, 54, RED), 80, 610, anchor="tl", alpha=q)
    # dimension
    pd = ease((lt - 2.3) / 0.4)
    dx = 920
    dim(cr, dx, G, dx, top, BLUE, pd)
    if pd > 0:
        s = text_surf("85–90 cm", F_BLACK, 60, BLUE)
        sx_ = W - 80 - s.get_width()
        highlight(cr, sx_, top - 210, s.get_width() - 8, 66, ease((lt - 2.6) / 0.4), alpha=pd)
        draw_text(cr, s, sx_, top - 220, anchor="tl", alpha=pd)
    if lt > 3.2:
        draw_text(cr, text_surf("tùy chiều cao người nấu", F_SERIF, 38, INK, serif_w=b"Medium"), W - 80, top - 140,
                  anchor="tr", alpha=ease((lt - 3.2) / 0.4))
    fix_chip(cr, lt, 3.5, "Mặt bếp ~85–90 cm, theo người nấu chính")

def scene_depth(cr, lt, d):
    lesson_header(cr, lt, 2, "Độ sâu & tủ trên", "Sâu mặt bếp ~60 cm; tủ trên cách mặt đá ~60–70 cm.", label="2/3")
    S, G = 4.6, 1480
    wall = 960
    pr = ease(lt / 0.6)
    ground_line(cr, 120, wall + 40, G)
    # wall
    cr.set_source_rgba(*INK, pr); cr.rectangle(wall, 640, 26, G - 640); cr.fill()
    d60 = 60 * S
    x0 = wall - d60
    top = counter(cr, x0, G, d60, 87.5 * S, S, alpha=pr)
    # wall cabinet: gap oscillates within 60–70 cm
    osc = 0.5 + 0.5 * math.sin((lt - 1.6) * 2.0) if lt > 1.6 else 0.5
    gap = lerp(60, 70, osc) * S
    pw = ease((lt - 0.5) / 0.5)
    wb = top - gap
    wd = 34 * S
    cr.save()
    cr.set_source_rgba(*WOOD, 0.55 * pw); cr.rectangle(wall - wd, wb - 110, wd, 110); cr.fill()
    cr.set_source_rgba(*INK, pw); cr.set_line_width(8); cr.move_to(wall - wd, wb - 110); cr.line_to(wall - wd, wb); cr.line_to(wall, wb); cr.stroke()
    cr.restore()
    # cook at counter
    cook(cr, x0 - 200, G, S, 165, 0.15, alpha=pr, t=lt)
    # depth dim
    p1 = ease((lt - 0.9) / 0.4)
    dim(cr, x0 - 2 * S, top + 70, wall, top + 70, BLUE, p1)
    s1 = text_surf("~60 cm", F_BLACK, 54, BLUE)
    draw_text(cr, s1, (x0 + wall) / 2, top + 90, anchor="tc", alpha=p1)
    draw_text(cr, text_surf("sâu", F_BOLD, 36, BLUE), (x0 + wall) / 2, top + 150, anchor="tc", alpha=p1)
    # gap dim
    p2 = ease((lt - 1.4) / 0.4)
    gx = x0 + 14
    dim(cr, gx, top, gx, wb, GREEN, p2)
    s2 = text_surf("60–70 cm", F_BLACK, 48, GREEN)
    draw_text(cr, s2, gx + 24, (top + wb) / 2, anchor="ml", alpha=p2)
    draw_text(cr, text_surf("đến tủ trên", F_BOLD, 34, GREEN), gx + 28, (top + wb) / 2 + 40, anchor="tl", alpha=p2)
    fix_chip(cr, lt, 3.4, "Sâu ~60 cm · tủ trên cách ~60–70 cm")

def scene_triangle(cr, lt, d):
    lesson_header(cr, lt, 3, "Tam giác bếp", "Tủ lạnh – chậu rửa – bếp nấu đặt gần nhau.", label="3/3")
    # plan view of an L kitchen
    rx, ry, rw, rh = 140, 640, 800, 800
    pr = ease(lt / 0.6)
    cr.save(); cr.set_source_rgba(*INK, pr); cr.set_line_width(14); cr.rectangle(rx, ry, rw, rh); cr.stroke()
    # counters along top and left
    cr.set_source_rgba(*WOOD, 0.45 * pr)
    cr.rectangle(rx + 7, ry + 7, rw - 14, 120); cr.fill()
    cr.rectangle(rx + 7, ry + 127, 120, rh - 134); cr.fill()
    cr.restore()
    fixp = ease_io((lt - 2.3) / 0.9)
    # positions: bad (spread out) -> good (close triangle)
    P = {
        "fridge": ((rx + rw - 110, ry + rh - 200), (rx + 70, ry + 380)),
        "sink":   ((rx + 200, ry + 67), (rx + 300, ry + 67)),
        "stove":  ((rx + 70, ry + rh - 130), (rx + 560, ry + 67)),
    }
    pos = {k: (lerp(a[0], b[0], fixp), lerp(a[1], b[1], fixp)) for k, (a, b) in P.items()}
    # path between them
    order = ["fridge", "sink", "stove"]
    pl = ease((lt - 0.8) / 0.5)
    col = lerpc(RED, GREEN, fixp)
    if pl > 0:
        cr.save(); cr.set_source_rgba(*col, pl); cr.set_line_width(10); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        if fixp < 0.5: cr.set_dash([26, 18])
        for i, k in enumerate(order + [order[0]]):
            (cr.move_to if i == 0 else cr.line_to)(*pos[k])
        cr.stroke()
        if fixp > 0.5:
            cr.set_source_rgba(*GREEN, 0.15 * fixp)
            for i, k in enumerate(order): (cr.move_to if i == 0 else cr.line_to)(*pos[k])
            cr.close_path(); cr.fill()
        cr.restore()
        # walking dot around the loop
        u = ((lt - 0.8) * (0.55 + 0.6 * fixp)) % 3
        i = int(u); f = ease_io(u - i)
        a, b = pos[order[i]], pos[order[(i + 1) % 3]]
        cr.set_source_rgba(*YEL, pl); cr.arc(lerp(a[0], b[0], f), lerp(a[1], b[1], f), 24, 0, 2 * math.pi); cr.fill_preserve()
        cr.set_source_rgba(*INK, pl); cr.set_line_width(6); cr.stroke()
    # icons
    def label(txt, x, y, anchor):
        draw_text(cr, text_surf(txt, F_BOLD, 34, INK), x, y, anchor=anchor, alpha=pr)
    fx, fy = pos["fridge"]
    cr.set_source_rgba(*INK, pr); rrect(cr, fx - 55, fy - 70, 110, 140, 12); cr.fill()
    cr.set_source_rgba(1, 1, 1, pr); cr.set_line_width(5); cr.move_to(fx - 55, fy - 10); cr.line_to(fx + 55, fy - 10); cr.stroke()
    label("Tủ lạnh", fx, fy + 82, "tc")
    sx, sy = pos["sink"]
    cr.set_source_rgba(*BLUE, pr); rrect(cr, sx - 70, sy - 40, 140, 80, 18); cr.fill()
    cr.set_source_rgba(1, 1, 1, pr); cr.arc(sx, sy, 12, 0, 2 * math.pi); cr.fill()
    label("Chậu rửa", sx, sy + 54, "tc")
    bx, by = pos["stove"]
    cr.set_source_rgba(*INK, pr); rrect(cr, bx - 70, by - 50, 140, 100, 12); cr.fill()
    for ox in (-32, 32):
        cr.set_source_rgba(*RED, pr); cr.arc(bx + ox, by, 22, 0, 2 * math.pi); cr.fill()
    label("Bếp nấu", bx, by + 64, "tc")
    if 1.0 < lt < 2.6:
        q = ease((lt - 1.0) / 0.35) * (1 - ease((lt - 2.2) / 0.4))
        draw_text(cr, text_surf("Đi tới đi lui\nmỏi chân", F_BLACK, 50, RED, lh=1.1), rx + rw - 40, ry + 170, anchor="tr", alpha=q)
    if lt > 3.3:
        draw_text(cr, text_surf("Vài bước là tới", F_BLACK, 52, GREEN), rx + rw - 40, ry + rh - 60, anchor="br", alpha=ease((lt - 3.3) / 0.4))
    fix_chip(cr, lt, 3.6, "Tủ lạnh – chậu rửa – bếp nấu: tam giác gọn")


SCENES = [(scene_hook, 3.0), (scene_height, 5.0), (scene_depth, 5.0), (scene_triangle, 5.0),
          (make_outro("Mặt bếp nhà bạn", "cao bao nhiêu?", "Đo thử rồi comment nhé"), 2.5)]
POPS = [(0.4, 660), (3.0 + 3.5, 990), (8.0 + 3.4, 990), (13.0 + 3.6, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
