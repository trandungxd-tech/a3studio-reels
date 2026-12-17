"""Reel 03 - 5 vị trí ổ cắm hay bị quên"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WHITE = (1, 1, 1)

# ---------- helpers ----------
def socket(cr, x, y, s=1.0, alpha=1.0, glow=0.0, dashed=False, color=INK):
    """Ổ cắm âm tường (tâm x, y), cạnh ~ 74*s px. glow: quầng xanh lá khi vừa xuất hiện."""
    if alpha <= 0 or s <= 0: return
    w = 74 * s
    cr.save()
    if glow > 0:
        g = cairo.RadialGradient(x, y, w * 0.3, x, y, w * 1.4)
        g.add_color_stop_rgba(0, *GREEN, 0.45 * glow * alpha); g.add_color_stop_rgba(1, *GREEN, 0)
        cr.set_source(g); cr.arc(x, y, w * 1.4, 0, 2 * math.pi); cr.fill()
    rrect(cr, x - w / 2, y - w / 2, w, w, 12 * s)
    if dashed:
        cr.set_source_rgba(*color, alpha); cr.set_line_width(5 * s); cr.set_dash([12 * s, 9 * s]); cr.stroke()
        cr.set_dash([])
    else:
        cr.set_source_rgba(*WHITE, alpha); cr.fill_preserve()
        cr.set_source_rgba(*color, alpha); cr.set_line_width(6 * s); cr.stroke()
        for dx in (-13, 13):
            cr.arc(x + dx * s, y, 7 * s, 0, 2 * math.pi); cr.fill()
    cr.restore()

def pop_socket(cr, lt, start, x, y, s=1.0):
    """Ổ cắm bật ra kiểu Vox (back easing) + quầng sáng tắt dần."""
    if lt < start: return 0.0
    p = back((lt - start) / 0.4)
    socket(cr, x, y, s * max(0.05, p), glow=clamp(1 - (lt - start - 0.4) / 0.8))
    return clamp((lt - start) / 0.4)

def cord(cr, pts, p, color=INK, width=7, alpha=1.0):
    """Dây điện mềm đi qua các điểm, vẽ dần theo p."""
    if p <= 0: return
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    n = 40
    # catmull-rom through pts
    P = [pts[0]] + list(pts) + [pts[-1]]
    samples = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            samples.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                       + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    samples.append(pts[-1])
    m = max(2, int(len(samples) * p))
    for i, (sx, sy) in enumerate(samples[:m]):
        (cr.move_to if i == 0 else cr.line_to)(sx, sy)
    cr.stroke(); cr.restore()

def floor(cr, y, x1=60, x2=W - 60, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(7)
    cr.move_to(x1, y); cr.line_to(x2, y); cr.stroke()
    cr.set_line_width(4)
    for x in range(int(x1) + 20, int(x2), 36):
        cr.move_to(x, y + 4); cr.line_to(x - 24, y + 30)
    cr.stroke(); cr.restore()

def box(cr, x, y, w, h, fill=INK, fa=0.10, alpha=1.0, r=10, lw=7):
    rrect(cr, x, y, w, h, r)
    cr.set_source_rgba(*fill, fa * alpha); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(lw); cr.stroke()

def glow(cr, x, y, r, a, col=YEL):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, 0.75 * a); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

def phone(cr, x, y, alpha=1.0, charge=0.0, w=58, h=104):
    """Điện thoại đứng (đáy giữa tại x, y). charge 0..1 tô vạch pin."""
    cr.save()
    rrect(cr, x - w / 2, y - h, w, h, 12)
    cr.set_source_rgba(*INK, alpha); cr.fill()
    rrect(cr, x - w / 2 + 7, y - h + 12, w - 14, h - 26, 5); cr.set_source_rgba(0.25, 0.25, 0.25, alpha); cr.fill()
    if charge > 0:
        bw, bh = w - 26, 16
        bx, by = x - bw / 2, y - h / 2 - bh / 2
        cr.set_source_rgba(*WHITE, alpha); cr.set_line_width(3); cr.rectangle(bx, by, bw, bh); cr.stroke()
        cr.set_source_rgba(*GREEN, alpha); cr.rectangle(bx + 3, by + 3, (bw - 6) * clamp(charge), bh - 6); cr.fill()
    cr.restore()

def bad_x(cr, x, y, r, alpha=1.0):
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Xây xong mới biết", F_BLACK, 100, INK)
    s2 = text_surf("thiếu ổ cắm?", F_BLACK, 140, RED)
    s3 = text_surf("5 vị trí hay bị quên", F_SERIF, 62, INK, serif_w=b"Bold")
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 430 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.45) / 0.4)
    if lt > 0.45:
        highlight(cr, 80, 590, s2.get_width() - 8, 140, ease((lt - 0.75) / 0.35))
        draw_text(cr, s2, 80 + s2.get_width() / 2, 565 + s2.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p2)
    p3 = ease((lt - 1.1) / 0.4); draw_text(cr, s3, 80, 770 + 30 * (1 - p3), alpha=p3)
    # bedside: phone far from the only outlet, long cord stretched across the floor
    fy = 1440
    pa = ease((lt - 0.2) / 0.5)
    floor(cr, fy, alpha=pa)
    box(cr, 110, 1290, 170, fy - 1290, alpha=pa)                  # nightstand
    phone(cr, 195, 1290, alpha=pa)
    socket(cr, 930, 1340, alpha=pa)                               # the only outlet, far away
    # missing outlet spot next to the nightstand
    if lt > 0.9:
        q = ease((lt - 0.9) / 0.3) * (0.6 + 0.4 * math.sin(lt * 9))
        socket(cr, 360, 1180, dashed=True, color=RED, alpha=q)
        draw_text(cr, text_surf("?", F_BLACK, 70, RED), 360, 1100, anchor="bc", alpha=q)
    pc = ease((lt - 0.7) / 1.0)
    taut = ease((lt - 1.8) / 0.5)
    sag = lerp(60, 6, taut)
    cord(cr, [(195, 1280), (300, 1200 + sag), (560, 1250 + sag), (800, 1320), (930, 1340)], pc,
         color=lerpc(INK, RED, taut), width=7)
    if taut > 0.6:
        draw_text(cr, text_surf("dây kéo dài…", F_SERIF, 44, RED, serif_w=b"Medium"), 600, 1215, anchor="bc",
                  alpha=ease((lt - 2.1) / 0.3))


def scene_bed(cr, lt, d):
    lesson_header(cr, lt, 1, "Hai bên đầu giường", "Sạc điện thoại, đèn ngủ.", label="1/3")
    fy = 1440
    pa = ease((lt - 0.2) / 0.6)
    floor(cr, fy, alpha=pa)
    # headboard + bed (elevation, seen from foot of bed)
    box(cr, 310, 1010, 460, 260, alpha=pa, fa=0.06)
    box(cr, 290, 1220, 500, 110, fill=WHITE, fa=0.9, alpha=pa, r=20)
    box(cr, 300, 1330, 480, fy - 1330, alpha=pa, fa=0.16, r=4)
    for px in (330, 560):
        box(cr, px, 1160, 190, 70, fill=WHITE, fa=0.9, alpha=pa, r=30, lw=6)   # pillows
    # nightstands
    box(cr, 90, 1270, 170, fy - 1270, alpha=pa)
    box(cr, 820, 1270, 170, fy - 1270, alpha=pa)
    on = clamp((lt - 1.75) / 0.4)
    # lamp on left nightstand
    lx = 175
    glow(cr, lx, 1170, 170, on * (0.85 + 0.15 * math.sin(lt * 6)))
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(7)
    cr.move_to(lx, 1270); cr.line_to(lx, 1200); cr.stroke()
    cr.move_to(lx - 60, 1200); cr.line_to(lx + 60, 1200); cr.line_to(lx + 36, 1120); cr.line_to(lx - 36, 1120); cr.close_path()
    cr.set_source_rgba(*lerpc((0.9, 0.88, 0.82), YEL, on), pa); cr.fill_preserve()
    cr.set_source_rgba(*INK, pa); cr.stroke(); cr.restore()
    # phone on right nightstand
    charge = clamp((lt - 2.0) / 2.2) if lt > 2.0 else 0
    phone(cr, 905, 1270, alpha=pa, charge=charge)
    # outlets pop on both sides, cords connect
    sxL, sxR, sy = 175, 905, 1010
    pL = pop_socket(cr, lt, 1.0, sxL, sy)
    pR = pop_socket(cr, lt, 1.25, sxR, sy)
    cord(cr, [(sxL, sy + 30), (sxL - 70, 1060), (sxL - 64, 1170), (lx - 20, 1265)], ease((lt - 1.4) / 0.4), width=6)
    cord(cr, [(sxR, sy + 30), (sxR + 70, 1080), (sxR + 60, 1200), (905, 1255)], ease((lt - 1.65) / 0.4), width=6)
    # labels
    a = ease((lt - 1.9) / 0.4)
    draw_text(cr, text_surf("Đèn ngủ", F_BLACK, 46, INK), sxL - 85, 900, anchor="tl", alpha=a)
    draw_text(cr, text_surf("Sạc điện thoại", F_BLACK, 46, INK), sxR + 85, 900, anchor="tr", alpha=a)
    fix_chip(cr, lt, 3.4, "Mỗi bên giường một ổ cắm")


def scene_kitchen(cr, lt, d):
    lesson_header(cr, lt, 2, "Mặt bếp", "Mỗi cụm thiết bị một ổ, cao hơn mặt đá.", label="2/3")
    fy = 1440
    pa = ease((lt - 0.2) / 0.6)
    floor(cr, fy, alpha=pa)
    top = 1180
    # upper cabinets
    box(cr, 80, 690, 920, 170, alpha=pa, fa=0.08, r=6)
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(5)
    for x in (310, 540, 770):
        cr.move_to(x, 690); cr.line_to(x, 860)
    cr.stroke(); cr.restore()
    # base cabinet + stone top
    box(cr, 90, top + 26, 900, fy - top - 26, alpha=pa, fa=0.14, r=4)
    box(cr, 70, top, 940, 28, fill=GREY, fa=0.7, alpha=pa, r=4, lw=6)
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(5)
    for x in (390, 690):
        cr.move_to(x, top + 26); cr.line_to(x, fy)
    cr.stroke(); cr.restore()
    # appliances (clusters)
    ap = [ease((lt - 0.6 - 0.15 * i) / 0.4) for i in range(3)]
    # rice cooker
    a = ap[0]
    if a > 0:
        cr.save(); cr.set_source_rgba(*INK, a); cr.set_line_width(7)
        rrect(cr, 130, top - 120, 180, 120, 40); cr.set_source_rgba(*WHITE, a); cr.fill_preserve()
        cr.set_source_rgba(*INK, a); cr.stroke()
        cr.move_to(150, top - 82); cr.line_to(290, top - 82); cr.stroke(); cr.restore()
    # kettle
    a = ap[1]
    if a > 0:
        cr.save(); cr.set_line_width(7)
        cr.move_to(450, top); cr.line_to(470, top - 150); cr.line_to(560, top - 150); cr.line_to(580, top); cr.close_path()
        cr.set_source_rgba(*WHITE, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.stroke()
        cr.move_to(580, top - 40); cr.curve_to(630, top - 60, 630, top - 130, 560, top - 130); cr.stroke()
        if lt > 2.6:   # steam
            for k in range(3):
                ph = (lt * 0.9 + k / 3) % 1
                cr.set_source_rgba(*GREY, a * (1 - ph) * 0.8); cr.set_line_width(5)
                yy = top - 170 - ph * 90
                cr.move_to(500 + k * 18, yy); cr.curve_to(490 + k * 18, yy - 20, 520 + k * 18, yy - 30, 505 + k * 18, yy - 50); cr.stroke()
        cr.restore()
    # microwave
    a = ap[2]
    if a > 0:
        cr.save(); box(cr, 720, top - 170, 250, 170, fill=WHITE, fa=0.9, alpha=a, r=10)
        rrect(cr, 740, top - 150, 160, 130, 8); cr.set_source_rgba(*INK, 0.25 * a); cr.fill()
        cr.set_source_rgba(*INK, a)
        for k in range(3):
            cr.arc(935, top - 140 + k * 36, 8, 0, 2 * math.pi); cr.fill()
        cr.restore()
    # outlets above the stone top, one per cluster
    sy = top - 220
    xs = [345, 650, 845]
    for i, x in enumerate(xs):
        pop_socket(cr, lt, 1.3 + 0.3 * i, x, sy, 0.9)
    cord(cr, [(345, sy + 28), (330, top - 60), (310, top - 50)], ease((lt - 1.6) / 0.3), width=6)
    cord(cr, [(650, sy + 28), (640, top - 140), (600, top - 120)], ease((lt - 1.9) / 0.3), width=6)
    cord(cr, [(845, sy + 28), (845, top - 172)], ease((lt - 2.2) / 0.3), width=6)
    # "cao hơn mặt đá": dashed stone line + green arrow
    q = ease((lt - 2.5) / 0.4)
    if q > 0:
        cr.save(); cr.set_source_rgba(*BLUE, q); cr.set_line_width(5); cr.set_dash([16, 12])
        cr.move_to(70, top - 2); cr.line_to(1010, top - 2); cr.stroke(); cr.set_dash([]); cr.restore()
        draw_text(cr, text_surf("Mặt đá", F_BLACK, 40, BLUE), 110, top + 50, alpha=q * pa)
        arrow(cr, 1040, top - 10, 1040, sy + 10, GREEN, width=9, head=26, alpha=q)
    fix_chip(cr, lt, 3.4, "Mỗi cụm thiết bị một ổ cắm")


def scene_more(cr, lt, d):
    lesson_header(cr, lt, 3, "Hành lang, sofa, rèm & camera", "Máy hút bụi, cạnh sofa, vị trí rèm/camera.", label="3/3")
    rows = [(720, "Hành lang", "máy hút bụi"), (980, "Cạnh sofa", ""), (1240, "Rèm / camera", "")]
    for i, (y, lab, sub) in enumerate(rows):
        st = 0.7 + 0.55 * i
        p = ease((lt - st) / 0.45)
        if p <= 0: continue
        cr.save(); cr.translate(60 * (1 - p), 0); cr.push_group()
        # card
        rrect(cr, 80, y, W - 160, 230, 24); cr.set_source_rgba(*WHITE, 0.55); cr.fill()
        fy = y + 200
        cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(110, fy); cr.line_to(560, fy); cr.stroke()
        if i == 0:   # vacuum moving along corridor
            vx = 200 + 140 * (0.5 + 0.5 * math.sin((lt - st) * 2.4))
            cr.set_line_width(7)
            cr.move_to(vx + 60, fy - 20); cr.line_to(vx + 140, fy - 170); cr.stroke()   # handle
            rrect(cr, vx, fy - 50, 110, 46, 20); cr.set_source_rgb(*BLUE); cr.fill_preserve()
            cr.set_source_rgb(*INK); cr.stroke()
            cr.arc(vx + 25, fy - 4, 10, 0, 2 * math.pi); cr.fill(); cr.arc(vx + 85, fy - 4, 10, 0, 2 * math.pi); cr.fill()
            sx, sy_ = 500, fy - 70
            cord(cr, [(vx + 140, fy - 160), (vx + 230, fy - 120), (sx, sy_ + 26)], 1.0, width=5)
        elif i == 1:  # sofa + lamp/phone
            box(cr, 130, fy - 110, 300, 110, alpha=1, fa=0.18, r=18)
            box(cr, 115, fy - 140, 50, 140, alpha=1, fa=0.25, r=14)
            box(cr, 395, fy - 140, 50, 140, alpha=1, fa=0.25, r=14)
            box(cr, 165, fy - 160, 230, 60, fill=WHITE, fa=0.9, alpha=1, r=14)
            sx, sy_ = 500, fy - 70
            phone(cr, 290, fy - 110, charge=clamp((lt - st - 0.6) / 1.5) if lt > st + 0.6 else 0, w=40, h=72)
            cord(cr, [(310, fy - 100), (420, fy - 160), (sx, sy_ + 26)], ease((lt - st - 0.4) / 0.3), width=5)
        else:   # window with motor curtain + camera
            box(cr, 150, y + 40, 260, fy - y - 60, fill=BLUE, fa=0.15, alpha=1, r=4)
            cr.set_source_rgb(*INK); cr.set_line_width(9); cr.move_to(120, y + 34); cr.line_to(440, y + 34); cr.stroke()
            op = 0.5 + 0.5 * math.sin((lt - st) * 1.8)
            cw = lerp(40, 125, op)
            for side in (0, 1):
                x0 = 140 if side == 0 else 420 - cw
                rrect(cr, x0, y + 34, cw, fy - y - 50, 6); cr.set_source_rgb(*YEL); cr.fill_preserve()
                cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
            # camera at top corner
            cr.save(); cr.translate(500, y + 50); cr.rotate(0.35)
            rrect(cr, -10, -18, 60, 36, 8); cr.set_source_rgb(*WHITE); cr.fill_preserve()
            cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
            if math.sin(lt * 7) > 0:
                cr.set_source_rgb(*RED); cr.arc(36, 0, 6, 0, 2 * math.pi); cr.fill()
            cr.restore()
            sx, sy_ = 500, y + 120
        cr.pop_group_to_source(); cr.paint_with_alpha(p); cr.restore()
        # outlet + label (outside group so the pop shows)
        pop_socket(cr, lt, st + 0.35, sx + 60 * (1 - p), sy_, 0.8)
        draw_text(cr, text_surf(lab, F_BLACK, 48, INK), 590, y + 72, alpha=p)
        if sub:
            draw_text(cr, text_surf(sub, F_SERIF, 40, INK, serif_w=b"Medium"), 590, y + 136, alpha=p * 0.85)
        if lt > st + 0.6:
            q = back((lt - st - 0.6) / 0.35)
            cr.save(); cr.translate(955, y + 115); cr.scale(max(0.05, q), max(0.05, q))
            cr.set_source_rgb(*GREEN); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(-14, 0); cr.line_to(-3, 12); cr.line_to(16, -12); cr.stroke(); cr.restore()
    fix_chip(cr, lt, 3.5, "Check list ổ cắm ngay từ bản vẽ")


SCENES = [(scene_hook, 3.0), (scene_bed, 5.0), (scene_kitchen, 5.0), (scene_more, 5.0),
          (make_outro("Nhà bạn thiếu", "ổ ở đâu?", "Comment vị trí bên dưới nhé"), 2.5)]
POPS = [(0.45, 660), (3.0 + 1.0, 880), (3.0 + 1.25, 990), (3.0 + 3.4, 990),
        (8.0 + 1.3, 880), (8.0 + 1.6, 930), (8.0 + 1.9, 990), (8.0 + 3.4, 990),
        (13.0 + 1.05, 880), (13.0 + 1.6, 930), (13.0 + 2.15, 990), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
