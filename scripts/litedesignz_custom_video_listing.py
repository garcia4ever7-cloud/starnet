#!/usr/bin/env python3
"""Listing photos for the custom slideshow video 4634585355 in ANY theme (LiteDesignz, 2026-12-22). $0, local, PIL only.

  python3 -I scripts/litedesignz_custom_video_listing.py PLAN.json

PLAN = {"out_dir": ".../listing",
        "scenes": {"cover": "<scene with one chroma TV>", "memorial": "...", ..., "graduation": "<TV + laptop + tablet + phone>"},
        "themes": [{"key": "wedding", "title": "<frame of the title card>", "photo": "<frame of a photo scene>",
                    "card": "<frame of a text card>", "closing": "<frame of the closing name card>"}, ... six themes]}
Every frame is a real frame pulled from that theme's sample video (gom_build v8); scripts/litedesignz_screen_composite.py
puts them on the Higgsfield scenes' chroma screens (blue or green). Writes 01-cover (TV with all six title cards),
02-07 one themed scene per theme, 08-how-it-works, 09-whats-included (3000x2250 JPEG q90, the shop's newer 4:3 size)
and alt.json. Counts on the images are read from the theme folders, never typed. Scenes: the cover is this listing's own
TV scene (Higgsfield 095f4ca2); five were made for this listing on 2026-12-22; graduation's (5b8cefbb) was never used.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import litedesignz_screen_composite as SC  # noqa: E402

FD = os.path.expanduser('~/.local/share/fonts/litedesignz')
SL = os.path.expanduser('~/.local/share/StarNet/workspaces/webdesigner/slideshow')
OUT_W, OUT_H = 3000, 2250
COCOA, CARAMEL, IVORY, WHITE, GOLD = (74, 58, 48), (139, 99, 62), (251, 247, 242), (255, 255, 255), (179, 149, 96)
TV_SCREEN = (754, 330, 2376, 1240)          # inner screen of the TV in this listing's photo 1 (measured 2026-12-22)


def F(name, px, weight=None):
    f = ImageFont.truetype(os.path.join(FD, name), px)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:  # noqa: BLE001 - static font
            pass
    return f


def script(px): return F('GreatVibes-Regular.ttf', px)
def serif(px): return F('PlayfairDisplay.ttf', px)
def italic(px): return F('PlayfairDisplay-Italic.ttf', px)
def caps(px, w='SemiBold'): return F('Montserrat.ttf', px, w)


def tracked_w(d, s, f, tr):
    return sum(d.textlength(c, font=f) for c in s) + tr * max(0, len(s) - 1)


def tracked(d, cx, y, s, f, fill, tr=6):
    x = cx - tracked_w(d, s, f, tr) / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + tr


def centre(d, cx, y, s, f, fill):
    d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def shadow(canvas, box, radius=24, blur=26, alpha=80, off=(0, 14)):
    sh = Image.new('L', canvas.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle([x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]], radius, fill=alpha)
    canvas.paste((60, 48, 40), (0, 0), sh.filter(ImageFilter.GaussianBlur(blur)))


def rounded_paste(canvas, im, xy, radius):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius, fill=255)
    canvas.paste(im, xy, m)


def fit_cover(im, size):
    tw, th = size
    s = max(tw / im.width, th / im.height)
    im = im.resize((max(tw, round(im.width * s)), max(th, round(im.height * s))), Image.LANCZOS)
    l, t = (im.width - tw) // 2, (im.height - th) // 2
    return im.crop((l, t, l + tw, t + th))


def screen(canvas, frame, box, bezel=14, radius=20):
    """A flat display panel: dark bezel, the real frame inside, soft shadow."""
    x0, y0, x1, y1 = box
    shadow(canvas, (x0, y0, x1, y1), radius=radius + bezel)
    panel = Image.new('RGB', (x1 - x0, y1 - y0), (28, 28, 30))
    rounded_paste(canvas, panel, (x0, y0), radius + 4)
    inner = (x1 - x0 - 2 * bezel, y1 - y0 - 2 * bezel)
    rounded_paste(canvas, fit_cover(frame, inner), (x0 + bezel, y0 + bezel), radius)


def thumb(canvas, frame, box, border=10):
    x0, y0, x1, y1 = box
    shadow(canvas, (x0 - border, y0 - border, x1 + border, y1 + border), radius=10, blur=18, alpha=70, off=(0, 10))
    ImageDraw.Draw(canvas).rectangle([x0 - border, y0 - border, x1 + border, y1 + border], fill=WHITE)
    canvas.paste(fit_cover(frame, (x1 - x0, y1 - y0)), (x0, y0))


def pill(d, cx, cy, s, f, tr=5, fill=COCOA, bg=(255, 252, 247), padx=46, h=None):
    w = tracked_w(d, s, f, tr)
    bb = f.getbbox('HG')
    th = bb[3] - bb[1]
    h = h or th + 44
    d.rounded_rectangle([cx - w / 2 - padx, cy - h / 2, cx + w / 2 + padx, cy + h / 2], h // 2, fill=bg)
    tracked(d, cx, cy - th / 2 - bb[1], s, f, fill, tr)


def gold_rule(d, cx, y, half=170):
    d.line([(cx - half, y), (cx - 16, y)], fill=GOLD, width=4)
    d.line([(cx + 16, y), (cx + half, y)], fill=GOLD, width=4)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=GOLD)


def themes_info():
    reg = json.load(open(os.path.join(SL, 'themes', 'themes.json'), encoding='utf-8'))['themes']
    out = {}
    for k, t in reg.items():
        st = json.load(open(os.path.join(SL, t['style']), encoding='utf-8'))
        d = os.path.join(SL, t['bgs'])
        n = 0
        while os.path.isfile(os.path.join(d, '%02d.jpg' % n)):
            n += 1
        out[k] = {'label': t['label'].split(' (')[0], 'script': tuple(st['script']),   # 'Memorial', not '... (Garden of Memories)' 'script_dark': tuple(st['script_dark']),
                  'ink': tuple(st['ink']), 'bgs': d, 'count': n}
    return out


def to_size(im):
    """scene (4:3) -> exactly 3000x2250"""
    return fit_cover(im.convert('RGB'), (OUT_W, OUT_H))


def bottom_pill(img, line1, line2):
    d = ImageDraw.Draw(img)
    f1, f2 = caps(58, 'SemiBold'), caps(38, 'Medium')
    w = max(tracked_w(d, line1, f1, 7), tracked_w(d, line2, f2, 5)) + 120
    x0, y0 = (OUT_W - w) / 2, OUT_H - 270
    sh = Image.new('L', img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 12, x0 + w, y0 + 210 + 12], 50, fill=90)
    img.paste((60, 48, 40), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 210], 50, fill=(255, 252, 247))
    tracked(d, OUT_W / 2, y0 + 38, line1, f1, COCOA, 7)
    tracked(d, OUT_W / 2, y0 + 128, line2, f2, CARAMEL, 5)


def cover(plan, T, order):
    W, H, g = 1920, 1080, 8
    tw, th = (W - 2 * g) // 3, (H - g) // 2
    grid = Image.new('RGB', (W, H), (16, 16, 18))
    gd = ImageDraw.Draw(grid)
    lf = caps(30, 'SemiBold')
    for i, k in enumerate(order):
        fr = fit_cover(Image.open(plan['frames'][k]['title']).convert('RGB'), (tw, th))
        gx, gy = (i % 3) * (tw + g), (i // 3) * (th + g)
        grid.paste(fr, (gx, gy))
        lab = T[k]['label'].upper()
        w = tracked_w(gd, lab, lf, 4)
        gd.rounded_rectangle([gx + tw / 2 - w / 2 - 24, gy + th - 66, gx + tw / 2 + w / 2 + 24, gy + th - 18], 24,
                             fill=(255, 252, 247))
        tracked(gd, gx + tw / 2, gy + th - 58, lab, lf, COCOA, 4)
    img, _ = SC.composite(plan['scenes']['cover'], [grid])
    img = to_size(img)
    d = ImageDraw.Draw(img)
    f = serif(86)
    t = 'Custom Slideshow Video  ·  Pick Your Theme'
    w = d.textlength(t, font=f) + 140
    d.rounded_rectangle([(OUT_W - w) / 2, 34, (OUT_W + w) / 2, 194], 80, fill=(255, 253, 249))
    centre(d, OUT_W / 2, 58, t, f, COCOA)
    bottom_pill(img, '6 THEMES  ·  UP TO 60 PHOTOS', 'MUSIC INCLUDED  ·  YOUR OWN WORDS  ·  READY IN 48 HOURS')
    alt = ('A TV on a pale green wall in a sunny room shows six sample slideshow title cards in a grid, one per theme: '
           'Memorial, Wedding, Quinceañera, Sweet 16, Engagement and Graduation, each a light flower garden with a name in '
           'script. Banner: Custom Slideshow Video, Pick Your Theme. Caption: 6 themes, up to 60 photos, music included, your '
           'own words, ready in 48 hours. Room setting made with help from AI image tools.')
    return img, alt


SETTING = {'memorial': 'a calm garden room with a limestone wall, white lilies, hydrangeas and lit candles',
           'wedding': 'a sunlit glass orangery set for a wedding, with a white tiered cake, champagne and candles',
           'quinceanera': 'a sunlit hacienda courtyard with fuchsia bougainvillea, a pink cake with a tiara and a Talavera vase',
           'sweet16': 'a blush birthday room with a pink, ivory and gold balloon garland, a pink cake, peonies and gift boxes',
           'engagement': 'a sunlit garden conservatory with an open ring box, champagne flutes, roses and candles',
           'graduation': 'a sunny garden room with a stone wall, a graduation cap, books, flowers and candles'}


def theme_image(plan, T, k, fr, scene_bg=None):
    t = T[k]
    if k == 'graduation':           # TV + laptop + tablet + phone, left to right: laptop, TV, tablet, phone
        frames = [fr['photo'], fr['title'], fr['card'], fr['closing']]
    else:
        frames = [fr['title']]
    img, _ = SC.composite(plan['scenes'][k], frames)
    img = to_size(img)
    bottom_pill(img, '%s THEME' % t['label'].upper(),
                '%d GARDEN SCENES  ·  YOUR PHOTOS  ·  YOUR WORDS  ·  MUSIC' % t['count'])
    extra = (' Laptop, tablet and phone show a photo, a text card and the closing card.' if k == 'graduation' else '')
    alt = ('%s theme of our custom slideshow video: a TV in %s plays the sample\'s opening title card, a name in script over '
           'a light flower garden from our %s pack.%s Caption: %s theme, %d garden scenes, your photos, your words, '
           'music. Sample names and photos are placeholders; the setting was made with help from AI image tools.'
           % (t['label'], SETTING[k], t['label'], extra, t['label'], t['count']))
    return img, alt


def how_it_works(plan, T, order):
    c = Image.new('RGB', (OUT_W, OUT_H), IVORY)
    d = ImageDraw.Draw(c)
    centre(d, OUT_W / 2, 70, 'How It Works', serif(150), COCOA)
    gold_rule(d, OUT_W / 2, 300)
    steps = [('1', 'Pick your theme', ['Choose Memorial, Wedding, Quinceañera,', 'Sweet 16, Engagement or Graduation,',
                                        'then add the names and dates.']),
             ('2', 'Send photos and words', ['After checkout we send a private upload', 'link: up to 60 photos, plus any words',
                                              'you would like shown.']),
             ('3', 'We build your video', ['Your photos whole and never cropped,', 'among that theme\'s garden scenes,',
                                            'with music added for you.']),
             ('4', 'Receive your HD video', ['A 1920 x 1080 MP4, 5 minutes or longer,', 'within 48 hours of receiving',
                                              'everything.'])]
    for i, (n, head, lines) in enumerate(steps):
        x, y = 170 + (i % 2) * 1360, 390 + (i // 2) * 650
        box = (x, y, x + 1300, y + 590)
        shadow(c, box, radius=30, blur=24, alpha=55)
        d.rounded_rectangle(box, 30, fill=WHITE)
        d.ellipse([x + 60, y + 60, x + 200, y + 200], fill=CARAMEL)
        centre(d, x + 130, y + 74, n, serif(92), WHITE)
        d.text((x + 240, y + 80), head, font=serif(74), fill=COCOA)
        for j, ln in enumerate(lines):
            d.text((x + 80, y + 270 + j * 84), ln, font=italic(56), fill=(96, 82, 72))
    tw, gap = 420, 36
    x = (OUT_W - (6 * tw + 5 * gap)) // 2
    for i, k in enumerate(order):
        thumb(c, Image.open(plan['frames'][k]['title']).convert('RGB'), (x + i * (tw + gap), 1720, x + i * (tw + gap) + tw, 1720 + 236), border=6)
        pill(d, x + i * (tw + gap) + tw / 2, 2030, T[k]['label'].upper(), caps(30), 4, h=60)
    tracked(d, OUT_W / 2, 2135, 'YOUR WORDS ARE USED EXACTLY AS YOU WRITE THEM', caps(42), CARAMEL, 6)
    alt = ('How it works, in four steps on cream cards: 1, pick your theme, Memorial, Wedding, Quinceañera, Sweet 16, '
           'Engagement or Graduation, and add names and dates; 2, send photos and words through a private upload link, '
           'up to 60 photos; 3, we build your video with your photos whole among that theme\'s garden scenes, with music; '
           '4, receive a 1920 x 1080 MP4 of 5 minutes or longer within 48 hours. Below, the six theme title cards. Your '
           'words are used exactly as you write them.')
    return c, alt


def included(plan, T, order):
    c = Image.new('RGB', (OUT_W, OUT_H), IVORY)
    d = ImageDraw.Draw(c)
    centre(d, OUT_W / 2, 70, "What's Included", serif(150), COCOA)
    gold_rule(d, OUT_W / 2, 300)
    n_min, n_max = min(T[k]['count'] for k in order), max(T[k]['count'] for k in order)
    items = ['Your choice of 6 themes', 'Up to 60 photos, whole and never cropped', 'Soft-edge or framed photo style',
             'Your own words, shown exactly as written', 'A title card with the names and dates',
             '%d to %d garden scenes per theme' % (n_min, n_max), 'Music included, fitted to your video',
             'HD 1920 x 1080 MP4, 5 minutes or longer', 'Ready within 48 hours of receiving everything']
    for i, s in enumerate(items):
        y = 420 + i * 178
        d.polygon([(220, y + 40), (238, y + 22), (256, y + 40), (238, y + 58)], fill=GOLD)
        d.text((300, y), s, font=serif(66), fill=COCOA)
    a, b = plan['frames'][order[1]]['photo'], plan['frames'][order[0]]['card']
    screen(c, Image.open(b).convert('RGB'), (1840, 560, 2860, 1134), bezel=10, radius=14)
    screen(c, Image.open(a).convert('RGB'), (1760, 1220, 2780, 1794), bezel=10, radius=14)
    alt = ('What\'s included: your choice of 6 themes; up to 60 photos, whole and never cropped; soft-edge or framed '
           'photo style; your own words shown exactly as written; a title card with names and dates; %d to %d garden '
           'scenes per theme; music included, fitted to your video; HD 1920 x 1080 MP4, 5 minutes or longer; ready '
           'within 48 hours. Two sample frames on screens: a text card and a photo scene.' % (n_min, n_max))
    return c, alt


PAGE = (1700, 2200)                          # Letter at 200 dpi, the shop's download PDF size (BRAND.md)


def instructions_pdf(plan, T, order, out_path):
    """The instant download: a 4-page instruction sheet (the shop standard is a PDF, < 20 MB)."""
    import io
    import litedesignz_pack as P
    pw, ph = PAGE

    def jpg(c):
        b = io.BytesIO(); c.save(b, 'JPEG', quality=86, optimize=True); return b.getvalue()

    def page(title, lines, top_thumbs=False):
        c = Image.new('RGB', PAGE, IVORY); d = ImageDraw.Draw(c)
        tracked(d, pw / 2, 120, 'LITEDESIGNZ', caps(38), CARAMEL, 12)
        centre(d, pw / 2, 190, title, serif(92), COCOA)
        gold_rule(d, pw / 2, 345, 150)
        y = 420
        if top_thumbs:
            tw, th, gap = 470, 264, 30
            x0 = (pw - 3 * tw - 2 * gap) // 2
            for i, k in enumerate(order):
                x, yy = x0 + (i % 3) * (tw + gap), y + (i // 3) * (th + 90)
                thumb(c, Image.open(plan['frames'][k]['title']).convert('RGB'), (x, yy, x + tw, yy + th), border=6)
                tracked(d, x + tw / 2, yy + th + 22, T[k]['label'].upper(), caps(30), COCOA, 4)
            y += 2 * (th + 90) + 40
        for ln in lines:
            if ln == '':
                y += 40; continue
            head = ln.startswith('## ')
            f = serif(58) if head else italic(46)
            txt = ln[3:] if head else ln
            words, cur = txt.split(' '), ''
            for w in words:
                cand = (cur + ' ' + w).strip()
                if d.textlength(cand, font=f) > pw - 320:
                    d.text((160, y), cur, font=f, fill=COCOA if head else (90, 76, 66)); y += int(f.size * 1.45); cur = w
                else:
                    cur = cand
            d.text((160, y), cur, font=f, fill=COCOA if head else (90, 76, 66)); y += int(f.size * 1.45) + (14 if head else 0)
        return (jpg(c), PAGE, [])

    pages = [
        page('Your Slideshow Video', ['## Thank you for your order', 'We turn your photos and your own words into a gentle,',
                                      'high definition slideshow video in the theme you chose.', '',
                                      'Three steps: check your theme and names, send your photos',
                                      'and words, then receive your finished MP4.'], top_thumbs=True),
        page('Step 1: Your Theme', ['## The theme you chose at checkout', 'Memorial, Wedding, Quinceañera, Sweet 16, Engagement',
                                    'or Graduation. Each theme uses its own collection of light',
                                    'garden scenes, about 57 to 59 of them.', '',
                                    '## Names and dates', 'The names and dates you typed at checkout go on the opening',
                                    'title card exactly as written. To change them, or to change',
                                    'the theme, message us before you upload.']),
        page('Step 2: Photos and Words', ['## Photos', 'After checkout we send you a private Google Drive or Dropbox',
                                          'upload link. Send up to 60 photos, phone photos are fine.',
                                          'Every photo is shown whole and never cropped.', '',
                                          '## Your words', 'Opening words, a story, a caption for a photo (tell us which',
                                          'photo), a closing message. We copy them exactly as written',
                                          'and never place text over a photo.', '',
                                          '## Photo style', 'Soft edges blended into the garden, or crisp framed edges.',
                                          'Tell us if you would like framed; soft edges is our default.']),
        page('Step 3: Your Video', ['## What you receive', 'A high definition 1920 x 1080 MP4, 5 minutes or longer, with',
                                    'gentle music fitted to its length, within 48 hours after we',
                                    'receive everything. Play it on a TV, computer, tablet or phone.', '',
                                    '## Kept private', 'Your photos are deleted once your video is delivered.', '',
                                    '## About our images', 'The garden scenes were made with help from AI image tools and',
                                    'chosen and checked by LiteDesignz.', '',
                                    '## Questions', 'Message us on Etsy any time. LiteDesignz']),
    ]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if os.path.exists(out_path):
        sys.exit('REFUSED: %s exists (never overwritten)' % out_path)
    n = P._pdf(pages, out_path)
    print('wrote', out_path, n // 1024, 'KB')
    return n


def main():
    plan = json.load(open(sys.argv[1], encoding='utf-8'))
    out = plan['out_dir']
    os.makedirs(out, exist_ok=True)
    T = themes_info()
    order = ['memorial', 'wedding', 'quinceanera', 'sweet16', 'engagement', 'graduation']
    plan['frames'] = {t['key']: t for t in plan['themes']}
    jobs = [('01-cover-pick-your-theme.jpg', lambda: cover(plan, T, order))]
    for i, k in enumerate(order):
        jobs.append(('%02d-theme-%s.jpg' % (i + 2, k),
                     (lambda kk=k: theme_image(plan, T, kk, plan['frames'][kk], plan['frames'][kk].get('scene_bg', '10.jpg')))))
    jobs += [('08-how-it-works.jpg', lambda: how_it_works(plan, T, order)),
             ('09-whats-included.jpg', lambda: included(plan, T, order))]
    alts = {}
    for name, fn in jobs:
        p = os.path.join(out, name)
        if os.path.exists(p):
            sys.exit('REFUSED: %s exists (never overwritten)' % p)
        im, alt = fn()
        assert im.size == (OUT_W, OUT_H)
        im.convert('RGB').save(p, 'JPEG', quality=90, optimize=True, progressive=True)
        assert len(alt) <= 500, (name, len(alt))
        alts[name] = alt
        print('wrote', p, os.path.getsize(p) // 1024, 'KB')
    json.dump(alts, open(os.path.join(out, 'alt.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    instructions_pdf(plan, T, order, os.path.join(out, 'download', 'LiteDesignz-Custom-Slideshow-Video-Instructions.pdf'))


if __name__ == '__main__':
    main()
