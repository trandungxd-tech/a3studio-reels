"""Reel 13 - Chỗ phơi đồ – thứ hay bị quên"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from a3lib import *

RAIN = (0.35, 0.6, 0.85)
ROOFC = (0.62, 0.82, 0.92)
FLOOR = (0.90, 0.86, 0.78)
CLOTHES = [(0.89, 0.34, 0.18), (0.18, 0.53, 0.67), (1.0, 0.82, 0.25), (0.23, 0.65, 0.36), (0.95, 0.95, 0.95)]

# ---------- helpers ----------
def bad_x(cr, x, y, r, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RED, alpha); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - r, y - r); cr.line_to(x + r, y + r); cr.move_to(x + r, y - r); cr.line_to(x - r, y + r); cr.stroke(); cr.restore()

def shirt(cr, x, y, w, col, sway=0.0, alpha=1.0, kind=0):
    """Áo/quần treo trên dây tại (x, y), lắc theo sway (radian)."""
    if alpha <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(sway)
    h = w * 1.05
    if kind == 0:   # áo thun
        cr.move_to(-w * 0.22, 0); cr.line_to(-w * 0.5, w * 0.12); cr.line_to(-w * 0.42, w * 0.38); cr.line_to(-w * 0.3, w * 0.32)
        cr.line_to(-w * 0.3, h); cr.line_to(w * 0.3, h); cr.line_to(w * 0.3, w * 0.32); cr.line_to(w * 0.42, w * 0.38)
        cr.line_to(w * 0.5, w * 0.12); cr.line_to(w * 0.22, 0)
        cr.curve_to(w * 0.1, w * 0.12, -w * 0.1, w * 0.12, -w * 0.22, 0); cr.close_path()
    elif kind == 1:  # quần
        cr.move_to(-w * 0.3, 0); cr.line_to(w * 0.3, 0); cr.line_to(w * 0.34, h * 1.15); cr.line_to(w * 0.06, h * 1.15)
        cr.line_to(0, w * 0.35); cr.line_to(-w * 0.06, h * 1.15); cr.line_to(-w * 0.34, h * 1.15); cr.close_path()
    else:            # khăn
        cr.rectangle(-w * 0.35, 0, w * 0.7, h * 0.9)
    cr.set_source_rgba(*col, alpha); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(4); cr.stroke()
    # kẹp
    cr.set_source_rgba(*INK, alpha); cr.rectangle(-5, -10, 10, 18); cr.fill()
    cr.restore()

def clothesline(cr, x1, x2, y, t, alpha=1.0, n=5, w=86, wind=0.0, wet=0.0, posts=None):
    """Dây phơi từ x1 tới x2, n món đồ. wind: biên độ lắc; wet: 0..1 giọt nước nhỏ xuống."""
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(5)
    sag = 18
    cr.move_to(x1, y); cr.curve_to(lerp(x1, x2, 0.33), y + sag, lerp(x1, x2, 0.66), y + sag, x2, y); cr.stroke()
    if posts:
        cr.set_line_width(10)
        cr.move_to(x1, y - 10); cr.line_to(x1, posts); cr.move_to(x2, y - 10); cr.line_to(x2, posts); cr.stroke()
    cr.restore()
    for i in range(n):
        f = (i + 0.5) / n
        xx = lerp(x1, x2, f); yy = y + sag * 0.75 * math.sin(f * math.pi) + 2
        sw = 0.04 * math.sin(t * 2.2 + i) + wind * (0.18 + 0.08 * math.sin(t * 7 + i * 1.7))
        shirt(cr, xx, yy, w, CLOTHES[i % len(CLOTHES)], sway=sw, alpha=alpha, kind=[0, 1, 0, 2, 0][i % 5])
        if wet > 0:
            for k in range(2):
                ph = (t * 1.6 + i * 0.37 + k * 0.5) % 1
                cr.save(); cr.set_source_rgba(*RAIN, wet * alpha * (1 - ph))
                cr.arc(xx - 14 + 28 * k, yy + w * 1.1 + ph * 70, 7, 0, 2 * math.pi); cr.fill(); cr.restore()

def rain(cr, x1, x2, ytop, ybot, t, alpha=1.0, stop=None):
    """Mưa rơi chéo; stop=(sx1, sx2, sy): giọt trong khoảng x bị chặn ở cao độ sy."""
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*RAIN, 0.85 * alpha); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(26):
        xx = x1 + (i * 97) % (x2 - x1)
        ph = (t * 1.3 + i * 0.137) % 1
        yy = lerp(ytop, ybot, ph)
        lim = ybot
        if stop and stop[0] <= xx <= stop[1]: lim = stop[2]
        if yy > lim: continue
        cr.move_to(xx, yy); cr.line_to(xx - 8, min(yy + 40, lim))
    cr.stroke(); cr.restore()

def washer(cr, x, y, s=120, alpha=1.0, t=0.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(1, 1, 1, alpha); rrect(cr, x - s / 2, y - s / 2, s, s, 12); cr.fill_preserve()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(6); cr.stroke()
    cr.move_to(x - s / 2, y - s / 2 + 26); cr.line_to(x + s / 2, y - s / 2 + 26); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgba(*BLUE, 0.35 * alpha); cr.arc(x, y + 12, s * 0.3, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(6); cr.arc(x, y + 12, s * 0.3, 0, 2 * math.pi); cr.stroke()
    a = t * 6
    cr.set_line_width(4); cr.arc(x, y + 12, s * 0.17, a, a + 2.2); cr.stroke()
    cr.restore()

def dashed_path(cr, pts, prog, color, alpha=1.0, width=10):
    """Đường nét đứt theo pts, vẽ tới tiến độ prog (0..1), kết thúc bằng mũi tên."""
    if alpha <= 0 or prog <= 0: return None
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg) * prog
    cr.save(); cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_dash([26, 22])
    cr.move_to(*pts[0]); end = pts[0]; prev = pts[0]
    for i, d in enumerate(seg):
        if L <= 0: break
        f = min(1, L / d); (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        prev = (x1, y1) if f < 1 else prev
        end = (lerp(x1, x2, f), lerp(y1, y2, f)); cr.line_to(*end); L -= d
        prev = (x1, y1)
    cr.stroke(); cr.restore()
    arrow(cr, lerp(prev[0], end[0], 0.9) if end != prev else end[0] - 1, lerp(prev[1], end[1], 0.9) if end != prev else end[1], end[0], end[1], color, width=width, head=30, alpha=alpha)
    return end

def eye(cr, x, y, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(1, 1, 1, alpha)
    cr.move_to(x - 40, y); cr.curve_to(x - 15, y - 30, x + 15, y - 30, x + 40, y); cr.curve_to(x + 15, y + 30, x - 15, y + 30, x - 40, y); cr.close_path()
    cr.fill_preserve(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(6); cr.stroke()
    cr.arc(x + 6, y, 11, 0, 2 * math.pi); cr.fill(); cr.restore()

def person(cr, x, yfeet, alpha=1.0):
    if alpha <= 0: return
    cr.save(); cr.set_source_rgba(*INK, alpha); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.arc(x, yfeet - 165, 22, 0, 2 * math.pi); cr.fill()
    cr.move_to(x, yfeet - 140); cr.line_to(x, yfeet - 60)
    cr.move_to(x, yfeet - 60); cr.line_to(x - 22, yfeet); cr.move_to(x, yfeet - 60); cr.line_to(x + 22, yfeet)
    cr.move_to(x, yfeet - 120); cr.line_to(x + 30, yfeet - 80); cr.move_to(x, yfeet - 120); cr.line_to(x - 26, yfeet - 80)
    cr.stroke(); cr.restore()


# ---------- scenes ----------
def scene_hook(cr, lt, d):
    s1 = text_surf("Nhà đẹp", F_BLACK, 132, INK)
    s2 = text_surf("nhưng…", F_SERIF, 86, INK, serif_w=b"Bold")
    s3 = text_surf("phơi đồ ở đâu?", F_BLACK, 118, RED)
    p1 = ease(lt / 0.35); draw_text(cr, s1, 80, 270 + 50 * (1 - p1), alpha=p1)
    p2 = ease((lt - 0.5) / 0.4); draw_text(cr, s2, 80, 440 + 30 * (1 - p2), alpha=p2)
    p3 = back((lt - 1.1) / 0.45)
    if lt > 1.1:
        highlight(cr, 80, 590, s3.get_width() - 8, 112, ease((lt - 1.4) / 0.35))
        draw_text(cr, s3, 80 + s3.get_width() / 2, 578 + s3.get_height() / 2, anchor="mc", scale=max(0.05, 0.6 + 0.4 * p3))
    # mặt đứng nhà phố đẹp
    pa = ease((lt - 0.15) / 0.5)
    x0, x1, ground, top = 300, 780, 1460, 860
    cr.save(); cr.set_source_rgba(1, 1, 1, 0.75 * pa); cr.rectangle(x0, top, x1 - x0, ground - top); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(12); cr.rectangle(x0, top, x1 - x0, ground - top); cr.stroke()
    cr.rectangle(x0 - 30, top - 26, x1 - x0 + 60, 26); cr.fill()
    cr.set_line_width(6)
    for k in range(3):
        y = top + 40 + k * 200
        cr.set_source_rgba(0.6, 0.8, 0.9, 0.7 * pa); cr.rectangle(x0 + 60, y, 360, 120); cr.fill()
        cr.set_source_rgba(*INK, pa); cr.rectangle(x0 + 60, y, 360, 120); cr.stroke()
        cr.move_to(x0 + 240, y); cr.line_to(x0 + 240, y + 120); cr.stroke()
        cr.set_source_rgba(*GREEN, pa); cr.rectangle(x0 + 60, y + 128, 360, 16); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(8); cr.move_to(160, ground); cr.line_to(920, ground); cr.stroke()
    cr.restore()
    # giỏ đồ + dấu hỏi
    if lt > 1.3:
        q = back((lt - 1.3) / 0.4)
        bx, by = 880, ground - 60
        cr.save(); cr.translate(bx, by); cr.scale(max(0.05, q), max(0.05, q))
        cr.set_source_rgb(*YEL); cr.move_to(-70, -50); cr.line_to(70, -50); cr.line_to(55, 55); cr.line_to(-55, 55); cr.close_path(); cr.fill_preserve()
        cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
        for k, c in enumerate([CLOTHES[0], CLOTHES[1], CLOTHES[3]]):
            cr.set_source_rgb(*c); cr.arc(-35 + 35 * k, -55, 26, math.pi, 2 * math.pi); cr.fill()
        cr.restore()
    for k, (qx, qy, t0) in enumerate([(220, 1000, 1.6), (850, 1120, 1.9), (560, 790, 2.2)]):
        if lt > t0:
            q = back((lt - t0) / 0.35)
            draw_text(cr, text_surf("?", F_BLACK, 110, RED), qx, qy + 6 * math.sin(lt * 5 + k), anchor="mc", scale=max(0.05, q))

def scene_roof(cr, lt, d):
    lesson_header(cr, lt, 1, "Có mái che mưa", "Nhưng vẫn đón nắng, đón gió.", label="1/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 2.0) / 0.8)
    xw, xr, yroof, yf = 190, 900, 860, 1420
    # tường nhà bên trái
    cr.save(); cr.set_source_rgba(*INK, pa); cr.rectangle(xw - 30, 760, 30, yf - 760); cr.fill()
    cr.set_line_width(10); cr.move_to(xw - 80, yf); cr.line_to(xr + 60, yf); cr.stroke(); cr.restore()
    sun(cr, 860, 700, 44, lt, alpha=ease(lt / 0.6))
    # mái che trượt ra
    rx = lerp(xw, xr, fix)
    if fix > 0:
        cr.save(); cr.set_source_rgba(*ROOFC, 0.85 * pa); cr.move_to(xw, yroof); cr.line_to(rx, yroof + 40 * fix); cr.line_to(rx, yroof + 40 * fix + 16); cr.line_to(xw, yroof + 16); cr.close_path(); cr.fill_preserve()
        cr.set_source_rgba(*INK, pa); cr.set_line_width(5); cr.stroke(); cr.restore()
    # mưa
    stop = (xw, rx, yroof + 20) if fix > 0 else None
    rain(cr, xw + 20, xr + 40, 720, yf, lt, alpha=pa * ease((lt - 0.4) / 0.4), stop=stop)
    # nắng xuyên qua mái + gió
    if fix > 0.5:
        q = ease((lt - 2.8) / 0.4)
        cr.save(); cr.set_source_rgba(*YEL, 0.35 * q)
        cr.move_to(820, 760); cr.line_to(900, 760); cr.line_to(520, yf); cr.line_to(330, yf); cr.close_path(); cr.fill(); cr.restore()
        for k in range(2):
            ph = (lt * 0.8 + k * 0.5) % 1
            xx = lerp(xr + 60, xw + 80, ph)
            arrow(cr, xx + 120, 1270 + k * 70, xx, 1270 + k * 70, BLUE, width=9, head=26, alpha=q * min(1, 3 * (1 - ph)))
        draw_text(cr, text_surf("Nắng vào", F_BLACK, 46, (0.85, 0.55, 0.05)), xr - 10, yroof + 80, anchor="tr", alpha=q)
        draw_text(cr, text_surf("Gió qua", F_BLACK, 46, BLUE), xr + 20, yf + 30, anchor="tr", alpha=q)
    wet = clamp((lt - 0.8) / 0.4) * (1 - fix)
    clothesline(cr, xw + 30, 760, 1000, lt, alpha=pa, n=5, w=96, wind=fix * ease((lt - 2.8) / 0.4), wet=wet, posts=yf)
    if 1.0 < lt < 2.3:
        q = ease((lt - 1.0) / 0.3) * (1 - ease((lt - 2.0) / 0.3))
        draw_text(cr, text_surf("Mưa là ướt hết", F_BLACK, 54, RED), W / 2, yf + 40, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Mái che mưa – vẫn đón nắng, gió")

def scene_washer(cr, lt, d):
    lesson_header(cr, lt, 2, "Gần máy giặt", "Không xách đồ ướt qua phòng khách.", label="2/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 2.0) / 0.7)
    x0, x1, y0, y1 = 110, 970, 860, 1400
    xa, xb = 330, 700          # vách: [WC | Phòng khách | Sân phơi]
    cr.save()
    cr.set_source_rgba(*FLOOR, 0.8 * pa); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill()
    cr.set_source_rgba(*YEL, 0.25 * pa); cr.rectangle(xb, y0, x1 - xb, y1 - y0); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(12); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.stroke()
    cr.set_line_width(9)
    for xx in (xa, xb):
        cr.move_to(xx, y0); cr.line_to(xx, 1050); cr.move_to(xx, 1210); cr.line_to(xx, y1)
    cr.stroke(); cr.restore()
    draw_text(cr, text_surf("WC", F_BLACK, 44, INK), (x0 + xa) / 2, y0 + 24, anchor="tc", alpha=pa)
    draw_text(cr, text_surf("Phòng khách", F_BLACK, 44, INK), (xa + xb) / 2, y0 + 24, anchor="tc", alpha=pa)
    draw_text(cr, text_surf("Sân phơi", F_BLACK, 44, INK), (xb + x1) / 2, y0 + 24, anchor="tc", alpha=pa)
    # sofa
    cr.save(); cr.set_source_rgba(*GREY, 0.6 * pa); rrect(cr, xa + 70, 1270, 230, 80, 16); cr.fill(); cr.restore()
    # dây phơi nhìn từ trên
    cr.save(); cr.set_source_rgba(*INK, pa); cr.set_line_width(5)
    for k in range(3):
        yy = 1030 + k * 110; cr.move_to(xb + 50, yy); cr.line_to(x1 - 50, yy)
    cr.stroke(); cr.restore()
    for k in range(3):
        for j in range(3):
            cr.save(); cr.set_source_rgba(*CLOTHES[(k + j) % 5], pa); cr.rectangle(xb + 70 + j * 72, 1030 + k * 110 - 6, 50, 12); cr.fill(); cr.restore()
    # máy giặt: từ WC trượt sang sân phơi
    wx = lerp((x0 + xa) / 2, x1 - 90, fix); wy = lerp(1200, 1320, fix)
    washer(cr, wx, wy, 110, alpha=pa, t=lt)
    if lt < 2.1:
        prog = clamp((lt - 0.7) / 1.0)
        pts = [((x0 + xa) / 2 + 60, 1130), (xa + 40, 1130), (xb - 40, 1130), (xb + 60, 1090)]
        dashed_path(cr, pts, prog, RED, alpha=pa * (1 - ease((lt - 1.9) / 0.2)))
        # nước nhỏ giọt trên sàn phòng khách
        for k in range(5):
            xx = xa + 40 + k * 70
            if prog * 1.3 > (xx - xa) / (xb - xa):
                cr.save(); cr.set_source_rgba(*RAIN, 0.8 * (1 - ease((lt - 1.9) / 0.2))); cr.arc(xx, 1175 + 12 * (k % 2), 10, 0, 2 * math.pi); cr.fill(); cr.restore()
        if lt > 1.4:
            q = ease((lt - 1.4) / 0.3) * (1 - ease((lt - 1.9) / 0.2))
            bad_x(cr, (xa + xb) / 2, 1130, 30, alpha=q)
            draw_text(cr, text_surf("Đồ ướt nhỏ giọt khắp nhà", F_BLACK, 48, RED), W / 2, y1 + 40, anchor="tc", alpha=q)
    else:
        q = ease((lt - 2.7) / 0.4)
        if q > 0:
            arrow(cr, x1 - 150, 1310, x1 - 190, 1250, GREEN, width=10, head=28, alpha=q)
            draw_text(cr, text_surf("Giặt xong phơi luôn", F_BLACK, 48, GREEN), W / 2, y1 + 40, anchor="tc", alpha=q)
    fix_chip(cr, lt, 3.4, "Máy giặt đặt sát chỗ phơi")

def scene_front(cr, lt, d):
    lesson_header(cr, lt, 3, "Khuất khỏi mặt tiền", "Đồ phơi không lộ ra phía phố.", label="3/3")
    pa = ease(lt / 0.5)
    fix = ease_io((lt - 2.0) / 0.8)
    xs, xf, xbk, ground, fh = 110, 360, 930, 1440, 180
    top = ground - 3 * fh
    # nhà (mặt cắt dọc): mặt tiền bên trái, sau nhà bên phải
    cr.save(); cr.set_source_rgba(1, 1, 1, 0.6 * pa); cr.rectangle(xf, top, xbk - xf, ground - top); cr.fill()
    cr.set_source_rgba(*INK, pa); cr.set_line_width(12)
    cr.move_to(xf, ground); cr.line_to(xf, top - 50); cr.move_to(xbk, ground); cr.line_to(xbk, top - 50); cr.stroke()
    cr.rectangle(xf - 6, top - 12, xbk - xf + 12, 22); cr.fill()
    for i in range(1, 3):
        cr.rectangle(xf, ground - fh * i - 8, xbk - xf, 16); cr.fill()
    # ban công trước
    cr.rectangle(xf - 120, ground - 2 * fh - 8, 120, 16); cr.fill()
    cr.set_line_width(5); cr.move_to(xf - 116, ground - 2 * fh); cr.line_to(xf - 116, ground - 2 * fh - 70); cr.stroke()
    cr.set_line_width(8); cr.move_to(20, ground); cr.line_to(1060, ground); cr.stroke()
    cr.restore()
    draw_text(cr, text_surf("Phố", F_BLACK, 40, GREY), 40, ground + 20, alpha=pa)
    draw_text(cr, text_surf("Mặt tiền", F_BOLD, 34, INK), xf + 20, ground - fh + 30, alpha=pa)
    draw_text(cr, text_surf("Sau nhà", F_BOLD, 34, INK), xbk - 20, ground - fh + 30, anchor="tr", alpha=pa)
    # người đi đường + mắt
    person(cr, 70, ground, alpha=pa)
    ex, ey = 110, ground - 168
    # đồ phơi ban công trước -> lên sân thượng phía sau
    clothesline(cr, xf - 110, xf - 10, ground - 2 * fh - 66, lt, alpha=pa * (1 - fix), n=2, w=56)
    clothesline(cr, xbk - 250, xbk - 40, top - 66, lt, alpha=pa * fix, n=3, w=56)
    if lt > 0.7:
        q = ease((lt - 0.7) / 0.4)
        if fix < 0.5:
            tx, ty = xf - 60, ground - 2 * fh - 30
            arrow(cr, ex + 30, ey, lerp(ex + 30, tx, q), lerp(ey, ty, q), RED, width=7, head=22, alpha=q * (1 - 2 * fix))
            if lt > 1.2:
                q2 = ease((lt - 1.2) / 0.3) * (1 - ease((lt - 1.9) / 0.2))
                draw_text(cr, text_surf("Lộ ra mặt phố", F_BLACK, 52, RED), xf + 30, top + 40, alpha=q2)
        else:
            # tầm nhìn tới đồ phơi phía sau bị nhà che
            tx, ty = xbk - 150, top - 40
            k = (xf - ex) / (tx - ex); hx, hy = xf, lerp(ey, ty, k)
            q3 = ease((lt - 2.6) / 0.4)
            cr.save(); cr.set_source_rgba(*GREY, q3); cr.set_line_width(6); cr.set_dash([16, 12])
            cr.move_to(ex + 30, ey); cr.line_to(hx, hy); cr.stroke(); cr.restore()
            bad_x(cr, hx - 4, hy, 20, alpha=q3)
            draw_text(cr, text_surf("Khuất tầm nhìn", F_BLACK, 52, GREEN), xf + 40, top + 40, alpha=q3)
            draw_text(cr, text_surf("Phơi phía sau", F_BLACK, 42, GREEN), xbk - 10, top - 190, anchor="tr", alpha=q3)
    eye(cr, ex + 40, ey - 70, alpha=pa * ease((lt - 0.5) / 0.3))
    fix_chip(cr, lt, 3.4, "Phơi phía sau, khuất mặt tiền")


SCENES = [(scene_hook, 3.0), (scene_roof, 5.0), (scene_washer, 5.0), (scene_front, 5.0),
          (make_outro("Nhà bạn phơi đồ", "ở đâu?", "Comment chỗ phơi nhà bạn nhé"), 2.5)]
POPS = [(1.1, 660), (3.0 + 3.4, 990), (8.0 + 3.4, 990), (13.0 + 3.4, 990), (18.0 + 0.25, 780)]

if __name__ == "__main__":
    run(SCENES, POPS)
