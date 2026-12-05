"""Characters (ball-jointed adult puppet + chibi baby), props and settings, all drawn with cairo.
Local coordinates: feet at y=0, x=0 is the body centre; an adult is ~540 px tall at scale 1, a baby ~330."""
import math, random
import cairo
from PIL import ImageFilter
from .base import W, H, INK, PAL, rgb, mix, set_col, fill_stroke, rrect, limb, surface, to_pil, from_pil, clamp

SIL = False          # silhouette mode: everything pure black (impact frames)
def C(c): return '#121010' if SIL else c

# ---------------------------------------------------------------- adult rig
POSES = {  # (right upper, right fore, left upper, left fore): degrees from straight down, + = outward
    'stand': (12, 6, 12, 6), 'point': (95, 92, 12, 6), 'point_up': (150, 172, 12, 6), 'cheer': (155, 170, 155, 170),
    'hips': (35, -75, 35, -75), 'bow': (92, 88, 100, -100), 'sad': (4, 0, 4, 0), 'reach': (70, 60, 70, 60),
    'shrug': (55, 150, 55, 150), 'hold': (25, 70, 12, 6),
}
DEFAULT = dict(skin='skin', hair='#3B2A1E', hair_style='short', beard='none', tunic='blue', trim='gold', cape=None,
               pants='#5B4636', boots='#3A2A20', head='none', eyes='normal', young=False)

def _arm(ctx, side, a1, a2, sx, sy, col, t):
    up, fo = 100, 92
    d1 = (math.sin(math.radians(a1)) * side, math.cos(math.radians(a1)))
    ex, ey = sx + d1[0] * up, sy + d1[1] * up
    d2 = (math.sin(math.radians(a2)) * side, math.cos(math.radians(a2)))
    hx, hy = ex + d2[0] * fo, ey + d2[1] * fo
    limb(ctx, [(sx, sy), (ex, ey)], 34, C(col)); limb(ctx, [(ex, ey), (hx, hy)], 30, C(col))
    # bracer
    bx, by = ex + d2[0] * fo * 0.55, ey + d2[1] * fo * 0.55
    limb(ctx, [(ex + d2[0] * fo * 0.4, ey + d2[1] * fo * 0.4), (bx, by)], 33, C(PAL['wood2']), 3)
    _hand(ctx, hx, hy, math.atan2(d2[1], d2[0]) - math.pi / 2, t)
    return hx, hy

def _hand(ctx, x, y, ang, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -22, -8, 44, 40, 11); fill_stroke(ctx, C(PAL['skin']), 4)
    set_col(ctx, C(INK)); ctx.set_line_width(3)
    for fx in (-7, 6): ctx.move_to(fx, 14); ctx.line_to(fx, 30); ctx.stroke()
    rrect(ctx, -26, 0, 20, 12, 6); fill_stroke(ctx, C(PAL['skin']), 3)  # thumb wrap bar
    ctx.restore()

def blend_pose(p0, p1, k):
    a, b = POSES.get(p0, p0) if isinstance(p0, str) else p0, POSES.get(p1, p1) if isinstance(p1, str) else p1
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))

def adult(ctx, x, y, s=1.0, look=None, pose='stand', expr='neutral', flip=False, t=0.0, prop=None, blink=True,
          arms=None, swing=0.0, lean=0.0, head_tilt=0.0, heart=0.0, pull=1.0):
    """arms: (r_up, r_fo, l_up, l_fo) override; swing: leg swing in degrees (walking); lean: body tilt in radians;
    heart: 0..1 golden glow on the chest; pull: 0..1 how far the bow string is drawn (pose 'bow')."""
    L = dict(DEFAULT, **(look or {}))
    breathe = 1 + 0.012 * math.sin(t * 2.4)
    ctx.save(); ctx.translate(x, y); ctx.rotate(lean); ctx.scale(-s if flip else s, s * breathe)
    if L['young']: ctx.scale(0.88, 0.88)
    if arms is not None: r_up, r_fo, l_up, l_fo = arms
    elif pose == 'bow': r_up, r_fo, l_up, l_fo = blend_pose((92, 88, 92, 70), 'bow', pull)
    else: r_up, r_fo, l_up, l_fo = POSES.get(pose, POSES['stand'])
    # cape + long hair behind the body
    if L['cape'] and not SIL or (L['cape'] and SIL):
        wav = 8 * math.sin(t * 3)
        ctx.move_to(-86, -400); ctx.line_to(86, -400); ctx.curve_to(120, -300, 130 + wav, -200, 140 + wav, -110)
        ctx.curve_to(60, -95 - wav, -60, -125 + wav, -140 - wav, -110); ctx.curve_to(-128, -220, -118, -310, -86, -400)
        fill_stroke(ctx, C(L['cape']))
    if L['hair_style'] == 'long':
        ctx.move_to(-60, -500); ctx.curve_to(-95, -440, -92, -380, -70, -340); ctx.line_to(70, -340)
        ctx.curve_to(92, -380, 95, -440, 60, -500); ctx.close_path(); fill_stroke(ctx, C(L['hair']))
    # legs
    for sd in (-1, 1):
        a = math.radians(swing * sd); hx, hy = sd * 34, -235
        fx, fy = hx + math.sin(a) * 195 + sd * 8 * math.cos(a), hy + math.cos(a) * 195
        limb(ctx, [(hx, hy), (fx, fy)], 44, C(L['pants']))
        rrect(ctx, fx - 30, fy - 12, 60, 52, 14); fill_stroke(ctx, C(L['boots']))
    # back arm first when drawing a bow (left arm holds the bow in front)
    # torso
    ctx.move_to(-90, -402); ctx.line_to(90, -402); ctx.line_to(60, -228); ctx.line_to(-60, -228); ctx.close_path(); fill_stroke(ctx, C(L['tunic']))
    set_col(ctx, C(mix(L['tunic'] if L['tunic'].startswith('#') else PAL[L['tunic']], '#000000', 0.25)), 0.6)
    ctx.move_to(0, -402); ctx.line_to(60, -228); ctx.line_to(0, -228); ctx.close_path(); ctx.fill()  # one-sided cel shadow
    set_col(ctx, C(INK)); ctx.set_line_width(3.5); ctx.move_to(-40, -402); ctx.line_to(0, -350); ctx.line_to(40, -402); ctx.stroke()
    ctx.move_to(-62, -245); ctx.line_to(62, -245); ctx.line_to(82, -140); ctx.line_to(-82, -140); ctx.close_path(); fill_stroke(ctx, C(L['tunic']))
    set_col(ctx, C(INK)); ctx.set_line_width(3)
    for fx in (-30, 0, 30): ctx.move_to(fx, -240); ctx.line_to(fx * 1.25, -145); ctx.stroke()
    rrect(ctx, -66, -258, 132, 26, 6); fill_stroke(ctx, C(PAL['wood2']))
    ctx.arc(0, -245, 15, 0, 2 * math.pi); fill_stroke(ctx, C(PAL[L['trim']] if L['trim'] in PAL else L['trim']), 3.5)
    # neck + head
    rrect(ctx, -20, -425, 40, 32, 6); fill_stroke(ctx, C(PAL[L['skin']] if L['skin'] in PAL else L['skin']), 4)
    if heart > 0 and not SIL:
        g = cairo.RadialGradient(0, -330, 0, 0, -330, 170 * heart); g.add_color_stop_rgba(0, *rgb('#FFE08A', 0.95 * heart)); g.add_color_stop_rgba(0.35, *rgb('#FF9E5E', 0.55 * heart)); g.add_color_stop_rgba(1, *rgb('#FF9E5E', 0))
        ctx.set_source(g); ctx.arc(0, -330, 170 * heart, 0, 2 * math.pi); ctx.fill()
    hands = {}
    hands['r'] = _arm(ctx, 1, r_up, r_fo, 86, -390, PAL[L['skin']] if L['skin'] in PAL else L['skin'], t)
    hands['l'] = _arm(ctx, -1, l_up, l_fo, -86, -390, PAL[L['skin']] if L['skin'] in PAL else L['skin'], t)
    for sd in (-1, 1):  # ball-joint shoulders on top of the arms
        ctx.arc(sd * 86, -392, 32, 0, 2 * math.pi); fill_stroke(ctx, C(L['tunic']))
        set_col(ctx, C('#000000'), 0.18); ctx.arc(sd * 86, -392, 32, 0.2, 1.6); ctx.arc_negative(sd * 86 - 6, -398, 30, 1.6, 0.2); ctx.fill()
    ctx.save(); ctx.translate(0, -410); ctx.rotate(head_tilt); ctx.translate(0, 410)
    _head(ctx, L, expr, t, blink); ctx.restore()
    if prop == 'bow' or pose == 'bow':
        _bow(ctx, hands['r'], hands['l'] if pose == 'bow' else None, t)
    elif prop == 'sword':
        hx, hy = hands['r']; ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.4)
        rrect(ctx, -6, -170, 12, 165, 4); fill_stroke(ctx, C('#D9DEE3'), 3.5); rrect(ctx, -26, -12, 52, 12, 4); fill_stroke(ctx, C(PAL['gold']), 3.5); ctx.restore()
    elif prop == 'map':
        hx, hy = hands['r']; rrect(ctx, hx - 10, hy - 70, 120, 90, 6); fill_stroke(ctx, C(PAL['cream']))
    ctx.restore()

def _head(ctx, L, expr, t, blink):
    skin = PAL[L['skin']] if L['skin'] in PAL else L['skin']
    if L['head'] == 'helmet':
        pass
    ctx.move_to(-58, -484); ctx.arc(0, -484, 58, math.pi, 0); ctx.line_to(55, -442); ctx.line_to(26, -408); ctx.line_to(-26, -408); ctx.line_to(-55, -442); ctx.close_path()
    fill_stroke(ctx, C(skin))
    if not SIL:  # half-face shadow
        ctx.save(); ctx.move_to(-58, -484); ctx.arc(0, -484, 58, math.pi, 0); ctx.line_to(55, -442); ctx.line_to(26, -408); ctx.line_to(-26, -408); ctx.line_to(-55, -442); ctx.close_path(); ctx.clip()
        set_col(ctx, PAL['skin2'], 0.35); ctx.rectangle(8, -560, 80, 160); ctx.fill(); ctx.restore()
    hs = L['hair_style']
    if hs in ('short', 'long'):
        ctx.move_to(-62, -470); ctx.curve_to(-70, -560, 70, -560, 62, -470); ctx.curve_to(40, -510, -30, -515, -62, -470); fill_stroke(ctx, C(L['hair']))
    if L['beard'] != 'none':
        low = {'short': -398, 'full': -380, 'pointed': -352}[L['beard']]
        ctx.move_to(-56, -455); ctx.line_to(-54, -430); ctx.line_to(-26, low + 14); ctx.line_to(0, low); ctx.line_to(26, low + 14); ctx.line_to(54, -430); ctx.line_to(56, -455)
        ctx.line_to(30, -428); ctx.line_to(-30, -428); ctx.close_path(); fill_stroke(ctx, C(L['hair']))
    if SIL:
        _headwear(ctx, L); return
    # eyes (blink every ~3.1 s)
    closed = blink and (t % 3.1) < 0.12
    for sd in (-1, 1):
        ex, ey = sd * 23, -466
        if L['eyes'] == 'glow':
            set_col(ctx, '#FFF4C2'); ctx.save(); ctx.translate(ex, ey); ctx.scale(1, 0.1 if closed else 0.62); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        elif closed:
            set_col(ctx, INK); ctx.set_line_width(4); ctx.move_to(ex - 11, ey); ctx.line_to(ex + 11, ey); ctx.stroke()
        else:
            big = 1.35 if expr == 'shock' else 1.0
            ctx.save(); ctx.translate(ex, ey); ctx.scale(big, big); ctx.arc(0, 0, 12, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', 3)
            set_col(ctx, INK); ctx.arc(1.5, 1, 6.5 if expr != 'shock' else 4.5, 0, 2 * math.pi); ctx.fill()
            set_col(ctx, '#FFFFFF'); ctx.arc(3.5, -1.5, 2, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # brows
    set_col(ctx, INK)
    tilt = {'angry': 9, 'sad': -8, 'shock': -3, 'smug': 5}.get(expr, 0)
    lift = {'shock': -10, 'sad': -2}.get(expr, 0)
    for sd in (-1, 1):
        x0, x1 = sd * 8, sd * 38; y0 = -486 + lift + tilt; y1 = -486 + lift - tilt * 0.4
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x1, y1 - 9); ctx.line_to(x0, y0 - 9); ctx.close_path(); ctx.fill()
    # nose
    set_col(ctx, PAL['skin2']); ctx.move_to(0, -462); ctx.line_to(9, -440); ctx.line_to(-3, -440); ctx.close_path(); ctx.fill()
    # mouth
    set_col(ctx, INK); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    my = -424
    if expr in ('smile', 'smug'):
        ctx.move_to(-16, my - 3); ctx.curve_to(-6, my + 8, 8, my + 8, 18 if expr == 'smile' else 22, my - 6); ctx.stroke()
    elif expr == 'grin':
        ctx.move_to(-20, my - 4); ctx.curve_to(-8, my + 12, 10, my + 12, 22, my - 4); ctx.close_path(); fill_stroke(ctx, '#FFFFFF', 3.5)
    elif expr == 'shock':
        ctx.save(); ctx.translate(0, my); ctx.scale(1, 1.3); ctx.arc(0, 0, 8, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    elif expr in ('angry', 'sad'):
        ctx.move_to(-15, my + 4); ctx.curve_to(-5, my - 5, 5, my - 5, 15, my + 4); ctx.stroke()
    else:
        ctx.move_to(-13, my); ctx.line_to(13, my); ctx.stroke()
    _headwear(ctx, L)

def _headwear(ctx, L):
    if L['head'] == 'crown':
        ctx.move_to(-50, -520); ctx.line_to(-56, -575); ctx.line_to(-28, -548); ctx.line_to(0, -590); ctx.line_to(28, -548); ctx.line_to(56, -575); ctx.line_to(50, -520); ctx.close_path()
        fill_stroke(ctx, C(PAL['gold']))
        if not SIL:
            set_col(ctx, PAL['red']); ctx.arc(0, -540, 7, 0, 2 * math.pi); ctx.fill()
    elif L['head'] == 'helmet':
        ctx.move_to(-62, -470); ctx.curve_to(-66, -575, 66, -575, 62, -470); ctx.line_to(48, -470); ctx.curve_to(40, -515, -40, -515, -48, -470); ctx.close_path(); fill_stroke(ctx, C('#9AA3AD'))
        rrect(ctx, -6, -505, 12, 52, 4); fill_stroke(ctx, C('#9AA3AD'), 3.5)
        ctx.move_to(0, -560); ctx.curve_to(30, -600, 60, -590, 70, -560); fill_stroke(ctx, C(PAL['red']), 3)
    elif L['head'] == 'band':
        rrect(ctx, -60, -512, 120, 14, 5); fill_stroke(ctx, C(PAL['red']), 3.5)
    elif L['head'] == 'turban':
        ctx.move_to(-64, -478); ctx.curve_to(-80, -580, 80, -580, 64, -478); ctx.close_path(); fill_stroke(ctx, C('#F2E6CC'))

def _bow(ctx, lh, rh, t):
    bx, by = lh
    ctx.save(); ctx.translate(bx + 8, by)
    ctx.move_to(8, -150); ctx.curve_to(70, -80, 70, 80, 8, 150)
    set_col(ctx, C(INK)); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve(); set_col(ctx, C(PAL['wood'])); ctx.set_line_width(12); ctx.stroke()
    ctx.restore()
    top, bot = (bx + 16, by - 150), (bx + 16, by + 150)
    string_x = rh[0] if rh else bx + 16
    set_col(ctx, C('#F5F0E6') if not SIL else C(INK)); ctx.set_line_width(3)
    ctx.move_to(*top); ctx.line_to(string_x, by if rh else by); ctx.line_to(*bot); ctx.stroke()
    if rh:  # nocked arrow from the drawing hand past the bow
        arrow(ctx, rh[0] - 10, by, bx + 150, by, glow=False)

def arrow(ctx, x0, y0, x1, y1, glow=True, t=0.0, w=1.0):
    ang = math.atan2(y1 - y0, x1 - x0); L_ = math.hypot(x1 - x0, y1 - y0)
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(ang); ctx.scale(w, w)
    if glow and not SIL:
        g = cairo.RadialGradient(L_ / w, 0, 0, L_ / w, 0, 90); g.add_color_stop_rgba(0, *rgb('#FFE9A3', 0.9)); g.add_color_stop_rgba(1, *rgb('#FFE9A3', 0))
        ctx.set_source(g); ctx.arc(L_ / w, 0, 90, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, 0, -5, L_ / w - 30, 10, 4); fill_stroke(ctx, C(PAL['wood']), 3.5)
    ctx.move_to(L_ / w - 34, -16); ctx.line_to(L_ / w + 8, 0); ctx.line_to(L_ / w - 34, 16); ctx.close_path(); fill_stroke(ctx, C('#E9EEF2' if not glow else PAL['gold']), 3.5)
    for fx in (6, 22):
        ctx.move_to(fx, -4); ctx.line_to(fx - 14, -22); ctx.line_to(fx + 8, -4); ctx.close_path(); fill_stroke(ctx, C(PAL['red']), 3)
        ctx.move_to(fx, 4); ctx.line_to(fx - 14, 22); ctx.line_to(fx + 8, 4); ctx.close_path(); fill_stroke(ctx, C(PAL['red']), 3)
    ctx.restore()

def sparkle(ctx, x, y, r, a=1.0):
    set_col(ctx, '#FFF7D6', a)
    ctx.move_to(x, y - r); ctx.curve_to(x + r * 0.12, y - r * 0.12, x + r * 0.12, y - r * 0.12, x + r, y)
    ctx.curve_to(x + r * 0.12, y + r * 0.12, x + r * 0.12, y + r * 0.12, x, y + r)
    ctx.curve_to(x - r * 0.12, y + r * 0.12, x - r * 0.12, y + r * 0.12, x - r, y)
    ctx.curve_to(x - r * 0.12, y - r * 0.12, x - r * 0.12, y - r * 0.12, x, y - r); ctx.fill()

# ---------------------------------------------------------------- baby rig
def baby(ctx, x, y, s=1.0, expr='grumpy', t=0.0, hair='#3B2A1E', blanket='#FFFFFF', flip=False, heart=0.0, wiggle=1.0):
    wob = 0.04 * wiggle * math.sin(t * 5)
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.rotate(wob)
    # swaddle (teardrop with a V fold)
    ctx.move_to(0, -215); ctx.curve_to(120, -200, 110, -40, 40, 0); ctx.line_to(-40, 0); ctx.curve_to(-110, -40, -120, -200, 0, -215); fill_stroke(ctx, C(blanket))
    if not SIL:
        set_col(ctx, INK); ctx.set_line_width(3.5)
        ctx.move_to(-85, -170); ctx.line_to(0, -80); ctx.line_to(85, -170); ctx.stroke(); ctx.move_to(0, -80); ctx.line_to(0, -10); ctx.stroke()
    if heart > 0 and not SIL:
        g = cairo.RadialGradient(0, -120, 0, 0, -120, 150 * heart); g.add_color_stop_rgba(0, *rgb('#FFE08A', 0.95 * heart)); g.add_color_stop_rgba(0.4, *rgb('#FF8A80', 0.5 * heart)); g.add_color_stop_rgba(1, *rgb('#FF8A80', 0))
        ctx.set_source(g); ctx.arc(0, -120, 150 * heart, 0, 2 * math.pi); ctx.fill()
    for sd in (-1, 1):  # tiny fists, waving
        ctx.arc(sd * 62, -150 - 10 * wiggle * max(0, math.sin(t * 7 + sd)), 19, 0, 2 * math.pi); fill_stroke(ctx, C(PAL['skin']), 4)
    # head
    ctx.arc(0, -300, 98, 0, 2 * math.pi); fill_stroke(ctx, C(PAL['skin']))
    ctx.move_to(-8, -396); ctx.curve_to(-30, -440, 30, -450, 18, -414); ctx.curve_to(8, -398, -6, -414, 6, -422)
    set_col(ctx, C(INK)); ctx.set_line_width(13); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve(); set_col(ctx, C(hair)); ctx.set_line_width(7); ctx.stroke()
    if SIL: ctx.restore(); return
    closed = (t % 2.9) < 0.12
    for sd in (-1, 1):
        ex, ey = sd * 34, -300
        if expr == 'shock':
            ctx.arc(ex, ey, 17, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', 3.5); set_col(ctx, INK); ctx.arc(ex, ey, 6, 0, 2 * math.pi); ctx.fill()
        elif closed or expr == 'sleep':
            set_col(ctx, INK); ctx.set_line_width(4.5); ctx.move_to(ex - 10, ey); ctx.line_to(ex + 10, ey); ctx.stroke()
        else:
            set_col(ctx, INK); ctx.arc(ex, ey, 10, 0, 2 * math.pi); ctx.fill(); set_col(ctx, '#FFFFFF'); ctx.arc(ex + 3, ey - 3, 3, 0, 2 * math.pi); ctx.fill()
        set_col(ctx, PAL['blush'], 0.6); ctx.save(); ctx.translate(sd * 60, -268); ctx.scale(1, 0.6); ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    set_col(ctx, INK)
    tilt = {'grumpy': 8, 'angry': 10, 'sad': -8, 'shock': -4}.get(expr, 0)
    for sd in (-1, 1):
        x0, x1 = sd * 14, sd * 50; y0 = -330 + tilt; y1 = -332 - tilt * 0.4 - (8 if expr == 'shock' else 0)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x1, y1 - 7); ctx.line_to(x0, y0 - 7); ctx.close_path(); ctx.fill()
    ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if expr in ('happy', 'smile'):
        ctx.move_to(-14, -258); ctx.curve_to(-4, -246, 6, -246, 16, -258); ctx.stroke()
    elif expr == 'shock':
        ctx.arc(0, -252, 8, 0, 2 * math.pi); ctx.fill()
    else:
        ctx.move_to(-12, -250); ctx.curve_to(-4, -258, 6, -258, 14, -250); ctx.stroke()
    ctx.restore()

def cradle(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-200, -120); ctx.curve_to(-190, 10, 190, 10, 200, -120); ctx.line_to(170, -120); ctx.curve_to(150, -20, -150, -20, -170, -120); ctx.close_path(); fill_stroke(ctx, C(PAL['wood']))
    ctx.move_to(-230, 30); ctx.curve_to(-80, 70, 80, 70, 230, 30); set_col(ctx, C(INK)); ctx.set_line_width(22); ctx.stroke_preserve(); set_col(ctx, C(PAL['wood2'])); ctx.set_line_width(14); ctx.stroke()
    for px in (-120, 120): limb(ctx, [(px, -20), (px * 1.3, 40)], 16, C(PAL['wood2']), 3.5)
    ctx.restore()

def cradle_front(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-205, -60); ctx.curve_to(-180, 20, 180, 20, 205, -60); ctx.line_to(205, -40); ctx.curve_to(170, 40, -170, 40, -205, -40); ctx.close_path(); fill_stroke(ctx, C(PAL['wood']))
    ctx.restore()

# ---------------------------------------------------------------- settings (pre-rendered, then blurred)
def _sky(ctx, top, bottom, horizon=H):
    g = cairo.LinearGradient(0, 0, 0, horizon); g.add_color_stop_rgb(0, *rgb(top)[:3]); g.add_color_stop_rgb(1, *rgb(bottom)[:3]); ctx.set_source(g); ctx.paint()

def _mountain(ctx, pts, col, snow=None, base=H):
    ctx.move_to(pts[0][0], base)
    for p in pts: ctx.line_to(*p)
    ctx.line_to(pts[-1][0], base); ctx.close_path(); fill_stroke(ctx, col, 3)
    if snow:
        px, py = snow; ctx.move_to(px - 90, py + 75); ctx.line_to(px, py); ctx.line_to(px + 90, py + 75); ctx.line_to(px + 45, py + 60); ctx.line_to(px + 10, py + 85); ctx.line_to(px - 30, py + 62); ctx.close_path(); fill_stroke(ctx, PAL['snow'], 3)

def _clouds(ctx, items, col='#FFFFFF', a=0.9):
    for cx, cy, r in items:
        set_col(ctx, col, a)
        for dx, dy, rr in ((0, 0, 1), (-0.9, 0.2, 0.7), (0.9, 0.25, 0.75), (0.4, -0.35, 0.65)):
            ctx.arc(cx + dx * r, cy + dy * r, r * rr, 0, 2 * math.pi); ctx.fill()

def set_mountains(ctx):
    _sky(ctx, PAL['skytop'], '#CFE8F5', 760)
    _clouds(ctx, [(300, 200, 60), (1500, 150, 70), (1100, 300, 45)])
    _mountain(ctx, [(0, 640), (260, 470), (520, 610), (760, 420), (980, 600), (1250, 300), (1500, 560), (1700, 450), (1920, 600)], '#8C9DB5', snow=(1250, 300))
    _mountain(ctx, [(0, 760), (300, 600), (640, 740), (900, 620), (1240, 760), (1600, 640), (1920, 740)], '#7FA35C')
    set_col(ctx, PAL['grass']); ctx.rectangle(0, 820, W, 260); ctx.fill()
    set_col(ctx, '#7BAA4C'); ctx.rectangle(0, 820, W, 14); ctx.fill()

def set_peak(ctx):
    _sky(ctx, '#F7B267', '#FCE3B9', 700)
    set_col(ctx, '#FFF3C4'); ctx.arc(1500, 330, 80, 0, 2 * math.pi); ctx.fill()
    _clouds(ctx, [(150, 760, 90), (450, 800, 110), (900, 790, 100), (1350, 810, 120), (1750, 770, 100)], '#FFFFFF', 0.95)
    ctx.move_to(260, H); ctx.line_to(760, 760); ctx.line_to(960, 690); ctx.line_to(1160, 760); ctx.line_to(1660, H); ctx.close_path(); fill_stroke(ctx, PAL['snow'], 3)
    set_col(ctx, '#C9D6E2'); ctx.move_to(960, 690); ctx.line_to(1160, 760); ctx.line_to(1660, H); ctx.line_to(1100, H); ctx.close_path(); ctx.fill()

def set_room(ctx):
    set_col(ctx, '#E8C79A'); ctx.paint()
    set_col(ctx, '#D9B282'); ctx.rectangle(0, 0, W, 90); ctx.fill()
    for nx in (340, 1580):  # taghcheh niches with pottery
        ctx.move_to(nx - 130, 560); ctx.line_to(nx - 130, 330); ctx.curve_to(nx - 130, 220, nx + 130, 220, nx + 130, 330); ctx.line_to(nx + 130, 560); ctx.close_path(); fill_stroke(ctx, '#B98B5A', 3)
        for px, pc in ((-55, PAL['blue']), (40, PAL['orange'])):
            ctx.move_to(nx + px - 28, 560); ctx.curve_to(nx + px - 50, 500, nx + px - 20, 470, nx + px - 14, 450); ctx.line_to(nx + px + 14, 450); ctx.curve_to(nx + px + 20, 470, nx + px + 50, 500, nx + px + 28, 560); ctx.close_path(); fill_stroke(ctx, pc, 3)
    ctx.move_to(760, 560); ctx.line_to(760, 260); ctx.curve_to(760, 140, 1160, 140, 1160, 260); ctx.line_to(1160, 560); ctx.close_path(); fill_stroke(ctx, '#9FD0EE', 3)
    set_col(ctx, INK); ctx.set_line_width(5); ctx.move_to(960, 170); ctx.line_to(960, 560); ctx.move_to(760, 360); ctx.line_to(1160, 360); ctx.stroke()
    set_col(ctx, '#8E4A3A'); ctx.rectangle(0, 760, W, 320); ctx.fill()  # carpet
    set_col(ctx, '#C27B4E'); ctx.rectangle(80, 800, W - 160, 240); ctx.fill()
    set_col(ctx, '#8E4A3A'); ctx.set_line_width(10)
    for i in range(9): ctx.move_to(200 + i * 190, 830); ctx.line_to(260 + i * 190, 920); ctx.line_to(200 + i * 190, 1010); ctx.stroke()

def set_camp(ctx):
    _sky(ctx, '#E9B27A', '#F4D9B0', 700)
    _mountain(ctx, [(0, 600), (400, 520), (800, 590), (1200, 500), (1600, 580), (1920, 520)], '#C99E7A')
    set_col(ctx, PAL['dirt']); ctx.rectangle(0, 700, W, 380); ctx.fill()
    for tx in (220, 520, 1460, 1760):
        ctx.move_to(tx - 110, 740); ctx.line_to(tx, 590); ctx.line_to(tx + 110, 740); ctx.close_path(); fill_stroke(ctx, '#EADBB8', 3)
        set_col(ctx, INK); ctx.set_line_width(3); ctx.move_to(tx, 590); ctx.line_to(tx, 540); ctx.stroke()
        ctx.move_to(tx, 540); ctx.line_to(tx + 50, 555); ctx.line_to(tx, 570); ctx.close_path(); fill_stroke(ctx, PAL['red'], 2.5)
    set_col(ctx, '#B98F5C'); ctx.rectangle(0, 700, W, 10); ctx.fill()

def set_palace(ctx):
    set_col(ctx, '#E6CFA5'); ctx.paint()
    for cx in (180, 520, 1400, 1740):
        rrect(ctx, cx - 55, 120, 110, 720, 8); fill_stroke(ctx, '#D8BE8E', 3)
        rrect(ctx, cx - 85, 90, 170, 50, 8); fill_stroke(ctx, '#C9A46A', 3)
    for bx in (850, 1070):
        ctx.move_to(bx - 70, 100); ctx.line_to(bx + 70, 100); ctx.line_to(bx + 70, 520); ctx.line_to(bx, 470); ctx.line_to(bx - 70, 520); ctx.close_path(); fill_stroke(ctx, PAL['maroon'], 3)
        set_col(ctx, PAL['gold']); ctx.arc(bx, 250, 30, 0, 2 * math.pi); ctx.fill()
    set_col(ctx, '#B48A5A'); ctx.rectangle(0, 840, W, 240); ctx.fill()
    set_col(ctx, PAL['red']); ctx.rectangle(760, 840, 400, 240); ctx.fill()

def set_river(ctx):
    _sky(ctx, '#E76F51', '#F9C784', 640)
    set_col(ctx, '#FFE0A3'); ctx.arc(960, 600, 120, 0, 2 * math.pi); ctx.fill()
    _mountain(ctx, [(0, 620), (500, 560), (1000, 610), (1500, 550), (1920, 610)], '#A0607A')
    set_col(ctx, '#6E8B4E'); ctx.rectangle(0, 640, W, 440); ctx.fill()
    ctx.move_to(0, 760); ctx.curve_to(600, 700, 1300, 840, W, 760); ctx.line_to(W, 900); ctx.curve_to(1300, 980, 600, 840, 0, 900); ctx.close_path(); fill_stroke(ctx, '#5FA8D3', 3)
    tx = 1500  # the tree on the bank
    limb(ctx, [(tx, 760), (tx, 560)], 34, PAL['wood2'])
    _clouds(ctx, [(tx, 500, 90)], '#4F7A3A', 1.0)

def set_sunrise(ctx):
    _sky(ctx, '#8FB8DE', '#FBD38D', 760)
    set_col(ctx, '#FFF1C1'); ctx.arc(960, 720, 140, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(0, H); ctx.line_to(0, 820); ctx.line_to(600, 700); ctx.line_to(960, 560); ctx.line_to(1320, 700); ctx.line_to(W, 820); ctx.line_to(W, H); ctx.close_path(); fill_stroke(ctx, '#E8EEF4', 3)

def set_sky(ctx):
    _sky(ctx, '#4E8FC7', '#BFE0F2'); _clouds(ctx, [(300, 300, 80), (1400, 220, 90), (900, 800, 120), (1700, 700, 70)])

SETS = dict(mountains=set_mountains, peak=set_peak, room=set_room, camp=set_camp, palace=set_palace, river=set_river, sunrise=set_sunrise, sky=set_sky)
_CACHE = {}

def background(name, blur=9.5):
    key = (name, blur)
    if key not in _CACHE:
        s = surface(); ctx = cairo.Context(s); SETS[name](ctx)
        img = to_pil(s)
        if blur: img = img.filter(ImageFilter.GaussianBlur(blur))
        _CACHE[key] = from_pil(img)
    return _CACHE[key]
