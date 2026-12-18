"""Reel 04 - Giảm tiền điện máy lạnh từ khâu thiết kế"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

WHITE = (1, 1, 1)
SUNC = (0.96, 0.62, 0.1)
GLASS = (0.55, 0.78, 0.9)

# ---------- helpers ----------
def bolt(cr, x, y, s, color, alpha=1.0):
    """Tia sét (tâm x, y), cao ~ 80*s."""
    if alpha <= 0 or s <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(8, -40); cr.line_to(-22, 6); cr.line_to(-2, 6); cr.line_to(-10, 40); cr.line_to(22, -8); cr.line_to(2, -8); cr.close_path()
    cr.set_source_rgba(*color, alpha); cr.fill(); cr.restore()

def ac_unit(cr, x, y, lt, strain=0.0, s=1.0, alpha=1.0, blow=1.0, flip=False):
    """Dàn lạnh treo tường (góc trên-trái x, y). strain 0..1: rung + sét đỏ (tốn điện); 0 = êm, sét xanh."""
    if alpha <= 0: return
    w, h = 250 * s, 86 * s
    sx = x + math.sin(lt * 55) * 5 * strain
    # cold air
    if blow > 0:
        for i in range(3):
            ph = (lt * 0.9 + i / 3) % 1
            cr.save(); cr.set_source_rgba(*BLUE, alpha * blow * (1 - ph) * 0.9); cr.set_line_width(7 * s)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in range(3):
                bx = sx + w * (0.25 + 0.25 * k)
                yy = y + h + 14 * s + ph * 110 * s
                cr.move_to(bx - 22 * s, yy); cr.curve_to(bx - 8 * s, yy - 14 * s, bx + 8 * s, yy + 14 * s, bx + 22 * s, yy)
            cr.stroke(); cr.restore()
    rrect(cr, sx, y, w, h, 18 * s); cr.set_source_rgba(*WHITE, alpha); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(7 * s); cr.stroke()
    cr.set_source_rgba(*INK, alpha * 0.6); cr.set_line_width(5 * s)
    cr.move_to(sx + 20 * s, y + h - 24 * s); cr.line_to(sx + w - 20 * s, y + h - 24 * s); cr.stroke()
    cr.set_source_rgba(*lerpc(GREEN, RED, strain), alpha); cr.arc(sx + w - 30 * s, y + 26 * s, 8 * s, 0, 2 * math.pi); cr.fill()
    # energy bolt next to unit
    bx = sx - 60 * s if not flip else sx + w + 60 * s
    pulse = 1 + 0.18 * strain * math.sin(lt * 14)
    bolt(cr, bx, y + h / 2, s * (0.7 + 0.5 * strain) * pulse, lerpc(GREEN, RED, strain), alpha)

def hwavy(cr, x1, x2, y, color, phase, alpha=1.0, amp=10, width=8):
    """Mũi tên lượn sóng nằm ngang (nhiệt truyền qua tường)."""
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    d = 1 if x2 > x1 else -1
    n = 30
    for i in range(n + 1):
        xx = lerp(x1, x2 - 18 * d, i / n); yy = y + amp * math.sin(i / n * 4 * math.pi + phase)
        (cr.move_to if i == 0 else cr.line_to)(xx, yy)
    cr.stroke()
    cr.move_to(x2, y); cr.line_to(x2 - 24 * d, y - 16); cr.line_to(x2 - 24 * d, y + 16); cr.close_path(); cr.fill()
    cr.restore()

def hatch_rect(cr, x, y, w, h, alpha=1.0):
    """Lớp cách nhiệt: nền vàng + gạch chéo."""
    if alpha <= 0: return
    cr.save()
    cr.rectangle(x, y, w, h); cr.set_source_rgba(*YEL, alpha); cr.fill_preserve()
    cr.clip_preserve(); cr.new_path()
    cr.set_source_rgba(*INK, 0.55 * alpha); cr.set_line_width(3)
    for k in range(-int(h) - 20, int(w) + 20, 18):
        cr.move_to(x + k, y + h); cr.line_to(x + k + h, y)
    cr.stroke(); cr.reset_clip()
    cr.rectangle(x, y, w, h); cr.set_source_rgba(*INK, alpha); cr.set_line_width(4); cr.stroke()
    cr.restore()

def ground(cr, y, x1, x2, alpha=1.0):
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(8); cr.move_to(x1, y); cr.line_to(x2, y); cr.stroke()
    cr.set_line_width(4)
    for x in range(int(x1) + 20, int(x2), 36):
        cr.move_to(x, y + 4); cr.line_to(x - 24, y + 30)
    cr.stroke(); cr.restore()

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

# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Tiền điện cao", F_BLACK, 116, INK)
    s2 = text_surf("vì máy lạnh?", F_BLACK, 130, RED)
    s3 = text_surf("Lỗi bắt đầu từ", F_SERIF, 76, INK, serif_w=b"Bold")
    s4 = text_surf("bản vẽ.", F_BLACK, 128, INK)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 330 + 50 * (1 - p1), alpha=p1)
    p2 = back((lt - 0.4) / 0.4)
    if lt > 0.4:
        draw_text(cr, s2, 80 + s2.get_width() / 2, 470 + s2.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p2)
    p3 = ease((lt - 1.3) / 0.4); draw_text(cr, s3, 80, 680 + 30 * (1 - p3), alpha=p3)
    p4 = back((lt - 1.7) / 0.45)
    if lt > 1.7:
        highlight(cr, 80, 800, s4.get_width() - 8, 118, ease((lt - 2.0) / 0.35))
        draw_text(cr, s4, 80 + s4.get_width() / 2, 790 + s4.get_height() / 2, anchor="mc", scale=0.6 + 0.4 * p4)
    # AC unit working hard + money flying away
    pa = ease((lt - 0.2) / 0.5)
    strain = ease((lt - 0.5) / 0.8)
    if lt > 0.8:
        for i in range(6):
            ph = ((lt - 0.8) * 0.8 + i / 6) % 1
            x = 300 + i * 95 + 30 * math.sin(lt * 3 + i)
            y = lerp(1460, 1000, ph)
            draw_text(cr, text_surf("₫", F_BLACK, 70, RED), x, y, anchor="mc", alpha=pa * min(1, 3 * (1 - ph)) * min(1, ph * 5))
    ac_unit(cr, 330, 1160, lt, strain=strain, s=1.6, alpha=pa)


def scene_insulate(cr, lt, d):
    lesson_header(cr, lt, 1, "Cách nhiệt mái & tường hướng Tây", "Giảm nhiệt lọt vào phòng.", label="1/3")
    x0, x1, top, gy = 240, 900, 860, 1420
    pa = ease((lt - 0.2) / 0.6)
    fix = ease((lt - 2.6) / 0.6)
    heat = ease_io((lt - 0.8) / 1.4) * (1 - 0.85 * fix)
    sun(cr, 120, 760, 48, lt, alpha=ease(lt / 0.6))
    draw_text(cr, text_surf("TÂY", F_BLACK, 40, GREY), 80, 1360, anchor="bl", alpha=pa)
    # room heat tint / cool tint
    cr.set_source_rgba(*RED, 0.30 * heat); cr.rectangle(x0, top, x1 - x0, gy - top); cr.fill()
    cr.set_source_rgba(*BLUE, 0.12 * fix); cr.rectangle(x0, top, x1 - x0, gy - top); cr.fill()
    # structure
    cr.save(); cr.set_source_rgba(*INK, pa)
    cr.rectangle(x0 - 20, top - 28, x1 - x0 + 40, 28); cr.fill()          # roof slab
    cr.rectangle(x0 - 20, top, 22, gy - top); cr.fill()                    # west wall
    cr.rectangle(x1 - 2, top, 22, gy - top); cr.fill()                     # east wall
    cr.restore()
    ground(cr, gy, 60, W - 60, alpha=pa)
    # insulation layers
    if fix > 0:
        hatch_rect(cr, x0 - 20, top - 28 - 34 * fix, x1 - x0 + 40, 34 * fix, alpha=1)
        hatch_rect(cr, x0 - 20 - 36 * fix, top - 28, 36 * fix, gy - top + 28, alpha=1)
        draw_text(cr, text_surf("Cách nhiệt", F_BLACK, 40, INK), x1 + 20, top - 70, anchor="br", alpha=fix)
    # heat arrows through roof & west wall
    if lt > 0.6:
        a = ease((lt - 0.6) / 0.4)
        for i in range(4):
            xx = x0 + 90 + i * 150
            if fix < 0.5:
                wavy_arrow(cr, xx, top - 140, top + 120, RED, lt * 6 + i, alpha=a * (1 - 2 * fix))
            else:   # bounced back
                ph = (lt * 1.2 + i * 0.25) % 1
                arrow(cr, xx, top - 70 - 20 * ph, xx + 20, top - 120 - 60 * ph, SUNC, width=7, head=20, alpha=(fix - 0.5) * 2 * (1 - ph))
        for i in range(3):
            yy = top + 140 + i * 150
            if fix < 0.5:
                hwavy(cr, 60, x0 + 120, yy, RED, lt * 6 + i, alpha=a * (1 - 2 * fix))
            else:
                ph = (lt * 1.2 + i * 0.3) % 1
                arrow(cr, x0 - 70 - 10 * ph, yy, x0 - 110 - 60 * ph, yy - 20, SUNC, width=7, head=20, alpha=(fix - 0.5) * 2 * (1 - ph))
    # AC on east wall inside
    strain = ease((lt - 1.0) / 0.8) * (1 - fix)
    ac_unit(cr, x1 - 270, top + 50, lt, strain=strain, s=1.0, alpha=pa)
    if 1.4 < lt < 3.0:
        draw_text(cr, text_surf("Máy lạnh gồng mình", F_BLACK, 44, RED), (x0 + x1) / 2, top + 330, anchor="tc",
                  alpha=ease((lt - 1.4) / 0.3) * (1 - fix))
    fix_chip(cr, lt, 3.3, "Cách nhiệt mái + tường Tây")


def scene_glass(cr, lt, d):
    lesson_header(cr, lt, 2, "Kính hướng nắng", "Phải có che nắng bên ngoài kính.", label="2/3")
    wx, top, gy = 560, 760, 1420
    g1, g2 = 900, 1240
    pa = ease((lt - 0.2) / 0.6)
    fix = ease((lt - 2.5) / 0.6)
    sp = ease(lt / 0.7)
    sun(cr, 140, 820, 52, lt, alpha=sp)
    draw_text(cr, text_surf("NGOÀI", F_BLACK, 40, GREY), 80, gy - 20, anchor="bl", alpha=pa)
    draw_text(cr, text_surf("TRONG NHÀ", F_BLACK, 40, GREY), W - 80, gy - 20, anchor="br", alpha=pa)
    heat = ease_io((lt - 0.9) / 1.2) * (1 - fix)
    cr.set_source_rgba(*RED, 0.26 * heat); cr.rectangle(wx + 14, top, W - 60 - wx - 14, gy - top); cr.fill()
    cr.set_source_rgba(*BLUE, 0.12 * fix); cr.rectangle(wx + 14, top, W - 60 - wx - 14, gy - top); cr.fill()
    # wall with glass
    cr.save(); cr.set_source_rgba(*INK, pa)
    cr.rectangle(wx - 14, top, 28, g1 - top); cr.fill(); cr.rectangle(wx - 14, g2, 28, gy - g2); cr.fill()
    cr.restore()
    cr.set_source_rgba(*GLASS, pa); cr.rectangle(wx - 8, g1, 16, g2 - g1); cr.fill()
    ground(cr, gy, 60, W - 60, alpha=pa)
    # inside curtain (wrong way) -> fades out on fix
    ca = pa * (1 - fix)
    cx = wx + 70
    if ca > 0:
        cr.save()
        hot = ease((lt - 1.0) / 0.8)
        col = lerpc(YEL, RED, hot)
        for k in range(5):
            cr.move_to(cx + (12 if k % 2 else -12), g1 - 20 + k * (g2 - g1 + 40) / 4.0)
        cr.new_path()
        cr.move_to(cx, g1 - 30)
        for k in range(9):
            cr.line_to(cx + (14 if k % 2 else -14), g1 - 30 + (k + 1) * (g2 - g1 + 60) / 9.0)
        cr.set_source_rgba(*col, ca); cr.set_line_width(16); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
        cr.restore()
        draw_text(cr, text_surf("Rèm bên trong", F_BOLD, 38, INK), cx + 40, g1 - 70, anchor="bl", alpha=ca)
    # external louvers (right way)
    lx = wx - 110
    if fix > 0:
        for i in range(8):
            yy = g1 - 20 + i * 50
            ff = ease((lt - 2.5 - i * 0.05) / 0.35)
            cr.save(); cr.translate(lx, yy); cr.rotate(-0.5)
            cr.set_source_rgba(*INK, ff); cr.rectangle(-44 * ff, -6, 88 * ff, 12); cr.fill(); cr.restore()
        cr.set_source_rgba(*INK, fix * 0.5); cr.set_line_width(4); cr.move_to(lx, g1 - 40); cr.line_to(lx, g2 + 40); cr.stroke()
        draw_text(cr, text_surf("Che bên ngoài", F_BOLD, 38, GREEN), wx - 40, g2 + 60, anchor="tr", alpha=fix)
    # sun rays
    if lt > 0.6:
        stopx = lerp(cx - 10, lx - 30, fix)
        for i in range(5):
            yy = g1 + 30 + i * 65
            ph = (lt * 1.1 + i * 0.21) % 1
            sx, sy = 190, 880
            px = lerp(sx + 40, stopx, ph)
            qx = max(sx + 40, px - 100)
            fy = lambda x: lerp(sy, yy, (x - sx) / (wx - sx))
            arrow(cr, qx, fy(qx), px, fy(px), SUNC, width=8, head=24, alpha=0.9 * ease((lt - 0.6) / 0.3))
    # heat from hot curtain radiating into room
    if heat > 0.05:
        for i in range(3):
            hwavy(cr, cx + 40, cx + 300, g1 + 70 + i * 110, RED, lt * 6 + i, alpha=heat)
        draw_text(cr, text_surf("Nhiệt đã vào nhà", F_BLACK, 44, RED), W - 90, g2 + 25, anchor="tr", alpha=heat)
    good_check(cr, W - 170, g2 + 80, back((lt - 3.0) / 0.35) if lt > 3.0 else 0)
    fix_chip(cr, lt, 3.4, "Che nắng đặt ngoài kính")


def scene_seal(cr, lt, d):
    lesson_header(cr, lt, 3, "Phòng máy lạnh phải kín khí", "Không thông với giếng trời.", label="3/3")
    gx0, gx1, top, gy = 90, 340, 740, 1420
    rx1 = 990
    pa = ease((lt - 0.2) / 0.6)
    fix = ease((lt - 2.6) / 0.6)
    sun(cr, (gx0 + gx1) / 2, 700, 40, lt, alpha=ease(lt / 0.6) * 0.9)
    # lightwell: warm
    cr.set_source_rgba(*RED, 0.20 * pa); cr.rectangle(gx0, top + 60, gx1 - gx0, gy - top - 60); cr.fill()
    draw_text(cr, text_surf("Giếng", F_BOLD, 38, INK), (gx0 + gx1) / 2, gy - 150, anchor="bc", alpha=pa)
    draw_text(cr, text_surf("trời", F_BOLD, 38, INK), (gx0 + gx1) / 2, gy - 100, anchor="bc", alpha=pa)
    # room tint: cold air leaking (weak) -> sealed (strong)
    leak = ease((lt - 0.7) / 0.5) * (1 - fix)
    cr.set_source_rgba(*BLUE, 0.06 + 0.16 * fix); cr.rectangle(gx1 + 14, top + 160, rx1 - gx1 - 14, gy - top - 160); cr.fill()
    # structure: lightwell walls, room slab, room east wall
    cr.save(); cr.set_source_rgba(*INK, pa)
    cr.rectangle(gx0 - 22, top + 60, 22, gy - top - 60); cr.fill()                 # lightwell outer wall
    cr.rectangle(gx1, top + 140, rx1 - gx1 + 20, 24); cr.fill()                    # room ceiling slab
    cr.rectangle(rx1, top + 140, 22, gy - top - 140); cr.fill()                    # room east wall
    cr.rectangle(gx1, top + 140, 18, 160); cr.fill()                               # partition stub (top)
    cr.restore()
    ground(cr, gy, 60, W - 60, alpha=pa)
    # opening between room and lightwell: closes with glass door on fix
    o1, o2 = top + 300, gy
    if fix > 0:
        hgt = (o2 - o1) * fix
        cr.set_source_rgba(*GLASS, 1); cr.rectangle(gx1 + 2, o1, 14, hgt); cr.fill()
        cr.set_source_rgba(*INK, 1); cr.set_line_width(5); cr.rectangle(gx1 + 2, o1, 14, hgt); cr.stroke()
        draw_text(cr, text_surf("Cửa kín", F_BLACK, 40, GREEN), gx1 + 40, o1 + 30, anchor="tl", alpha=fix)
    # AC
    ac_unit(cr, rx1 - 290, top + 200, lt, strain=leak, s=1.0, alpha=pa, flip=False)
    # cold air leaking out to the lightwell and rising
    if leak > 0.02:
        for i in range(4):
            ph = (lt * 0.8 + i / 4) % 1
            if ph < 0.55:
                q = ph / 0.55
                x = lerp(rx1 - 200, gx1 - 40, q); y = lerp(top + 330, top + 480 + 50 * (i % 2), q)
                arrow(cr, x + 90, y - 20 * (1 - q), x, y, BLUE, width=9, head=26, alpha=leak)
            else:
                q = (ph - 0.55) / 0.45
                x = (gx0 + gx1) / 2 + 30 * math.sin(i)
                y = lerp(top + 500, top + 120, q)
                arrow(cr, x, y + 80, x, y, BLUE, width=9, head=26, alpha=leak * (1 - q))
        draw_text(cr, text_surf("Hơi lạnh thất thoát", F_BLACK, 44, RED), rx1 - 30, gy - 30, anchor="br", alpha=leak)
    # sealed: cold air circulates inside the room
    if fix > 0.3:
        a = (fix - 0.3) / 0.7
        cxr, cyr, rr = (gx1 + rx1) / 2 + 80, top + 420, 180
        for i in range(3):
            ang = lt * 1.6 + i * 2 * math.pi / 3
            x1_, y1_ = cxr + rr * math.cos(ang), cyr + rr * 0.6 * math.sin(ang)
            x2_, y2_ = cxr + rr * math.cos(ang + 0.6), cyr + rr * 0.6 * math.sin(ang + 0.6)
            arrow(cr, x1_, y1_, x2_, y2_, BLUE, width=9, head=26, alpha=a)
        good_check(cr, rx1 - 60, gy - 100, back((lt - 3.1) / 0.35) if lt > 3.1 else 0)
    fix_chip(cr, lt, 3.5, "Đóng kín, ngăn với giếng trời")


SCENES = [(scene_hook, 3.0), (scene_insulate, 5.0), (scene_glass, 5.0), (scene_seal, 5.0),
          (make_outro("Phòng nào", "nóng nhất?", "Comment bên dưới nhé"), 2.5)]
POPS = [(0.4, 660), (1.7, 780), (3.0 + 2.6, 880), (3.0 + 3.3, 990),
        (8.0 + 2.5, 880), (8.0 + 3.0, 930), (8.0 + 3.4, 990),
        (13.0 + 2.6, 880), (13.0 + 3.1, 930), (13.0 + 3.5, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
