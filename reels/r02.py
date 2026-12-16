"""Reel 02 - Cầu thang dễ đi: công thức 2h + b"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

ORANGE = (0.96, 0.62, 0.1)

# ---------- helpers ----------
def stair(cr, x0, yb, risers, tread, reveal=1.0, alpha=1.0, fill=INK, fill_a=0.10, lw=9, end_x=None):
    """Mặt cắt cầu thang đi lên từ trái sang phải. Trả về list (x_trái, x_phải, y) của từng mặt bậc."""
    n = len(risers)
    steps = []
    x, y = x0, yb
    cr.save()
    if reveal < 1:
        cr.rectangle(0, 0, x0 - 20 + (n * tread + 60) * reveal, H); cr.clip()
    cr.new_path(); cr.move_to(x0, yb)
    for i, r in enumerate(risers):
        y -= r; cr.line_to(x, y)
        xr = x + tread if end_x is None or i < n - 1 else end_x
        steps.append((x, xr, y))
        x = xr; cr.line_to(x, y)
    cr.line_to(x, yb); cr.close_path()
    cr.set_source_rgba(*fill, fill_a * alpha); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_MITER); cr.stroke()
    # ground line + hatch
    cr.set_line_width(7); cr.move_to(x0 - 140, yb); cr.line_to(x + 40, yb); cr.stroke()
    cr.set_line_width(4)
    for i in range(-130, int(x - x0) + 40, 36):
        cr.move_to(x0 + i, yb + 4); cr.line_to(x0 + i - 24, yb + 30)
    cr.stroke()
    cr.restore()
    return steps

def dim(cr, x1, y1, x2, y2, color, p=1.0, width=6, tick=18):
    """Đường kích thước có gạch hai đầu, vẽ dần theo p."""
    if p <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang), math.cos(ang)
    ex, ey = lerp(x1, x2, p), lerp(y1, y2, p)
    cr.save(); cr.set_source_rgb(*color); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(ex, ey); cr.stroke()
    for (px, py) in ((x1, y1), (ex, ey)):
        cr.move_to(px - nx * tick - math.cos(ang) * 8, py - ny * tick - math.sin(ang) * 8)
        cr.line_to(px + nx * tick + math.cos(ang) * 8, py + ny * tick + math.sin(ang) * 8)
    cr.stroke(); cr.restore()

def walker(cr, x, y, col=YEL, alpha=1.0, r=26, squash=1.0):
    """Chấm tròn tượng trưng bàn chân/người đi."""
    cr.save(); cr.translate(x, y - r * squash); cr.scale(1 / squash ** 0.5, squash)
    cr.set_source_rgba(*col, alpha); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(7); cr.stroke(); cr.restore()

def hop_pos(steps, u, ground=None, arc=70):
    """u: số bước đã đi (thực). Trả về (x, y) chấm đi trên các mặt bậc."""
    pts = ([ground] if ground else []) + [((a + b) / 2, y) for a, b, y in steps]
    u = clamp(u, 0, len(pts) - 1 - 1e-6)
    i = int(u); f = ease_io(u - i)
    (xa, ya), (xb, yb) = pts[i], pts[i + 1]
    return lerp(xa, xb, f), lerp(ya, yb, f) - arc * math.sin(math.pi * f)

def bad_x(cr, x, y, r, color=RED, alpha=1.0):
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Cầu thang nhà bạn", F_BLACK, 104, INK)
    s2 = text_surf("có làm bạn", F_SERIF, 84, INK, serif_w=b"Bold")
    s3 = text_surf("hụt chân?", F_BLACK, 150, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 470 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.4) / 0.35); draw_text(cr, s2, 80, 610 + 40 * (1 - p2), alpha=p2)
    p3 = back((lt - 0.9) / 0.4)
    if lt > 0.9:
        highlight(cr, 80, 760, s3.get_width() - 8, 140, ease((lt - 1.2) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 735 + s3.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p3)
    # mini stair with a misstep
    risers = [80, 80, 112, 80, 80]
    sp = ease((lt - 0.2) / 0.6)
    steps = stair(cr, 300, 1440, risers, 135, reveal=sp)
    if lt > 0.8:
        ground = (300 - 90, 1440)
        u = (lt - 0.8) * 2.2
        if u < 2.0:
            x, y = hop_pos(steps, u, ground)
            walker(cr, x, y)
        else:
            # trips on the higher step: bump into the nosing and wobble
            k = min(1, (u - 2.0) / 0.5)
            xa = (steps[1][0] + steps[1][1]) / 2; ya = steps[1][2]
            xn = steps[2][0] - 26; yn = ya
            x = lerp(xa, xn, ease(k)); y = yn - 40 * math.sin(math.pi * min(1, k * 1.4)) * 0.6
            wob = math.sin(lt * 30) * 8 * (k >= 1)
            walker(cr, x + wob, y)
            if k >= 1:
                draw_text(cr, text_surf("!", F_BLACK, 110, RED), xn + 10, yn - 90, anchor="bc", alpha=ease((u - 2.5) / 0.3))

def scene_formula(cr, lt, d):
    lesson_header(cr, lt, 1, "Công thức bước chân", "2 × cao bậc + rộng bậc ≈ 60–65 cm.", label="1/3")
    # formula line
    parts = [("2h", RED), (" + ", INK), ("b", BLUE)]
    x = 80; y = 590
    pf = ease((lt - 0.9) / 0.4)
    for txt, col in parts:
        s = text_surf(txt, F_BLACK, 150, col)
        draw_text(cr, s, x, y + 40 * (1 - pf), alpha=pf); x += s.get_width() - 8
    s4 = text_surf("≈ 60–65 cm", F_BLACK, 84, INK)
    p4 = ease((lt - 1.4) / 0.4)
    if p4 > 0:
        highlight(cr, x + 22, y + 66, s4.get_width() - 10, 84, ease((lt - 1.6) / 0.4))
        draw_text(cr, s4, x + 20, y + 58 + 30 * (1 - p4), alpha=p4)
    # stair
    tread, riser = 205, 118
    x0, yb = 200, 1450
    steps = stair(cr, x0, yb, [riser] * 4, tread, reveal=ease(lt / 0.8))
    # h and b dims on step 2
    a, b_, yt = steps[1]
    ph = ease((lt - 0.8) / 0.4); pb = ease((lt - 1.1) / 0.4)
    dim(cr, a + 34, yt + riser, a + 34, yt, RED, ph)
    draw_text(cr, text_surf("h", F_BLACK, 64, RED), a + 62, yt + riser / 2, anchor="ml", alpha=ph)
    dim(cr, a, yt - 34, b_, yt - 34, BLUE, pb)
    draw_text(cr, text_surf("b", F_BLACK, 64, BLUE), (a + b_) / 2, yt - 50, anchor="bc", alpha=pb)
    # walker climbing in rhythm
    if lt > 1.8:
        u = ((lt - 1.8) * 1.4) % 5.0
        x, y = hop_pos(steps, u, (x0 - 95, yb), arc=80)
        walker(cr, x, y, alpha=min(1, (lt - 1.8) / 0.3))
    # stride label
    if lt > 2.2:
        a3, b3, y3 = steps[3]
        draw_text(cr, text_surf("= 1 bước chân thoải mái", F_SERIF, 46, INK, serif_w=b"Medium"), W - 80, 880, anchor="tr",
                  alpha=ease((lt - 2.2) / 0.4))
    fix_chip(cr, lt, 3.4, "Ghi nhớ: 2h + b ≈ 60–65 cm")

def scene_size(cr, lt, d):
    lesson_header(cr, lt, 2, "Kích thước cho nhà ở", "Cao bậc ~15–17 cm, mặt bậc ~26–30 cm.", label="2/3")
    S = 18.0  # px per cm
    osc = 0.5 + 0.5 * math.sin((lt - 1.0) * 2.4) if lt > 1.0 else 0.5
    h_cm = lerp(15, 17, osc); b_cm = lerp(26, 30, 1 - osc)
    r, t = h_cm * S, b_cm * S
    x0, yb = 190, 1440
    steps = stair(cr, x0, yb, [r, r], t, reveal=ease(lt / 0.7), end_x=W - 60)
    a, b_, y1 = steps[0]
    # foot sole on first tread
    pf = ease((lt - 0.9) / 0.4)
    if pf > 0:
        cr.save(); cr.set_source_rgba(*INK, 0.85 * pf)
        fl = 24 * S * 0.95
        rrect(cr, a + 18, y1 - 34 - 20 * (1 - pf), fl, 34, 17); cr.fill(); cr.restore()
    ph = ease((lt - 0.6) / 0.4); pb = ease((lt - 0.9) / 0.4)
    dim(cr, a - 40, yb, a - 40, y1, RED, ph)
    lab_h = text_surf("15–17 cm", F_BLACK, 56, RED)
    draw_text(cr, text_surf("Cao bậc", F_BOLD, 38, RED), a + 30, yb - r / 2 - 36, anchor="ml", alpha=ph)
    draw_text(cr, lab_h, a + 30, yb - r / 2 + 6, anchor="tl", alpha=ph)
    dim(cr, a, y1 - 80, b_, y1 - 80, BLUE, pb)
    draw_text(cr, text_surf("Mặt bậc", F_BOLD, 38, BLUE), (a + b_) / 2, y1 - 170, anchor="bc", alpha=pb)
    draw_text(cr, text_surf("26–30 cm", F_BLACK, 56, BLUE), (a + b_) / 2, y1 - 104, anchor="bc", alpha=pb)
    fix_chip(cr, lt, 3.3, "Cao ~15–17 cm · mặt bậc ~26–30 cm")

def scene_uneven(cr, lt, d):
    lesson_header(cr, lt, 3, "Bậc cao thấp không đều", "Chênh nhau chỉ 1–2 cm đã đủ gây vấp.", label="3/3")
    fixp = ease_io((lt - 3.3) / 0.6)
    base = 92
    risers = [base, base, base, base + 34 * (1 - fixp), base, base]
    x0, yb, tread = 170, 1450, 140
    steps = stair(cr, x0, yb, risers, tread, reveal=ease(lt / 0.7))
    # highlight the bad riser
    a3, _, y3 = steps[3]
    if fixp < 1 and lt > 0.8:
        q = ease((lt - 0.8) / 0.4) * (1 - fixp)
        cr.set_source_rgba(*RED, q); cr.set_line_width(14); cr.move_to(a3, y3 + risers[3]); cr.line_to(a3, y3); cr.stroke()
        draw_text(cr, text_surf("+1–2 cm", F_BLACK, 52, RED), a3 + 24, y3 + risers[3] / 2 + 6, anchor="ml", alpha=q)
    # equal ticks after fix
    if fixp > 0:
        for (a, _, y), r in zip(steps, risers):
            cr.set_source_rgba(*GREEN, fixp); cr.set_line_width(10); cr.move_to(a, y + r); cr.line_to(a, y); cr.stroke()
    # walker
    ground = (x0 - 90, yb)
    if lt > 0.9:
        if lt < 3.3:
            u = (lt - 0.9) * 2.4
            if u < 3.0:
                x, y = hop_pos(steps, u, ground)
                walker(cr, x, y)
            else:
                k = min(1, (u - 3.0) / 0.5)
                xa = (steps[2][0] + steps[2][1]) / 2; ya = steps[2][2]
                x = lerp(xa, a3 - 26, ease(k)); y = ya - 30 * math.sin(math.pi * min(1, k * 1.3))
                wob = math.sin(lt * 32) * 8 * (k >= 1)
                walker(cr, x + wob, y)
                if k >= 1:
                    q = ease((u - 3.5) / 0.3)
                    draw_text(cr, text_surf("Vấp!", F_BLACK, 70, RED), a3 - 20, ya - 80, anchor="br", alpha=q)
        else:
            u = 3.0 + (lt - 3.5) * 2.4 if lt > 3.5 else 3.0
            x, y = hop_pos(steps, u, ground)
            walker(cr, x, y)
    if lt > 1.0:
        draw_text(cr, text_surf("(hình phóng đại để dễ thấy)", F_MED, 30, GREY), W - 80, 1490, anchor="tr",
                  alpha=0.9 * ease((lt - 1.0) / 0.4) * (1 - fixp))
    fix_chip(cr, lt, 3.5, "Mọi bậc phải cao đều nhau")


SCENES = [(scene_hook, 3.0), (scene_formula, 5.0), (scene_size, 5.0), (scene_uneven, 5.0),
          (make_outro("Cầu thang có", "êm chân?", "Đo thử 2h + b rồi comment nhé"), 2.5)]
POPS = [(0.9, 660), (3.0 + 3.4, 990), (8.0 + 3.3, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
