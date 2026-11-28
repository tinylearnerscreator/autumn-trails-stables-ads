import sys
sys.path.insert(0, '/home/claude/scratch')
from render import *

OUT = '/home/claude/scratch/out/'
os.makedirs(OUT, exist_ok=True)

HORSES = [('ATS_h2_moby.jpg', 'Moby', None), ('ATS_h3_oliver.jpg', 'Oliver', None), ('ATS_h4_jacoby.jpg', 'Jacoby', None),
          ('ATS_h5_dwayne.jpg', 'Dwayne', None), ('ATS_h6_jaxon_photo.jpg', 'Jaxon', None), ('ATS_h7_snickers.jpg', 'Snickers', None),
          ('ATS_h1_beetle.jpg', 'Beetle', 'In loving memory')]
CATS = [('ATS_c1_junior.jpg', 'Junior', 'The boss'), ('ATS_c2_chez.jpg', 'Chez', 'Greets every car'), ('ATS_c3_waldo.jpg', 'Waldo', 'Tack room greeter')]

# ---------- shared vertical scenes (1080x1920) ----------
VW, VH = 1080, 1920

def v_hook(line1, line2, image='ATS_cover_B.jpg', fy=0.4):
    def f(t, d):
        c = fill(img(image), VW, VH, zoom=1.0 + 0.08 * t / d, fy=fy)
        grad(c, top=True, h=1150, strength=240)
        y = text(c, line1, VW / 2, 230, font('serif', 92), fill=WHITE, maxw=940, alpha=fadein(t, 0.1), shadow_col=(0, 0, 0))
        text(c, line2, VW / 2, y + 30, font('med', 46), fill=(255, 226, 190), maxw=900, alpha=fadein(t, 0.9))
        return c
    return f

def v_page(file, title, name, sub=None, label_delay=0.25):
    def f(t, d):
        c = Image.new('RGB', (VW, VH), CREAM)
        text(c, title, VW / 2, 250, font('serif', 68), fill=MAROON, maxw=960)
        card(c, img(file), VW / 2, 990, 860, 1060, zoom=1.0 + 0.04 * t / d)
        a = fadein(t, label_delay)
        pill(c, name, VW / 2, 1580, font('bold', 60), alpha=a)
        if sub: text(c, sub, VW / 2, 1660, font('serifi', 44), fill=DARK, alpha=a)
        return c
    return f

def v_stats(lines, thumbs):
    def f(t, d):
        c = Image.new('RGB', (VW, VH), CREAM)
        for i, th in enumerate(thumbs):
            cx = VW / 2 + (i - 1) * 300
            card(c, img(th), cx, 1180 + abs(i - 1) * 50, 400, 560, zoom=1.0 + 0.03 * t / d, border=10)
        y = 300
        for i, (s, k, sz, col) in enumerate(lines):
            y = text(c, s, VW / 2, y, font(k, sz), fill=col, maxw=960, alpha=fadein(t, 0.15 + i * 0.35)) + 18
        return c
    return f

def v_end(price_line='$12.99 on Amazon', search='Search "Autumn Trails Stable"', mission='All royalties fund adaptive riding in Springfield, Ohio'):
    def f(t, d):
        c = Image.new('RGB', (VW, VH), MAROON)
        card(c, img('ATS_front_cover.jpg'), VW / 2, 820, 700, 960, zoom=1.0 + 0.03 * t / d, border=0)
        a = fadein(t, 0.3)
        text(c, price_line, VW / 2, 1360, font('serif', 84), fill=WHITE, alpha=a)
        pill(c, search, VW / 2, 1520, font('med', 44), bg=GOLD, fg=WHITE, alpha=fadein(t, 0.7))
        text(c, mission, VW / 2, 1610, font('reg', 36), fill=(255, 226, 190), maxw=900, alpha=fadein(t, 1.0))
        return c
    return f

# ---------- 1. Meet the herd, 9:16 ----------
def meet_the_herd():
    sc = [(3.0, v_hook('Real therapy horses. Real stories.', 'Autumn Trails Stable, Springfield, Ohio')),
          (2.4, v_hook('Now they\'re a coloring book.', '35 designs for grown-ups', image='ATS_cover_A.jpg', fy=0.3))]
    for f, n, sub in HORSES:
        sc.append((1.9 if not sub else 2.6, v_page(f, 'Meet the herd', n, sub)))
    for f, n, sub in CATS:
        sc.append((1.6, v_page(f, 'Plus the barn cats', n, sub, label_delay=0.15)))
    sc.append((3.0, v_stats([('35 designs', 'serif', 88, MAROON), ('One per page, so markers won\'t bleed through', 'med', 42, DARK),
                             ('14 Ohio Valley breeds + 8 back-road scenes', 'med', 42, DARK)],
                            ['ATS_16_coveredbridge.jpg', 'ATS_10_belgian.jpg', 'ATS_15_bankbarn.jpg'])))
    sc.append((4.2, v_end()))
    return sc

# ---------- 2. Guess the breed, 9:16 ----------
BREEDS = [('ATS_04_rockymountain.jpg', 'Rocky Mountain Horse', 'Despite the name, it comes from eastern Kentucky.'),
          ('ATS_03_standardbred.jpg', 'Standardbred', 'The breed of the Little Brown Jug race in Delaware, Ohio.'),
          ('ATS_10_belgian.jpg', 'Belgian draft horse', 'Still pulling plows on Ohio Amish farms.')]

def guess(file, name, fact, num):
    def f(t, d):
        c = Image.new('RGB', (VW, VH), CREAM)
        text(c, f'Guess the breed  {num}/3', VW / 2, 190, font('serif', 66), fill=MAROON)
        card(c, img(file), VW / 2, 960, 820, 980, zoom=1.0 + 0.04 * t / d)
        if t < 3.0:
            k = 3 - int(t)
            r = 95; cx, cy = VW / 2, 1590
            dd = ImageDraw.Draw(c)
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
            fr = t - int(t); dd.arc([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], -90, -90 + 360 * (1 - fr), fill=MAROON, width=10)
            s = str(k); w = dd.textlength(s, font=font('bold', 110))
            dd.text((cx - w / 2, cy - 72), s, font=font('bold', 110), fill=WHITE)
        else:
            a = fadein(t, 3.0, 0.3)
            pill(c, name, VW / 2, 1560, font('bold', 56), alpha=a)
            text(c, fact, VW / 2, 1650, font('serifi', 42), fill=DARK, maxw=900, alpha=a)
        return c
    return f

def guess_the_breed():
    sc = [(2.6, v_hook('Horse people only.', 'Can you name these Ohio Valley breeds?', image='ATS_cover_B.jpg'))]
    for i, (f, n, fact) in enumerate(BREEDS):
        sc.append((5.6, guess(f, n, fact, i + 1)))
    sc.append((2.6, v_stats([('All 14 breeds are in the book', 'serif', 72, MAROON), ('Plus 7 real therapy horses from Autumn Trails Stable', 'med', 42, DARK)],
                            ['ATS_05_kmsh.jpg', 'ATS_h2_moby.jpg', 'ATS_12_haflinger.jpg'])))
    sc.append((4.0, v_end()))
    return sc

# ---------- 3. YouTube in-stream 16:9, 30 s ----------
HW, HH = 1920, 1080

def h_hook(line1, line2, image, sub_delay=1.4):
    def f(t, d):
        c = Image.new('RGB', (HW, HH), CREAM)
        c.paste(fill(img(image), 860, HH, zoom=1.0 + 0.06 * t / d, fy=0.35), (0, 0))
        y = text(c, line1, 1390, 330, font('serif', 84), fill=MAROON, maxw=920, alpha=fadein(t, 0.1))
        text(c, line2, 1390, y + 40, font('med', 44), fill=DARK, maxw=900, alpha=fadein(t, sub_delay))
        return c
    return f

def h_strip(files, title, sub, speed=60):
    def f(t, d):
        c = Image.new('RGB', (HW, HH), CREAM)
        text(c, title, HW / 2, 70, font('serif', 64), fill=MAROON, maxw=1700)
        text(c, sub, HW / 2, 160, font('med', 38), fill=DARK, maxw=1600, alpha=fadein(t, 0.4))
        x0 = 330 - speed * t
        for i, fl in enumerate(files):
            card(c, img(fl), x0 + i * 560, 660, 500, 640, border=10)
        return c
    return f

def h_names(entries, title):
    def f(t, d):
        c = Image.new('RGB', (HW, HH), CREAM)
        text(c, title, HW / 2, 70, font('serif', 64), fill=MAROON)
        n = len(entries)
        for i, (fl, nm, _) in enumerate(entries):
            cx = HW / 2 + (i - (n - 1) / 2) * 600
            card(c, img(fl), cx, 590, 500, 680, zoom=1.0 + 0.03 * t / d, border=10)
            pill(c, nm, cx, 990, font('bold', 44), alpha=fadein(t, 0.2 + i * 0.25))
        return c
    return f

def h_end(line='Every copy funds riding lessons for kids, veterans and first responders.'):
    def f(t, d):
        c = Image.new('RGB', (HW, HH), MAROON)
        card(c, img('ATS_front_cover.jpg'), 560, HH / 2, 640, 900, zoom=1.0 + 0.03 * t / d, border=0)
        text(c, '$12.99 on Amazon', 1360, 300, font('serif', 92), fill=WHITE, alpha=fadein(t, 0.2))
        pill(c, 'Search "Autumn Trails Stable"', 1360, 500, font('med', 46), bg=GOLD, alpha=fadein(t, 0.6))
        text(c, line, 1360, 620, font('reg', 40), fill=(255, 226, 190), maxw=880, alpha=fadein(t, 1.0))
        return c
    return f

def youtube_30():
    return [(5.0, h_hook('Color the real therapy horses of Autumn Trails Stable.', 'Seven horses, three barn cats, 35 designs for grown-ups.', 'ATS_cover_B.jpg')),
            (5.5, h_names(HORSES[:3], 'Meet Moby, Oliver and Jacoby')),
            (5.0, h_names(CATS, 'Plus three bossy barn cats')),
            (8.5, h_strip(['ATS_16_coveredbridge.jpg', 'ATS_04_rockymountain.jpg', 'ATS_15_bankbarn.jpg', 'ATS_10_belgian.jpg',
                           'ATS_17_bluegrass.jpg', 'ATS_03_standardbred.jpg', 'ATS_18_ridgetrail.jpg'],
                          '35 designs for grown-ups', '14 Ohio Valley breeds, covered bridges, bank barns and bluegrass pastures. One design per page.')),
            (7.4, h_end())]

def youtube_bumper():
    return [(3.0, h_hook('Know a horse lover?', 'Color the real horses of Autumn Trails Stable.', 'ATS_cover_A.jpg', sub_delay=0.8)),
            (3.35, h_end('Every copy helps a rider.'))]

# ---------- 4. Facebook feed 1:1, 15 s ----------
SW = SH = 1080

def s_hook(t, d):
    c = fill(img('ATS_cover_A.jpg'), SW, SH, zoom=1.0 + 0.07 * t / d, fy=0.25)
    grad(c, top=True, h=560, strength=215)
    text(c, 'The horse lover\'s gift that gives back', SW / 2, 90, font('serif', 76), fill=WHITE, maxw=960, shadow_col=(0, 0, 0), alpha=fadein(t, 0.1))
    return c

def s_page(file, cap):
    def f(t, d):
        c = Image.new('RGB', (SW, SH), CREAM)
        card(c, img(file), SW / 2, 470, 620, 760, zoom=1.0 + 0.04 * t / d, border=10)
        pill(c, cap, SW / 2, 960, font('bold', 46), alpha=fadein(t, 0.2))
        return c
    return f

def s_end(t, d):
    c = Image.new('RGB', (SW, SH), MAROON)
    card(c, img('ATS_front_cover.jpg'), 330, SH / 2, 520, 860, zoom=1.0 + 0.03 * t / d, border=0)
    text(c, '$12.99', 810, 250, font('serif', 110), fill=WHITE, maxw=460, alpha=fadein(t, 0.2))
    text(c, 'on Amazon', 810, 390, font('med', 46), fill=WHITE, maxw=460, alpha=fadein(t, 0.4))
    text(c, 'Search "Autumn Trails Stable"', 810, 520, font('bold', 40), fill=(255, 226, 190), maxw=440, alpha=fadein(t, 0.7))
    text(c, 'All royalties fund adaptive riding in Springfield, Ohio', 810, 700, font('reg', 34), fill=WHITE, maxw=440, alpha=fadein(t, 1.0))
    return c

def facebook_square():
    return [(3.2, s_hook), (2.3, s_page('ATS_h2_moby.jpg', 'Real ATS therapy horses')),
            (2.3, s_page('ATS_16_coveredbridge.jpg', 'Covered bridges and back roads')),
            (2.3, s_page('ATS_c2_chez.jpg', 'Even the barn cats')),
            (2.3, s_page('ATS_19_draftteam.jpg', '35 designs, one per page')),
            (4.0, s_end)]

JOBS = {
    'ATS_Ad_MeetTheHerd_9x16.mp4': (VW, VH, meet_the_herd),
    'ATS_Ad_GuessTheBreed_9x16.mp4': (VW, VH, guess_the_breed),
    'ATS_Ad_YouTube_30s_16x9.mp4': (HW, HH, youtube_30),
    'ATS_Ad_YouTube_Bumper_6s_16x9.mp4': (HW, HH, youtube_bumper),
    'ATS_Ad_Facebook_Gift_1x1.mp4': (SW, SH, facebook_square),
}

if __name__ == '__main__':
    mode = sys.argv[1]
    names = sys.argv[2:] or list(JOBS)
    for nm in names:
        W, H, fn = JOBS[nm]
        sc = fn()
        if mode == 'stills':
            for i, (d, f) in enumerate(sc):
                f(d * 0.8, d).save(f'/tmp/st_{nm[7:-4]}_{i:02d}.jpg', quality=80)
        else:
            render(OUT + nm, W, H, sc)
