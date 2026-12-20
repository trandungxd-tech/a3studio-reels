"""Reel 06 - Cửa mở va nhau – lỗi nhỏ, phiền cả đời"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

PI = math.pi
L = 200            # bề rộng cánh cửa (đơn vị vẽ)
WALL = 22


# ---------- helpers mặt bằng ----------
def wall(cr, x1, y1, x2, y2, a=1.0):
    if a <= 0: return
    cr.save(); cr.set_source_rgba(*INK, a); cr.set_line_width(WALL); cr.set_line_cap(cairo.LINE_CAP_SQUARE)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke(); cr.restore()

def leaf(cr, hx, hy, th, col=INK, a=1.0, w=12):
    """Cánh cửa: đoạn thẳng từ bản lề theo góc th."""
    if a <= 0: return
    cr.save(); cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(hx, hy); cr.line_to(hx + L * math.cos(th), hy + L * math.sin(th)); cr.stroke()
    cr.arc(hx, hy, 10, 0, 2 * PI); cr.fill(); cr.restore()

def swing_arc(cr, hx, hy, th0, th1, p=1.0, col=GREY, a=1.0, w=5):
    """Cung mở cửa nét đứt, vẽ dần từ th0 tới th1 theo p."""
    if a <= 0 or p <= 0: return
    cr.save(); cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.set_dash([16, 11])
    te = th0 + (th1 - th0) * clamp(p)
    if te >= th0: cr.arc(hx, hy, L, th0, te)
    else: cr.arc_negative(hx, hy, L, th0, te)
    cr.stroke(); cr.restore()

def sector(cr, hx, hy, th0, th1):
    cr.new_path(); cr.move_to(hx, hy)
    if th1 >= th0: cr.arc(hx, hy, L, th0, th1)
    else: cr.arc_negative(hx, hy, L, th0, th1)
    cr.close_path()

def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def good_check(cr, x, y, p):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(max(0.05, p), max(0.05, p))
    cr.set_source_rgb(*GREEN); cr.arc(0, 0, 38, 0, 2 * PI); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-16, 0); cr.line_to(-4, 13); cr.line_to(18, -13); cr.stroke(); cr.restore()

def burst(cr, x, y, p, r=40):
    """Tia va chạm."""
    if p <= 0: return
    cr.save(); cr.set_source_rgba(*RED, 1 - 0.3 * p); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(8):
        a = i / 8 * 2 * PI + 0.2
        r1, r2 = r * (0.6 + 0.5 * p), r * (1.1 + 0.9 * p)
        cr.move_to(x + r1 * math.cos(a), y + r1 * math.sin(a)); cr.line_to(x + r2 * math.cos(a), y + r2 * math.sin(a))
    cr.stroke(); cr.restore()

def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = clamp(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def label(cr, txt, x, y, col=GREY, size=34, a=1.0, anchor="mc", font=F_BLACK):
    if a <= 0: return
    draw_text(cr, text_surf(txt, font, size, col), x, y, alpha=a, anchor=anchor)


# ---------- góc hành lang: WC (trên phải), phòng ngủ (dưới trái), hành lang (dưới phải) ----------
# Bản lề WC ở (230,0), đóng th=PI, mở vào hành lang -> th giảm về PI/2
# Bản lề phòng ngủ ở (0,230), đóng th=-PI/2, mở vào hành lang -> th tăng về 0
WC_H, BR_H = (230, 0), (0, 230)
TH_WC_STOP = 0.66 * PI

def _collide():
    ax, ay = WC_H; bx, by = ax + L * math.cos(TH_WC_STOP), ay + L * math.sin(TH_WC_STOP)
    th = -PI / 2
    while th < 0:
        tx, ty = BR_H[0] + L * math.cos(th), BR_H[1] + L * math.sin(th)
        if seg_dist(tx, ty, ax, ay, bx, by) < 12: return th, (tx, ty)
        th += 0.002
    return 0.0, (BR_H[0] + L, BR_H[1])
TH_BR_STOP, HIT = _collide()

def corner_walls(cr, a=1.0):
    # tường ngang y=0 (khoảng mở 30..230), tường đứng x=0 (khoảng mở 30..230)
    wall(cr, -300, 0, 0, 0, a); wall(cr, 0, 0, 30, 0, a); wall(cr, 230, 0, 620, 0, a)
    wall(cr, 0, -300, 0, 0, a); wall(cr, 0, 0, 0, 30, a); wall(cr, 0, 230, 0, 620, a)
    if a > 0:
        cr.save(); cr.set_source_rgba(*INK, 0.10 * a); cr.rectangle(-300, -300, 300, 300); cr.fill(); cr.restore()

def corner_labels(cr, a=1.0, size=40):
    label(cr, "WC", 420, -150, size=size, a=a)
    label(cr, "P. NGỦ", -150, 430, size=size, a=a)
    label(cr, "HÀNH LANG", 400, 520, size=size - 6, a=a)


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Mở cửa WC", F_BLACK, 128, INK)
    s2 = text_surf("là đụng cửa", F_SERIF, 76, INK, serif_w=b"Bold")
    s3 = text_surf("phòng ngủ?", F_BLACK, 140, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 290 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 460 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.2) / 0.45)
    if lt > 1.2:
        highlight(cr, 80, 600, s3.get_width() - 8, 130, ease((lt - 1.5) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 575 + s3.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p3)
    pa = ease((lt - 0.1) / 0.5)
    shake = 0
    if 1.5 < lt < 1.9: shake = 6 * math.sin(lt * 90) * (1.9 - lt) / 0.4
    cr.save(); cr.translate(400 + shake, 1040); cr.scale(0.78, 0.78)
    corner_walls(cr, pa); corner_labels(cr, pa * 0.8, size=44)
    pw = ease((lt - 0.4) / 0.6)
    leaf(cr, *WC_H, lerp(PI, TH_WC_STOP, pw), a=pa)
    pb = ease_io((lt - 0.9) / 0.6)
    leaf(cr, *BR_H, lerp(-PI / 2, TH_BR_STOP, pb), a=pa)
    if lt > 1.5:
        burst(cr, HIT[0], HIT[1], ease((lt - 1.5) / 0.4), r=46)
        label(cr, "CỘP!", HIT[0] + 150, HIT[1] + 30, col=RED, size=64, a=ease((lt - 1.55) / 0.3), anchor="ml")
    cr.restore()


def scene_arc(cr, lt, d):
    lesson_header(cr, lt, 1, "Vẽ cung mở cửa", "Trên mặt bằng, trước khi chốt bản vẽ.", label="1/3")
    pa = ease((lt - 0.3) / 0.5)
    fix = ease_io((lt - 2.9) / 0.6)
    cr.save(); cr.translate(400, 930); cr.scale(0.9, 0.9)
    corner_walls(cr, pa); corner_labels(cr, pa * 0.8)
    # cửa WC: mở vào hành lang
    pw = ease((lt - 0.8) / 0.6)
    leaf(cr, *WC_H, lerp(PI, PI / 2, pw), a=pa)
    swing_arc(cr, *WC_H, PI, PI / 2, pw, col=INK, a=0.7)
    # cửa phòng ngủ: ban đầu mở ra hành lang -> sửa thành mở vào phòng
    pb = ease((lt - 1.3) / 0.6)
    old = 1 - fix
    leaf(cr, *BR_H, lerp(-PI / 2, 0, pb), a=pa * old)
    swing_arc(cr, *BR_H, -PI / 2, 0, pb, col=INK, a=0.7 * old)
    ov = ease((lt - 1.9) / 0.35) * old
    if ov > 0:
        cr.save(); sector(cr, *WC_H, PI, PI / 2); cr.clip()
        sector(cr, *BR_H, -PI / 2, 0); cr.set_source_rgba(*RED, 0.45 * ov); cr.fill(); cr.restore()
        label(cr, "Chồng nhau!", 260, 330, col=RED, size=48, a=ov, anchor="ml")
    if fix > 0:
        pn = ease((lt - 3.1) / 0.5)
        leaf(cr, *BR_H, lerp(-PI / 2, -PI, pn), col=GREEN, a=fix)
        swing_arc(cr, *BR_H, -PI / 2, -PI, pn, col=GREEN, a=fix, w=6)
        label(cr, "Mở vào phòng", -150, 300, col=GREEN, size=36, a=ease((lt - 3.4) / 0.3))
    cr.restore()
    good_check(cr, 870, 1250, back((lt - 3.6) / 0.35) if lt > 3.6 else 0)
    fix_chip(cr, lt, 3.7, "Vẽ cung mở trước khi chốt mặt bằng")


def scene_block(cr, lt, d):
    lesson_header(cr, lt, 2, "Không chắn lối đi", "Không che công tắc.", label="2/3")
    pa = ease((lt - 0.2) / 0.5)
    # phòng ở trên y=0 (x -150..520), hành lang y 0..260
    cr.save(); cr.translate(260, 1110)
    wall(cr, -150, -420, -150, 0, pa); wall(cr, 520, -420, 520, 0, pa)
    wall(cr, -200, 0, 300, 0, pa); wall(cr, 500, 0, 700, 0, pa)
    wall(cr, -200, 260, 700, 260, pa)
    label(cr, "PHÒNG", 185, -330, size=40, a=pa * 0.8)
    label(cr, "HÀNH LANG", -180, 222, size=30, a=pa * 0.8, anchor="ml")
    # công tắc trên tường phải, sát bản lề
    sw_y = -120
    cr.set_source_rgba(*YEL, pa); rrect(cr, 494, sw_y - 22, 18, 44, 4); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(3); rrect(cr, 494, sw_y - 22, 18, 44, 4); cr.stroke()
    label(cr, "Công tắc", 545, sw_y, col=INK, size=32, a=pa, anchor="ml", font=F_BOLD)
    # pha A: mở ra hành lang (0.5-1.7) -> chắn lối
    pA = ease((lt - 0.5) / 0.5) * (1 - ease((lt - 1.8) / 0.35))
    # pha B: mở vào phòng, bản lề phía công tắc (2.0-3.0) -> che công tắc
    pB = ease((lt - 2.1) / 0.5) * (1 - ease((lt - 3.1) / 0.3))
    fix = ease((lt - 3.3) / 0.5)
    if fix < 1:
        th = PI + (PI / 2 - PI) * pA if lt < 2.0 else PI + (1.5 * PI - PI) * pB
        leaf(cr, 500, 0, th, a=pa * (1 - fix))
    if fix > 0:
        th = lerp(0, -PI / 2, fix)
        leaf(cr, 300, 0, th, col=GREEN, a=fix)
        swing_arc(cr, 300, 0, 0, -PI / 2, fix, col=GREEN, a=fix, w=6)
    # người đi trong hành lang
    blocked = pA > 0.5
    for i in range(3):
        ph = (lt * 0.7 + i / 3) % 1
        if lt < 2.0:
            px = lerp(-180, 420, ph)
            arrow(cr, px - 90, 150, px, 150, INK, width=9, head=26, alpha=pa * 0.55 * min(1, 3 * (1 - ph)))
        elif fix > 0:
            px = lerp(-180, 680, ph)
            arrow(cr, px - 90, 150, px, 150, INK, width=9, head=26, alpha=fix * 0.55 * min(1, 3 * (1 - ph)))
    if lt < 2.0 and pA > 0.6:
        bad_x(cr, 445, 150, 30, alpha=pA)
        label(cr, "Chắn lối đi", 500, 290, col=RED, size=44, a=pA, anchor="tc")
    if pB > 0.6:
        bad_x(cr, 503, sw_y, 30, alpha=pB)
        label(cr, "Che công tắc", 330, -240, col=RED, size=44, a=pB, anchor="mc")
    cr.restore()
    good_check(cr, 860, 1470, back((lt - 3.6) / 0.35) if lt > 3.6 else 0)
    fix_chip(cr, lt, 3.7, "Lối đi thông, công tắc luôn với tới")


def toilet(cr, a=1.0):
    if a <= 0: return
    cr.save(); cr.set_source_rgba(*INK, a); cr.set_line_width(5)
    rrect(cr, 205, -270, 40, 110, 8); cr.stroke()
    cr.save(); cr.translate(165, -215); cr.scale(1.0, 0.72); cr.arc(0, 0, 50, 0, 2 * PI); cr.restore(); cr.stroke()
    cr.restore()

BOWL = (165, -215, 50)
def _wc_stop():
    th = PI
    while th < 1.5 * PI:
        tx, ty = 230 + L * math.cos(th), L * math.sin(th)
        # điểm trên cánh gần bồn cầu nhất
        if seg_dist(BOWL[0], BOWL[1], 230, 0, tx, ty) < BOWL[2] * 0.75: return th
        th += 0.003
    return 1.5 * PI
TH_IN_STOP = _wc_stop()

def scene_narrow(cr, lt, d):
    lesson_header(cr, lt, 3, "Chỗ hẹp: dùng cửa trượt", "Hoặc cửa WC mở ra ngoài.", label="3/3")
    pa = ease((lt - 0.2) / 0.5)
    cr.save(); cr.translate(400, 1270)
    # WC hẹp: x 0..260, y -420..0; cửa ở tường dưới, khoảng 30..230
    wall(cr, 0, -420, 260, -420, pa); wall(cr, 0, -420, 0, 0, pa); wall(cr, 260, -420, 260, 0, pa)
    wall(cr, -260, 0, 30, 0, pa); wall(cr, 230, 0, 560, 0, pa)
    toilet(cr, pa)
    label(cr, "WC", 70, -360, size=40, a=pa * 0.8)
    label(cr, "HÀNH LANG", -140, 60, size=30, a=pa * 0.8)
    # mở vào trong -> vướng bồn cầu
    pin = ease((lt - 0.6) / 0.5)
    slide = ease_io((lt - 2.1) / 0.6)
    if slide <= 0:
        leaf(cr, 230, 0, lerp(PI, TH_IN_STOP, pin), a=pa)
        if pin > 0.95:
            q = ease((lt - 1.1) / 0.3)
            burst(cr, 230 + L * math.cos(TH_IN_STOP) * 0.62, L * math.sin(TH_IN_STOP) * 0.62, q, r=30)
            label(cr, "Vướng bồn cầu", 130, -470, col=RED, size=42, a=q, anchor="bc")
    else:
        # đóng lại rồi biến thành cửa trượt chạy dọc tường
        x = lerp(30, 260, slide)
        cr.set_source_rgba(*GREEN, 1); rrect(cr, x, 14, 200, 16, 6); cr.fill()
        for i in range(2):
            ph = (lt * 0.9 + i / 2) % 1
            arrow(cr, 300 + ph * 120, 70, 370 + ph * 120, 70, GREEN, width=7, head=20, alpha=slide * (1 - ph))
        label(cr, "Cửa trượt", 360, 105, col=GREEN, size=40, a=slide, anchor="tc")
    # phương án 2: mở ra ngoài (nét đứt)
    po = ease((lt - 3.0) / 0.6)
    if po > 0:
        leaf(cr, 30, 0, lerp(0, PI / 2, po), col=GREEN, a=po * 0.55, w=8)
        swing_arc(cr, 30, 0, 0, PI / 2, po, col=GREEN, a=po * 0.8, w=5)
        label(cr, "hoặc mở ra ngoài", -10, 230, col=GREEN, size=36, a=po, anchor="mr", font=F_BOLD)
    cr.restore()
    fix_chip(cr, lt, 3.5, "Cửa trượt, hoặc cửa WC mở ra ngoài")


SCENES = [(scene_hook, 3.0), (scene_arc, 5.0), (scene_block, 5.0), (scene_narrow, 5.0),
          (make_outro("Cửa nhà bạn", "có va nhau?", "Kiểm tra bản vẽ & comment nhé"), 2.5)]
POPS = [(1.5, 660), (1.25, 780),
        (3.0 + 1.9, 700), (3.0 + 3.6, 990),
        (8.0 + 1.1, 700), (8.0 + 2.6, 700), (8.0 + 3.6, 990),
        (13.0 + 1.1, 700), (13.0 + 2.1, 880), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
