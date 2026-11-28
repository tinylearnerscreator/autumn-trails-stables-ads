import sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

A = '/home/claude/scratch/assets/'
S = A + 'src/'
G = '/usr/share/fonts/truetype/google-fonts/'
FPS = 30
CREAM = (247, 240, 230)
MAROON = (122, 46, 31)
GOLD = (201, 130, 43)
DARK = (43, 29, 22)
WHITE = (255, 255, 255)

_fc = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fc:
        if kind == 'serif':
            f = ImageFont.truetype(G + 'Lora-Variable.ttf', size)
            try: f.set_variation_by_name('Bold')
            except Exception: pass
        elif kind == 'serifi':
            f = ImageFont.truetype(G + 'Lora-Italic-Variable.ttf', size)
        elif kind == 'bold':
            f = ImageFont.truetype(G + 'Poppins-Bold.ttf', size)
        elif kind == 'med':
            f = ImageFont.truetype(G + 'Poppins-Medium.ttf', size)
        else:
            f = ImageFont.truetype(G + 'Poppins-Regular.ttf', size)
        _fc[k] = f
    return _fc[k]

_ic = {}
def img(name):
    if name not in _ic:
        p = name if name.startswith('/') else (A + name if os.path.exists(A + name) else S + name)
        _ic[name] = Image.open(p).convert('RGB')
    return _ic[name]

def ease(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def fill(im, W, H, zoom=1.0, fx=0.5, fy=0.5):
    s = max(W / im.width, H / im.height) * zoom
    w, h = int(im.width * s + 0.5), int(im.height * s + 0.5)
    r = im.resize((w, h), Image.LANCZOS)
    x = int((w - W) * fx); y = int((h - H) * fy)
    return r.crop((x, y, x + W, y + H))

_sc = {}
def shadow(w, h, rad=28, off=14, alpha=90):
    k = (w, h)
    if k not in _sc:
        pad = rad * 3
        m = Image.new('L', (w + pad * 2, h + pad * 2), 0)
        ImageDraw.Draw(m).rectangle([pad, pad + off, pad + w, pad + h + off], fill=alpha)
        _sc[k] = (m.filter(ImageFilter.GaussianBlur(rad)), pad)
    return _sc[k]

def card(canvas, im, cx, cy, maxw, maxh, zoom=1.0, border=14):
    s = min(maxw / im.width, maxh / im.height) * zoom
    w, h = int(im.width * s), int(im.height * s)
    m, pad = shadow(w + 2 * border, h + 2 * border)
    x0 = int(cx - w / 2 - border); y0 = int(cy - h / 2 - border)
    canvas.paste((0, 0, 0), (x0 - pad, y0 - pad), m)
    canvas.paste(WHITE, (x0, y0, x0 + w + 2 * border, y0 + h + 2 * border))
    canvas.paste(im.resize((w, h), Image.LANCZOS), (x0 + border, y0 + border))
    return (x0, y0, x0 + w + 2 * border, y0 + h + 2 * border)

def wrap(d, text, f, maxw):
    out = []
    for para in text.split('\n'):
        words = para.split(' '); line = ''
        for wd in words:
            t = (line + ' ' + wd).strip()
            if d.textlength(t, font=f) <= maxw: line = t
            else:
                if line: out.append(line)
                line = wd
        out.append(line)
    return out

def text(canvas, s, cx, y, f, fill=DARK, maxw=None, spacing=1.18, alpha=1.0, shadow_col=None, anchor='c'):
    d = ImageDraw.Draw(canvas)
    lines = wrap(d, s, f, maxw or canvas.width - 120)
    lh = int(f.size * spacing)
    if alpha < 1.0:
        layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    else:
        layer = None; ld = d
    for i, l in enumerate(lines):
        w = d.textlength(l, font=f)
        x = cx - w / 2 if anchor == 'c' else cx
        yy = y + i * lh
        if shadow_col is not None:
            ld.text((x + 3, yy + 3), l, font=f, fill=shadow_col)
        ld.text((x, yy), l, font=f, fill=fill)
    if layer is not None:
        a = layer.split()[3].point(lambda v: int(v * alpha)); layer.putalpha(a)
        canvas.paste(layer, (0, 0), layer)
    return y + len(lines) * lh

def pill(canvas, s, cx, cy, f, bg=MAROON, fg=WHITE, padx=44, pady=20, alpha=1.0):
    d = ImageDraw.Draw(canvas)
    w = d.textlength(s, font=f); h = f.size
    box = [cx - w / 2 - padx, cy - h / 2 - pady, cx + w / 2 + padx, cy + h / 2 + pady + 8]
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle(box, radius=int((box[3] - box[1]) / 2), fill=bg + (255,))
    ld.text((cx - w / 2, cy - h / 2 - 2), s, font=f, fill=fg + (255,))
    if alpha < 1:
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    canvas.paste(layer, (0, 0), layer)

def grad(canvas, top=True, h=700, strength=200):
    W, H = canvas.size
    g = Image.new('L', (1, h))
    for i in range(h):
        v = (1 - i / h) if top else (i / h)
        g.putpixel((0, i), int(strength * v ** 1.4))
    g = g.resize((W, h))
    canvas.paste((20, 12, 8), (0, 0 if top else H - h), g)

def fadein(t, start, dur=0.35):
    return ease((t - start) / dur)

def render(out, W, H, scenes, xfade=0.35):
    starts = []; T = 0
    for i, (d, fn) in enumerate(scenes):
        starts.append(T); T += d - (xfade if i < len(scenes) - 1 else 0)
    n = int(round(T * FPS))
    tmp = out[:-4] + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS
        act = [i for i in range(len(scenes)) if starts[i] <= t < starts[i] + scenes[i][0]]
        i = act[-1] if act else len(scenes) - 1
        fr = scenes[i][1](t - starts[i], scenes[i][0])
        if len(act) > 1:
            j = act[0]
            prev = scenes[j][1](t - starts[j], scenes[j][0])
            a = ease((t - starts[i]) / xfade)
            fr = Image.blend(prev, fr, a)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)
    else: raise SystemExit('ffmpeg failed ' + out)
    print('wrote', out, round(T, 2), 's')

def still(out, W, H, fn, t, d):
    fn(t, d).save(out, quality=88)
