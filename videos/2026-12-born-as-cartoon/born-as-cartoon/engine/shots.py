"""Shots: the story is told in pictures only — no words on screen (the narration carries the words).
Shot types: scene, closeup, object, impact, map, grow.
Every actor can ACT (idle, walk, jump, laugh, shake, wave, draw, slump, fade, enter) so nobody stands still.
Props: cradle, arrow (static or flying), heart, sparkles, bow_on_snow, big_bow, sword_swipe, rays, energy, army, dust."""
import math, random
import cairo
from . import art
from .base import W, H, INK, PAL, rgb, set_col, fill_stroke, rrect, ease_out, ease_in_out, pop, clamp

# ---------------------------------------------------------------- acting
def _ramp(lt, a):
    """value of an animated number: a number, or [from, to, at, dur]"""
    if isinstance(a, (int, float)): return a
    v0, v1, at, dur = a; return v0 + (v1 - v0) * ease_in_out((lt - at) / max(0.01, dur))

def draw_actor(ctx, cast, a, lt):
    who = cast[a['who']]
    t = lt + a.get('phase', 0)
    x, y, s = a.get('x', 960), a.get('y', 1000), a.get('s', 1)
    act = a.get('act', 'idle')
    kw = {}
    lean = 0.0; dy = 0.0; alpha = 1.0
    moving = False
    if 'to' in a:  # move to [x1, y1] between move_at and move_at + move_dur
        x1, y1 = a['to']; at, dur = a.get('move_at', 0), a.get('move_dur', 2.0)
        k = ease_in_out((lt - at) / dur); x, y = x + (x1 - x) * k, y + (y1 - y) * k
        moving = 0 < (lt - at) < dur
    if act == 'idle':
        lean = 0.025 * math.sin(t * 1.6); kw['head_tilt'] = 0.05 * math.sin(t * 1.1 + 1)
    elif act == 'walk' or (act == 'auto' and moving):
        ph = t * 7.5; kw['swing'] = 24 * math.sin(ph); dy = -abs(math.sin(ph)) * 14
        kw['arms'] = (12 + 18 * math.sin(ph), 6, 12 - 18 * math.sin(ph), 6); lean = 0.04
    elif act == 'jump':
        ph = t * 6; dy = -abs(math.sin(ph)) * 70; kw['swing'] = 10 * math.sin(ph)
        w = 15 * math.sin(ph * 2); kw['arms'] = (150 + w, 168, 150 - w, 168)
    elif act == 'laugh':
        dy = -abs(math.sin(t * 14)) * 10; kw['head_tilt'] = -0.18 + 0.06 * math.sin(t * 14); lean = -0.05
    elif act == 'shake':
        lean = 0.03 * math.sin(t * 40); dy = 3 * math.sin(t * 33)
    elif act == 'wave':
        w = 25 * math.sin(t * 8); kw['arms'] = (150 + w, 170 + w * 0.5, 12, 6)
    elif act == 'slump':
        lean = 0.06; kw['head_tilt'] = 0.25; dy = 6 * math.sin(t * 1.2)
    elif act == 'draw':  # draw the bow from rest to full over draw_dur, then hold with a tremble
        pk = ease_out((lt - a.get('draw_at', 0)) / a.get('draw_dur', 1.5)); kw['pull'] = pk
        if pk >= 1: lean = 0.006 * math.sin(t * 50)
    if a.get('enter'):  # spring in from below
        k = pop(lt - a.get('enter_at', 0), 0.45); dy += (1 - k) * 300
    if 'fade' in a:  # [at, dur] dissolve into light
        at, dur = a['fade']; alpha = 1 - clamp((lt - at) / dur)
        if alpha <= 0: return
    if 'heart' in a: kw['heart'] = _ramp(lt, a['heart'])
    if alpha < 1: ctx.push_group()
    if who['rig'] == 'baby':
        art.baby(ctx, x, y + dy, s, a.get('expr', 'grumpy'), t, flip=a.get('flip', False), heart=kw.get('heart', 0),
                 wiggle=a.get('wiggle', 1.0), **who.get('look', {}))
    else:
        art.adult(ctx, x, y + dy, s, who.get('look'), a.get('pose', 'stand'), a.get('expr', 'neutral'), a.get('flip', False), t,
                  a.get('prop'), lean=lean, **kw)
    if alpha < 1:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
        if alpha < 0.98:  # light particles rising where the body fades
            r = random.Random(int(lt * 30))
            for _ in range(int(40 * (1 - alpha))):
                px, py = x + r.uniform(-120, 120) * s, y - r.uniform(0, 560) * s - (1 - alpha) * 120
                art.sparkle(ctx, px, py, r.uniform(6, 16), 0.9)

# ---------------------------------------------------------------- props
def draw_props(ctx, cast, props, lt):
    for p in props or []:
        k = p['kind']
        if k == 'cradle':
            ctx.save(); ctx.translate(p['x'], p['y']); ctx.rotate(0.05 * math.sin(lt * 2.2) * p.get('rock', 1)); art.cradle(ctx, 0, 0, p.get('s', 1)); ctx.restore()
        elif k == 'cradle_front':
            ctx.save(); ctx.translate(p['x'], p['y']); ctx.rotate(0.05 * math.sin(lt * 2.2) * p.get('rock', 1)); art.cradle_front(ctx, 0, 0, p.get('s', 1)); ctx.restore()
        elif k == 'arrow':
            x0, y0, x1, y1 = p['from'] + p['to']
            if p.get('fly'):  # flies along an arc in `fly` seconds after `at`, leaving a glowing trail
                f = ease_in_out((lt - p.get('at', 0)) / p['fly'])
                if f <= 0: continue
                arc = p.get('arc', 200)
                path = lambda g: (x0 + (x1 - x0) * g, y0 + (y1 - y0) * g - math.sin(g * math.pi) * arc)
                cx, cy = path(f); nx, ny = path(clamp(f + 0.01))
                ang = math.atan2(ny - cy, nx - cx) if f < 0.995 else p.get('end_ang', 0.35)
                f0 = max(0, f - 0.35)
                for wdt, al in ((26, 0.18), (10, 0.6)):
                    set_col(ctx, '#FFF4C2', al); ctx.set_line_width(wdt); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                    ctx.move_to(*path(f0))
                    for i in range(1, 31): ctx.line_to(*path(f0 + (f - f0) * i / 30))
                    ctx.stroke()
                ln = 240 * p.get('w', 1)
                art.arrow(ctx, cx - math.cos(ang) * ln, cy - math.sin(ang) * ln, cx, cy, glow=True, w=p.get('w', 1))
            else:
                art.arrow(ctx, x0, y0, x1, y1, glow=p.get('glow', True), w=p.get('w', 1))
        elif k == 'sparkles':
            for i, (sx, sy) in enumerate(p['at']):
                art.sparkle(ctx, sx, sy, p.get('r', 26) * (0.6 + 0.4 * math.sin(lt * 6 + i * 1.7)))
        elif k == 'heart':
            x, y = p['x'], p['y']; r = _ramp(lt, p.get('r', 60)) * (1 + 0.12 * abs(math.sin(lt * 4.2)))
            g = cairo.RadialGradient(x, y, 0, x, y, r * 2.8); g.add_color_stop_rgba(0, *rgb('#FFE08A', 0.8)); g.add_color_stop_rgba(1, *rgb('#FF8A80', 0))
            ctx.set_source(g); ctx.arc(x, y, r * 2.8, 0, 2 * math.pi); ctx.fill()
            ctx.move_to(x, y + r * 0.9); ctx.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
            ctx.curve_to(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9); fill_stroke(ctx, PAL['red'], 5)
        elif k == 'bow_on_snow':
            ctx.save(); ctx.translate(p['x'], p['y']); ctx.rotate(0.18)
            set_col(ctx, '#C9D6E2'); ctx.save(); ctx.translate(0, 150); ctx.scale(1, 0.25); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore(); ctx.fill()
            ctx.move_to(0, -150); ctx.curve_to(70, -80, 70, 80, 0, 150)
            set_col(ctx, INK); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve(); set_col(ctx, PAL['wood']); ctx.set_line_width(12); ctx.stroke()
            set_col(ctx, '#F5F0E6'); ctx.set_line_width(3); ctx.move_to(0, -150); ctx.line_to(0, 150); ctx.stroke(); ctx.restore()
        elif k == 'big_bow':  # a huge bow the baby can't hold: wobbles, then falls over at `fall_at`
            f = ease_in_out((lt - p.get('fall_at', 1.0)) / 0.6); wob = 0.08 * math.sin(lt * 9) * (1 - f)
            ctx.save(); ctx.translate(p['x'], p['y']); ctx.rotate(wob + f * 1.35 * p.get('dir', 1)); s = p.get('s', 1.4)
            ctx.move_to(0, -300 * s); ctx.curve_to(120 * s, -160 * s, 120 * s, -20 * s, 0, 0)
            set_col(ctx, INK); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve(); set_col(ctx, PAL['wood']); ctx.set_line_width(17); ctx.stroke()
            set_col(ctx, '#F5F0E6'); ctx.set_line_width(4); ctx.move_to(0, -300 * s); ctx.line_to(0, 0); ctx.stroke(); ctx.restore()
        elif k == 'sword_swipe':  # an enemy blade sweeps in front of the face
            f = ease_out((lt - p.get('at', 0.1)) / 0.35); a = -1.9 + 1.6 * f
            if f > 0:
                ctx.save(); ctx.translate(p.get('x', 1900), p.get('y', 1250)); ctx.rotate(a)
                g = cairo.LinearGradient(0, 0, -900, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 1, 1, 0.35 * (1 - f))
                rrect(ctx, -1000, -60, 1000, 120, 60); ctx.set_source(g); ctx.fill()
                rrect(ctx, -980, -26, 760, 52, 10); fill_stroke(ctx, '#D9DEE3', 6); rrect(ctx, -240, -70, 40, 140, 10); fill_stroke(ctx, PAL['gold'], 6)
                rrect(ctx, -200, -22, 200, 44, 10); fill_stroke(ctx, PAL['wood2'], 6); ctx.restore()
        elif k == 'rays':  # rotating god rays
            x, y = p['x'], p['y']; a = _ramp(lt, p.get('alpha', 0.5))
            if a <= 0: continue
            ctx.save(); ctx.translate(x, y); ctx.rotate(lt * 0.15)
            for i in range(14):
                a0 = i * 2 * math.pi / 14; g = cairo.RadialGradient(0, 0, 0, 0, 0, 1100); g.add_color_stop_rgba(0, *rgb('#FFF1C1', a)); g.add_color_stop_rgba(1, *rgb('#FFF1C1', 0))
                ctx.move_to(0, 0); ctx.arc(0, 0, 1100, a0, a0 + 0.12); ctx.close_path(); ctx.set_source(g); ctx.fill()
            ctx.restore()
        elif k == 'energy':  # golden particles streaming from a body into a point (the arrow)
            sx, sy, tx, ty = p['from'] + p['to']; n = p.get('n', 70); r = random.Random(4)
            for i in range(n):
                off = r.random(); f = (lt * p.get('speed', 0.7) + off) % 1.0
                ox, oy = sx + r.uniform(-140, 140), sy + r.uniform(-260, 120)
                px, py = ox + (tx - ox) * f ** 1.6, oy + (ty - oy) * f ** 1.6
                art.sparkle(ctx, px, py, 5 + 12 * (1 - f), 0.9)
        elif k == 'army':  # rows of soldiers, marching or cheering, all moving
            who = p.get('who', 'soldier'); rows = p.get('rows', 2); n = p.get('n', 7)
            for rw in range(rows):
                ss = p.get('s', 0.45) * (0.8 + 0.2 * rw / max(1, rows - 1)); yy = p['y'] + rw * p.get('dy', 60)
                for i in range(n):
                    xx = p['x'] + i * p.get('dx', 120) + (rw % 2) * p.get('dx', 120) / 2 + lt * p.get('march', 0)
                    a = dict(who=who, x=xx, y=yy, s=ss, act=p.get('act', 'walk'), phase=i * 0.37 + rw, flip=p.get('flip', False),
                             pose=p.get('pose', 'stand'), expr=p.get('expr', 'angry'), prop=p.get('prop'))
                    draw_actor(ctx, cast, a, lt)
        elif k == 'dust':
            r = random.Random(9)
            for i in range(40):
                x = (r.uniform(0, W) + lt * r.uniform(20, 60)) % W; y = p.get('y', 900) + r.uniform(-120, 60)
                set_col(ctx, p.get('col', '#E8D3A8'), 0.25); ctx.arc(x, y, r.uniform(8, 30), 0, 2 * math.pi); ctx.fill()

# ---------------------------------------------------------------- camera
def camera(ctx, sh, lt, dur):
    z0, z1 = sh.get('push', [1.0, 1.06])
    z = z0 + (z1 - z0) * ease_in_out(lt / max(dur, 0.01))
    fx, fy = sh.get('focus', [960, 540])
    if 'pan' in sh:  # [dx, dy] over the shot
        k = ease_in_out(lt / max(dur, 0.01)); ctx.translate(-sh['pan'][0] * k, -sh['pan'][1] * k)
    sk = sh.get('shake')
    if sk:  # [at, strength]
        u = lt - sk[0]
        if 0 <= u < 0.45:
            r = random.Random(int(lt * 30)); amp = sk[1] * (1 - u / 0.45); ctx.translate(r.uniform(-amp, amp), r.uniform(-amp, amp))
    ctx.translate(fx, fy); ctx.scale(z, z); ctx.translate(-fx, -fy)

def paint_set(ctx, name, blur=True):
    ctx.set_source_surface(art.background(name, 9.5 if blur else 0), 0, 0); ctx.paint()

def vignette(ctx, a=0.16):
    g = cairo.RadialGradient(960, 540, 500, 960, 540, 1150); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.set_source(g); ctx.paint()

def tint(ctx, sh):
    if sh.get('tint'):
        col, a = sh['tint']; set_col(ctx, col, a); ctx.paint()

# ---------------------------------------------------------------- shot types
def s_scene(ctx, cast, sh, lt, dur):
    ctx.save(); camera(ctx, sh, lt, dur)
    paint_set(ctx, sh.get('set', 'mountains'), sh.get('blur', True))
    draw_props(ctx, cast, sh.get('props_back'), lt)
    for a in sh.get('actors', []): draw_actor(ctx, cast, a, lt)
    draw_props(ctx, cast, sh.get('props'), lt)
    ctx.restore(); tint(ctx, sh); vignette(ctx)

def s_closeup(ctx, cast, sh, lt, dur):
    a = dict(sh['actor']); who = cast[a['who']]; s = a.get('s', 2.3)
    head_y = 470 if who['rig'] != 'baby' else 300
    a.update(x=a.get('x', 960), y=a.get('y', 600 + head_y * s), s=s)
    s_scene(ctx, cast, dict(sh, actors=[a], push=sh.get('push', [1.0, 1.08]), focus=sh.get('focus', [960, 520])), lt, dur)

def s_object(ctx, cast, sh, lt, dur):
    ctx.save(); camera(ctx, dict(sh, push=[1.0, 1.05]), lt, dur)
    paint_set(ctx, sh.get('set', 'sky'))
    for a in sh.get('actors', []): draw_actor(ctx, cast, a, lt)
    ctx.restore()
    set_col(ctx, '#000000', 0.22); ctx.paint()
    draw_props(ctx, cast, [{'kind': 'rays', 'x': 1300, 'y': 380, 'alpha': [0, 0.35, 0.2, 0.6]}], lt)
    rise = (1 - pop(lt, 0.5)) * 220
    ctx.save(); ctx.translate(0, rise)
    art.arrow(ctx, 520, 760, 1400, 330, glow=True, w=1.6)
    for i, (sx, sy) in enumerate([(1440, 300), (1330, 430), (1500, 420), (1250, 300)]):
        art.sparkle(ctx, sx, sy, 34 * (0.6 + 0.4 * math.sin(lt * 7 + i * 1.7)))
    ctx.restore(); vignette(ctx)

def s_impact(ctx, cast, sh, lt, dur):
    c1, c2 = sh.get('colors', ['#F2B632', '#E4572E'])
    set_col(ctx, c2); ctx.paint()
    ctx.save(); ctx.translate(960, 620); ctx.rotate(lt * 0.35); set_col(ctx, c1)
    for i in range(18):
        a0 = i * 2 * math.pi / 18; ctx.move_to(0, 0); ctx.arc(0, 0, 1600, a0, a0 + math.pi / 18); ctx.close_path(); ctx.fill()
    ctx.restore()
    g = cairo.RadialGradient(960, 620, 0, 960, 620, 520); g.add_color_stop_rgba(0, 1, 1, 0.9, 0.85); g.add_color_stop_rgba(1, 1, 1, 0.9, 0); ctx.set_source(g); ctx.paint()
    if sh.get('burst', True):
        k = max(0.01, pop(lt, 0.3)); bx, by = sh.get('burst_at', [960, 560]); ctx.save(); ctx.translate(bx, by); ctx.scale(k, k)
        for i in range(24):
            r = 230 if i % 2 == 0 else 150; a0 = i * math.pi / 12
            (ctx.move_to if i == 0 else ctx.line_to)(math.cos(a0) * r, math.sin(a0) * r)
        ctx.close_path(); fill_stroke(ctx, '#FFF7D6', 5); ctx.restore()
    ctx.save(); camera(ctx, dict(sh, push=sh.get('push', [1.0, 1.05]), shake=sh.get('shake', [0, 14])), lt, dur)
    art.SIL = True
    try:
        for a in sh.get('actors', []): draw_actor(ctx, cast, a, lt)
        draw_props(ctx, cast, [p for p in sh.get('props', []) if p['kind'] in ('army', 'big_bow', 'arrow')], lt)
    finally:
        art.SIL = False
    draw_props(ctx, cast, [p for p in sh.get('props', []) if p['kind'] not in ('army', 'big_bow', 'arrow')], lt)
    ctx.restore()

def s_map(ctx, cast, sh, lt, dur):
    ctx.save(); camera(ctx, dict(sh, push=sh.get('push', [1.0, 1.08])), lt, dur)
    set_col(ctx, '#EADBB8'); ctx.paint()
    rnd = random.Random(11); set_col(ctx, '#C9B58C', 0.35)
    for _ in range(120): ctx.arc(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(4, 18), 0, 2 * math.pi); ctx.fill()
    glow = _ramp(lt, sh.get('glow', 0))
    ctx.move_to(120, 160); ctx.curve_to(500, 120, 760, 200, 900, 260); ctx.curve_to(980, 520, 900, 760, 980, 940); ctx.curve_to(600, 980, 300, 940, 140, 900); ctx.close_path(); fill_stroke(ctx, '#B9D7A0', 5)
    ctx.move_to(1800, 160); ctx.curve_to(1500, 120, 1200, 200, 1080, 260); ctx.curve_to(1000, 520, 1080, 760, 1000, 940); ctx.curve_to(1400, 980, 1650, 940, 1790, 900); ctx.close_path(); fill_stroke(ctx, '#E3B58F', 5)
    for cx, cy, col in ((480, 560, PAL['blue']), (1440, 560, PAL['maroon'])):  # a castle per land, flags waving
        rrect(ctx, cx - 60, cy - 40, 120, 80, 6); fill_stroke(ctx, '#E9DCC0', 4)
        for tx in (-60, 40): rrect(ctx, cx + tx, cy - 80, 20, 60, 3); fill_stroke(ctx, '#E9DCC0', 4)
        ctx.move_to(cx, cy - 40); ctx.line_to(cx, cy - 110); set_col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
        wv = 6 * math.sin(lt * 5 + cx); ctx.move_to(cx, cy - 110); ctx.line_to(cx + 55, cy - 98 + wv); ctx.line_to(cx, cy - 84); ctx.close_path(); fill_stroke(ctx, col, 3)
    mx, my = sh.get('from', [420, 380]); rx, ry = sh.get('to', [1380, 420])
    ctx.move_to(mx - 40, my + 30); ctx.line_to(mx, my - 30); ctx.line_to(mx + 40, my + 30); ctx.close_path(); fill_stroke(ctx, PAL['snow'], 4)
    f = ease_in_out((lt - sh.get('fly_at', 0.3)) / sh.get('fly', 2.0))
    if f > 0:
        set_col(ctx, PAL['red']); ctx.set_line_width(7); ctx.set_dash([18, 14]); ctx.move_to(mx, my)
        for i in range(1, 51):
            g = f * i / 50; ctx.line_to(mx + (rx - mx) * g, my + (ry - my) * g - math.sin(g * math.pi) * 220)
        ctx.stroke(); ctx.set_dash([])
        cx, cy = mx + (rx - mx) * f, my + (ry - my) * f - math.sin(f * math.pi) * 220
        art.sparkle(ctx, cx, cy, 40)
    if f >= 1:
        k = ease_out((lt - sh.get('fly_at', 0.3) - sh.get('fly', 2.0)) / 0.5)
        set_col(ctx, PAL['gold']); ctx.set_line_width(16); ctx.move_to(rx, ry); ctx.line_to(rx, ry + (960 - ry) * k); ctx.move_to(rx, ry); ctx.line_to(rx, ry - (ry - 140) * k); ctx.stroke()
    if glow > 0:  # the land that is now Iran glows
        g = cairo.RadialGradient(700, 540, 0, 700, 540, 900); g.add_color_stop_rgba(0, *rgb('#FFF1A8', 0.55 * glow)); g.add_color_stop_rgba(1, *rgb('#FFF1A8', 0))
        ctx.set_source(g); ctx.paint()
    ctx.restore(); vignette(ctx)

def s_grow(ctx, cast, sh, lt, dur):
    """time skip without words: the baby spins into light (and, if an actor is given, the grown hero steps out of it)"""
    ctx.save(); camera(ctx, dict(sh, push=[1.0, 1.04]), lt, dur)
    paint_set(ctx, sh.get('set', 'room'))
    f = ease_in_out(lt / sh.get('morph', 1.4))
    bx, by = sh.get('x', 960), sh.get('y', 1000)
    draw_props(ctx, cast, [{'kind': 'rays', 'x': bx, 'y': by - 300, 'alpha': 0.5 * math.sin(f * math.pi)}], lt)
    if f < 1:
        ctx.save(); ctx.translate(bx, by - 150); ctx.rotate(f * 6); ctx.scale(1 - f * 0.7, 1 - f * 0.7); ctx.translate(-bx, -(by - 150))
        ctx.push_group(); art.baby(ctx, bx, by, 0.8, 'happy', lt); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - f); ctx.restore()
    if f > 0.4 and sh.get('actor'):
        k = ease_out((f - 0.4) / 0.6)
        ctx.push_group(); draw_actor(ctx, cast, dict(sh['actor'], x=bx, y=by + (1 - k) * 80), lt); ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    r = random.Random(int(lt * 30))
    for _ in range(int(60 * math.sin(f * math.pi))):
        art.sparkle(ctx, bx + r.uniform(-260, 260), by - r.uniform(0, 600), r.uniform(8, 22))
    ctx.restore(); vignette(ctx)
    if lt < 0.12: set_col(ctx, '#FFFFFF', 0.7 * (1 - lt / 0.12)); ctx.paint()

TYPES = dict(scene=s_scene, closeup=s_closeup, object=s_object, impact=s_impact, map=s_map, grow=s_grow)

def overlays(ctx, sh, lt):
    """no words on screen; only light: a white flash on cuts that hit, a fade to black at the very end"""
    if sh.get('flash', sh['type'] == 'impact') and lt < 0.1:
        set_col(ctx, '#FFFFFF', 0.8 * (1 - lt / 0.1)); ctx.paint()
    fo = sh.get('fade_out')
    if fo and lt > fo[0]:
        set_col(ctx, '#000000', clamp((lt - fo[0]) / fo[1])); ctx.paint()

def stamp_shake(sh, lt):
    return 0, 0
