"""Sound: the voice on top, a real music track under it (ducked while the voice speaks, with a level curve that follows
the story), and real sound-effect files placed on shot events. Use only music/SFX you may use (e.g. the YouTube Audio
Library, or your own). Spec keys:
  "music": {"file": "audio/music.mp3", "offset": 8, "gain_db": -12, "duck_db": -9, "levels": [[t, db], ...], "fade_out": 3}
  shot "sfx": [["file-stem-or-path", at_seconds, gain_db], ...]   (files looked up in spec["sfx_dir"], default "audio")"""
import os, subprocess, wave
import numpy as np

SR = 48000

def read_audio(path, offset=0.0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(offset), '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)

def _find(root, sfx_dir, name):
    for cand in (name, os.path.join(sfx_dir, name)):
        for ext in ('', '.mp3', '.wav', '.ogg', '.flac'):
            p = os.path.join(root, cand + ext)
            if os.path.isfile(p): return p
    raise FileNotFoundError(f'sound effect not found: {name}')

def _curve(points, n, default=0.0):
    if not points: return np.full(n, default)
    ts = np.array([p[0] for p in points]) * SR; vs = np.array([p[1] for p in points], float)
    return np.interp(np.arange(n), ts, vs)

def mix(spec, root, out_wav):
    total = spec['total']; n = int(total * SR)
    out = np.zeros((n, 2))
    vo = read_audio(spec['audio_path'])[:n]; out[:len(vo)] += vo
    # voice envelope for ducking (smoothed, 0..1)
    mono = np.abs(vo.mean(axis=1)); hop = 480
    env = np.array([mono[i:i + hop].max() if i < len(mono) else 0 for i in range(0, n, hop)])
    env = (env > 0.02).astype(float)
    k = np.ones(25) / 25; env = np.clip(np.convolve(env, k, 'same') * 2, 0, 1)
    duck = np.repeat(env, hop)[:n]; duck = np.pad(duck, (0, max(0, n - len(duck))))
    m = spec.get('music')
    if m:
        mus = read_audio(os.path.join(root, m['file']), m.get('offset', 0))[:n]
        if len(mus) < n: mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
        db = m.get('gain_db', -12) + _curve(m.get('levels'), n) + duck * m.get('duck_db', -9)
        g = 10 ** (db / 20)
        t = np.arange(n) / SR
        g *= np.clip(t / 0.4, 0, 1) * np.clip((total - t) / m.get('fade_out', 3.0), 0, 1)
        out += mus * g[:, None]
    sfx_dir = spec.get('sfx_dir', 'audio'); cache = {}
    for sh in spec['shots']:
        for e in sh.get('sfx', []):
            name, at = e[0], e[1]; gdb = e[2] if len(e) > 2 else -6
            if name not in cache: cache[name] = read_audio(_find(root, sfx_dir, name))
            s = cache[name]; i = int((sh['t'] + at) * SR)
            if i >= n: continue
            j = min(n, i + len(s)); out[i:j] += s[:j - i] * 10 ** (gdb / 20)
    peak = np.abs(out).max()
    if peak > 0.97: out *= 0.97 / peak
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
