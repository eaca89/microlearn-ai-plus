"""Base layer: canvas size, palette, easing, Persian text, cairo <-> Pillow.
Persian text is shaped by Pillow + raqm (or arabic_reshaper + python-bidi when raqm is missing),
so letters join and read right-to-left. Never draw Persian with cairo's show_text: it does no shaping."""
import math, os
from functools import lru_cache
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, features

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, '..', 'fonts')
FONT_BOLD = os.path.join(FONT_DIR, 'Vazirmatn-Bold.ttf')
FONT_BLACK = os.path.join(FONT_DIR, 'Vazirmatn-Black.ttf')

# ---------- palette (hex) ----------
INK = '#1F1A1A'
PAL = dict(
    ink=INK, white='#FFFFFF', cream='#F6EBD2', cream2='#EADBB8', red='#D7332B', green='#2FA84F', gold='#F2B632',
    orange='#F0892E', sky='#8FC7E8', skytop='#5FA6D6', dusk='#F4A261', night='#2B3A67', snow='#F4F7FA',
    skin='#E9B48A', skin2='#C98A5E', blush='#F28B82', wood='#9A6236', wood2='#6E4220', stone='#B9A68A',
    grass='#8DBF5A', dirt='#C9A46A', blue='#2F6FB3', teal='#2A9D8F', purple='#6B4C9A', maroon='#8E2C2C',
)

def rgb(h, a=1.0):
    h = PAL.get(h, h).lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def mix(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return '#%02x%02x%02x' % tuple(int((a[i] * (1 - t) + b[i] * t) * 255) for i in range(3))

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in_out(t): t = clamp(t); return t * t * (3 - 2 * t)
def spring(t, k=10.0):
    """0 -> 1 with one soft overshoot; t in seconds-ish units (0..1 covers the move)."""
    t = clamp(t)
    return 1 - math.exp(-k * t * 0.6) * math.cos(t * k * 1.1)
def pop(t, dur=0.35):
    """scale for a pop-in: 0 -> 1.12 -> 1"""
    if t <= 0: return 0.0
    if t >= dur: return 1.0
    return spring(t / dur, 9)

FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
def fa(s): return str(s).translate(FA_DIGITS)

# ---------- cairo helpers ----------
def surface():
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

def set_col(ctx, c, a=1.0):
    ctx.set_source_rgba(*rgb(c, a))

def fill_stroke(ctx, fill, lw=4.5, stroke=INK, alpha=1.0):
    set_col(ctx, fill, alpha); ctx.fill_preserve()
    if lw: set_col(ctx, stroke, alpha); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    else: ctx.new_path()

def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def limb(ctx, pts, width, color, lw=4.5):
    """a thick rounded limb with an ink outline"""
    for wdt, col in ((width + 2 * lw, INK), (width, color)):
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        set_col(ctx, col); ctx.set_line_width(wdt); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

# ---------- cairo <-> Pillow ----------
def to_pil(surf):
    w, h = surf.get_width(), surf.get_height()
    a = np.ndarray((h, surf.get_stride() // 4, 4), np.uint8, buffer=surf.get_data())[:, :w]
    return Image.fromarray(a[..., [2, 1, 0, 3]].copy(), 'RGBA')

def from_pil(img):
    img = img.convert('RGBA'); w, h = img.size
    a = np.asarray(img).astype(np.uint16)
    al = a[..., 3:4]
    pre = (a[..., :3] * al // 255).astype(np.uint8)
    bgra = np.concatenate([pre[..., ::-1], al.astype(np.uint8)], axis=2)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    dst = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, buffer=s.get_data())
    dst[:, :w] = bgra; s.mark_dirty()
    return s

# ---------- Persian text ----------
RAQM = features.check('raqm')
if not RAQM:
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
    except ImportError:
        raise SystemExit('Persian text needs Pillow with raqm, or: pip install arabic-reshaper python-bidi')

@lru_cache(maxsize=512)
def text_img(text, size, fill='white', stroke=0, stroke_fill=INK, black=False):
    """Persian/English text -> (cairo surface, w, h). Cached."""
    path = FONT_BLACK if black else FONT_BOLD
    if RAQM:
        font = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM); shown, kw = text, dict(direction='rtl', language='fa')
        if all(ord(ch) < 128 for ch in text): kw = {}
    else:
        font = ImageFont.truetype(path, size); shown, kw = get_display(arabic_reshaper.reshape(text)), {}
    probe = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    x0, y0, x1, y1 = probe.textbbox((0, 0), shown, font=font, stroke_width=stroke, **kw)
    pad = 6 + stroke
    img = Image.new('RGBA', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - x0, pad - y0), shown, font=font, fill=tuple(int(v * 255) for v in rgb(fill)[:3]),
                             stroke_width=stroke, stroke_fill=tuple(int(v * 255) for v in rgb(stroke_fill)[:3]), **kw)
    return from_pil(img), img.size[0], img.size[1]

def draw_text(ctx, text, x, y, size, fill='white', stroke=0, stroke_fill=INK, alpha=1.0, anchor='c', scale=1.0, black=False, rot=0.0):
    """anchor: c (center), r (right edge at x — natural for Persian), l"""
    s, w, h = text_img(str(text), int(size), fill, int(stroke), stroke_fill, black)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
    ox = {'c': -w / 2, 'r': -w, 'l': 0}[anchor]
    ctx.set_source_surface(s, ox, -h / 2); ctx.paint_with_alpha(alpha); ctx.restore()
    return w * scale, h * scale

def text_size(text, size, stroke=0, black=False):
    _, w, h = text_img(str(text), int(size), 'white', int(stroke), INK, black)
    return w, h
