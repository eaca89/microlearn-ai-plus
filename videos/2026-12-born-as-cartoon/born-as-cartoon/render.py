"""Render a «اگه جای X به دنیا می‌اومدی» film from shots.json.
   python render.py shots.json out_dir            -> out_dir/film.mp4 + contact_sheet.png + character_sheet.png
   python render.py shots.json out_dir --sheets   -> only the two sheets (fast check before the full render)
   python render.py shots.json out_dir --frames 3.5,12   -> single frames as PNG (for checking)
Needs: pycairo, numpy, Pillow (with raqm, or arabic-reshaper + python-bidi), ffmpeg."""
import json, os, subprocess, sys, math
from multiprocessing import Pool
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import base, art, shots as S, audio
from engine.base import W, H, FPS

def load(path):
    spec = json.load(open(path, encoding='utf-8'))
    root = os.path.dirname(os.path.abspath(path))
    spec['audio_path'] = os.path.join(root, spec['audio'])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', spec['audio_path']], capture_output=True, text=True).stdout)
    spec['total'] = dur + spec.get('tail', 1.5)
    sh = sorted(spec['shots'], key=lambda s: s['t'])
    for i, s in enumerate(sh): s['end'] = sh[i + 1]['t'] if i + 1 < len(sh) else spec['total']
    spec['shots'] = sh
    return spec

SPEC = None
def _init(path):
    global SPEC; SPEC = load(path)

def frame_at(t, spec=None):
    spec = spec or SPEC
    sh = spec['shots'][0]
    for s in spec['shots']:
        if s['t'] <= t: sh = s
    lt, dur = t - sh['t'], sh['end'] - sh['t']
    surf = base.surface(); ctx = cairo.Context(surf)
    dx, dy = S.stamp_shake(sh, lt)
    ctx.translate(dx, dy)
    S.TYPES[sh['type']](ctx, spec['cast'], sh, lt, dur)
    S.overlays(ctx, sh, lt)
    return surf

VENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']

def _segment(job):
    """render frames [a, b) straight into its own video-only MP4 (each worker has its own ffmpeg: no shared pipe)"""
    path, a, b, out = job
    spec = load(path)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + VENC + [out],
                          stdin=subprocess.PIPE)
    for i in range(a, b):
        f = frame_at(i / FPS, spec); f.flush(); ff.stdin.write(bytes(f.get_data()))
    ff.stdin.close(); ff.wait()
    return out

def character_sheet(spec, out):
    surf = base.surface(); ctx = cairo.Context(surf)
    base.set_col(ctx, '#F3E7CF'); ctx.paint()
    cast = list(spec['cast'].items()); n = len(cast); gap = 1800 / max(1, n)
    for i, (cid, c) in enumerate(cast):
        x = 1860 - gap * (i + 0.5); s = 0.78 if c['rig'] != 'baby' else 0.85
        if c['rig'] == 'baby': art.baby(ctx, x, 900, s, 'grumpy', 1.0, **c.get('look', {}))
        else: art.adult(ctx, x, 900, s, c.get('look'), c.get('pose', 'stand'), c.get('expr', 'neutral'), t=1.0)
        base.draw_text(ctx, c.get('name', cid), x, 990, 42, fill=base.INK)  # the sheet is for checking, not for the film
    base.to_pil(surf).convert('RGB').save(out)

def contact_sheet(spec, out, n=24):
    from PIL import Image
    tw, th = 480, 270; sheet = Image.new('RGB', (tw * 6, th * 4), 'black')
    for k in range(n):
        t = (k + 0.5) * spec['total'] / n
        img = base.to_pil(frame_at(t, spec)).convert('RGB').resize((tw, th))
        sheet.paste(img, ((k % 6) * tw, (k // 6) * th))
    sheet.save(out)

def main():
    path, out_dir = sys.argv[1], sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
    spec = load(path); _init(path)
    if '--frames' in sys.argv:
        for t in sys.argv[sys.argv.index('--frames') + 1].split(','):
            base.to_pil(frame_at(float(t), spec)).convert('RGB').save(os.path.join(out_dir, f'frame_{float(t):06.2f}.png'))
        return
    character_sheet(spec, os.path.join(out_dir, 'character_sheet.png'))
    contact_sheet(spec, os.path.join(out_dir, 'contact_sheet.png'))
    if '--sheets' in sys.argv: print('sheets written'); return
    wav = os.path.join(out_dir, 'mix.wav'); audio.mix(spec, os.path.dirname(os.path.abspath(path)), wav)
    n = int(math.ceil(spec['total'] * FPS)); out = os.path.join(out_dir, 'film.mp4')
    k = max(1, min(12, (os.cpu_count() or 2) - 1)); step = math.ceil(n / k)
    jobs = [(path, a, min(n, a + step), os.path.join(out_dir, f'seg_{j:02d}.mp4')) for j, a in enumerate(range(0, n, step))]
    print(f'{n} frames in {len(jobs)} segments', flush=True)
    with Pool(len(jobs)) as pool:
        segs = pool.map(_segment, jobs)
    lst = os.path.join(out_dir, 'segments.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    for p in segs + [lst]: os.remove(p)
    print('done', out)

if __name__ == '__main__':
    main()
