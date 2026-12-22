#!/usr/bin/env python3
"""gom_order.py - one customer slideshow order, any theme, in three short commands (v8 themes, 2026-12-22).

A thin wrapper over the approved tools (gom_music_fit.py, gom_build.py, workshop/gom-slideshow/verify_gom.py). It adds no
new video logic; it only reads ORDER_DIR/order.json and calls them the approved way, so a StarNet agent (DESIGNER) can
take an order alone with few, cheap steps.

  python3 -I gom_order.py init ORDER_DIR --theme wedding --name "Emma & James" [--dates "June 14, 2027"]
                               [--title-style minimal|hero|whole-soft|whole-print|plain] [--portrait photos/x.jpg]
                               [--portrait-crop x0,y0,x1] [--style soft-edge|original] [--order-id ID]
  python3 -I gom_order.py proof ORDER_DIR      # song fitted + 8 s title proof + proof frame + the exact on-screen text
  python3 -I gom_order.py render ORDER_DIR --owner-approved [--size WxH]   # full video + independent check + summary

ORDER_DIR (usually slideshow/orders/<order-id>/): photos/ (the photos to use), raw/ (customer originals, untouched),
text.txt (optional: the customer's own words, @opening/@story/@closing/@caption lines), order.json (made by init).
Outputs go to ORDER_DIR/out/; nothing is ever overwritten (a new number is used instead).

Rules kept from the skill: theme from the order's Theme choice (blank = memorial); soft-edge unless the customer chose
"Framed" (= original); title style whole-soft with a clear portrait, else minimal; the song is always
gom-music-nostalgic-long fitted to the video; the owner says yes to the proof frame + text before `render`
(`--owner-approved` is required); nothing is sent to Etsy or the customer by this tool.
Exit codes: 0 ok, 2 bad order/arguments, 3 a tool refused or the check failed (see the printed reason).
"""
import argparse, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)                                   # .../workspaces/webdesigner
VERIFY = os.path.join(WS, 'workshop', 'gom-slideshow', 'verify_gom.py')
TITLE_STYLES = ('minimal', 'hero', 'whole-soft', 'whole-print', 'plain')
PY = sys.executable or 'python3'


def die(code, msg):
    print('REFUSED: ' + msg, file=sys.stderr)
    sys.exit(code)


def themes():
    return json.load(open(os.path.join(HERE, 'themes', 'themes.json'), encoding='utf-8'))['themes']


def bgs_dir(theme):
    return os.path.join(HERE, themes()[theme]['bgs'])


def next_free(path):
    base, ext = os.path.splitext(path)
    if not os.path.exists(path):
        return path
    k = 2
    while os.path.exists('%s-%d%s' % (base, k, ext)):
        k += 1
    return '%s-%d%s' % (base, k, ext)


def run(cmd, log=None):
    print('$ ' + ' '.join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or '') + (r.stderr or '')
    if log:
        open(log, 'a').write('$ %s\n%s\n' % (' '.join(cmd), out))
    return r.returncode, out


def load_order(d):
    p = os.path.join(d, 'order.json')
    if not os.path.isfile(p):
        die(2, 'no order.json in %s (run: gom_order.py init %s --theme ... --name ...)' % (d, d))
    o = json.load(open(p, encoding='utf-8'))
    th = themes()
    o['theme'] = (o.get('theme') or 'memorial').strip().lower().replace('ñ', 'n').replace(' ', '')
    if o['theme'] not in th:
        die(2, 'unknown theme %r (themes: %s)' % (o['theme'], ', '.join(th)))
    o.setdefault('style', 'soft-edge')
    if o['style'] not in ('soft-edge', 'original'):
        die(2, 'style must be soft-edge or original (the customer\'s "Framed" = original)')
    ts = o.get('title_style') or None
    if ts and ts not in TITLE_STYLES:
        die(2, 'title_style must be one of ' + ', '.join(TITLE_STYLES))
    if o.get('portrait'):
        pp = o['portrait'] if os.path.isabs(o['portrait']) else os.path.join(d, o['portrait'])
        if not os.path.isfile(pp):
            die(2, 'portrait not found: %s' % pp)
        o['_portrait'] = pp
    if ts in ('hero', 'whole-soft', 'whole-print') and not o.get('_portrait'):
        die(2, 'title style %s needs a portrait (one of the order\'s own photos)' % ts)
    if (ts or 'minimal') != 'plain' and not o.get('name'):
        die(2, 'a title card needs the name (order.json "name")')
    if not os.path.isdir(os.path.join(d, 'photos')):
        die(2, 'no photos/ folder in %s' % d)
    o['_text'] = os.path.join(d, 'text.txt') if os.path.isfile(os.path.join(d, 'text.txt')) else None
    if o['_text']:
        normalize_text(o['_text'])
    return o


MARKER_SAME_LINE = re.compile(r'^(\s*)@(opening|story|closing)[ \t]*[:\-]?[ \t]+(\S.*)$')


def normalize_text(path):
    """An easy slip (seen in a real agent run, 2026-12-22): '@opening Two hearts...' on ONE line. gom_build reads a
    marker only when it is alone on its line, so the marker would show on screen. Put the marker on its own line and the
    words on the next (the words themselves are never changed); the original is kept as text.txt.orig."""
    raw = open(path, encoding='utf-8').read()
    lines, fixed = raw.split('\n'), 0
    out = []
    for ln in lines:
        m = MARKER_SAME_LINE.match(ln)
        if m:
            out += ['@' + m.group(2), m.group(3)]
            fixed += 1
        else:
            out.append(ln)
    if fixed:
        keep = path + '.orig'
        if not os.path.exists(keep):
            shutil.copyfile(path, keep)
        open(path, 'w', encoding='utf-8').write('\n'.join(out))
        print('NOTE: text.txt had %d marker line(s) with words on the same line; put each marker on its own line '
              '(words unchanged; original kept as text.txt.orig)' % fixed)
    return fixed


def build_args(o, d):
    a = ['--theme', o['theme'], '--style', o['style']]
    if o.get('name'):
        a += ['--name', o['name']]
    if o.get('dates'):
        a += ['--dates', o['dates']]
    if o.get('title_style'):
        a += ['--title-style', o['title_style']]
    if o.get('_portrait'):
        a += ['--portrait', o['_portrait']]
    if o.get('portrait_crop'):
        a += ['--portrait-crop', o['portrait_crop']]
    if o.get('_text'):
        a += ['--text', o['_text']]
    return a


def cmd_init(a):
    d = a.order_dir
    os.makedirs(os.path.join(d, 'photos'), exist_ok=True)
    p = os.path.join(d, 'order.json')
    if os.path.exists(p):
        die(2, '%s exists (never overwritten; edit it instead)' % p)
    o = {'order_id': a.order_id or os.path.basename(os.path.abspath(d)), 'theme': a.theme, 'name': a.name,
         'dates': a.dates, 'title_style': a.title_style, 'portrait': a.portrait, 'portrait_crop': a.portrait_crop,
         'style': a.style, 'made': time.strftime('%Y-%m-%d %H:%M %Z'),
         'note': 'name/dates exactly as the customer wrote them; theme from the Etsy Theme choice (blank = memorial)'}
    json.dump(o, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    load_order(d)                                            # validate now (photos may still be added afterwards)
    print('order.json written: %s' % p)


def onscreen_text(o, d):
    """The exact words the video will show (for the owner's yes): name, dates, cards, captions."""
    sys.path.insert(0, HERE)
    import importlib
    gb = importlib.import_module('gom_build')
    gb.set_theme(o['theme'])
    lines = ['Theme: %s (%s)' % (o['theme'], themes()[o['theme']]['label']),
             'Name: %s' % (o.get('name') or '-'), 'Dates/line under the name: %s' % (o.get('dates') or '-')]
    if o.get('_text'):
        sec, caps = gb.parse_text(o['_text'])
        for k, c in enumerate(gb.make_cards(sec)):
            lines.append('Card %d (%s, %.1f s): %s' % (k + 1, c['section'], c['seconds'], c['text']))
        for f, t in caps.items():
            lines.append('Caption under %s: %s' % (f, t))
    else:
        lines.append('No text cards (no text.txt).')
    return lines


def cmd_proof(a):
    d = a.order_dir
    o = load_order(d)
    out = os.path.join(d, 'out')
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, 'gom_order.log')
    song = os.path.join(d, 'song.mp3')
    if not os.path.isfile(song):
        cmd = [PY, '-I', os.path.join(HERE, 'gom_music_fit.py'), song, '--order', os.path.join(d, 'photos'),
               '--theme', o['theme']] + (['--text', o['_text']] if o.get('_text') else [])
        rc, txt = run(cmd, log)
        print(txt.strip())
        if rc != 0:
            die(3, 'gom_music_fit.py exit %d (5 = video longer than 7:59.5: ask the owner)' % rc)
    proof = next_free(os.path.join(out, 'title-proof.mp4'))
    rc, txt = run([PY, '-I', os.path.join(HERE, 'gom_build.py'), os.path.join(d, 'photos'), proof]
                  + build_args(o, d) + ['--intro-only'], log)
    if rc != 0:
        print(txt.strip())
        die(3, 'gom_build.py (proof) exit %d' % rc)
    png = os.path.splitext(proof)[0] + '.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '5.5', '-i', proof, '-frames:v', '1', png], check=True)
    text = onscreen_text(o, d)
    info = {'order': o.get('order_id'), 'theme': o['theme'], 'proof_video': proof, 'proof_frame': png,
            'song': song, 'onscreen_text': text, 'made': time.strftime('%Y-%m-%d %H:%M %Z')}
    json.dump(info, open(os.path.join(out, 'proof.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('\nPROOF READY - show the owner this frame and this text, letter for letter, and wait for a yes:')
    print('  frame: %s' % png)
    for ln in text:
        print('  ' + ln)
    print('Then: python3 -I %s render %s --owner-approved' % (os.path.abspath(__file__), d))


def cmd_render(a):
    d = a.order_dir
    if not a.owner_approved:
        die(2, 'render needs --owner-approved (the owner said yes to the proof frame and the text)')
    o = load_order(d)
    out = os.path.join(d, 'out')
    if not os.path.isfile(os.path.join(out, 'proof.json')):
        die(2, 'make the proof first (gom_order.py proof %s) and get the owner\'s yes' % d)
    song = os.path.join(d, 'song.mp3')
    if not os.path.isfile(song):
        die(2, 'song.mp3 missing (run proof again)')
    log = os.path.join(out, 'gom_order.log')
    oid = re.sub(r'[^A-Za-z0-9._-]+', '-', str(o.get('order_id') or os.path.basename(os.path.abspath(d))))
    video = next_free(os.path.join(out, '%s-%s.mp4' % (oid, o['theme'])))
    t0 = time.time()
    cmd = [PY, '-I', os.path.join(HERE, 'gom_build.py'), os.path.join(d, 'photos'), video, '--music', song] \
        + build_args(o, d) + (['--size', a.size] if a.size else [])
    rc, txt = run(cmd, log)
    if rc != 0:
        print(txt.strip()[-2000:])
        die(3, 'gom_build.py exit %d' % rc)
    rep = os.path.splitext(video)[0] + '.report.json'
    ver = os.path.splitext(video)[0] + '.verify.json'
    vcmd = [PY, '-I', VERIFY, video, rep, os.path.join(d, 'photos'), bgs_dir(o['theme']), ver] \
        + ([o['_text']] if o.get('_text') else []) + ['--style', o['style']]
    rc, vtxt = run(vcmd, log)
    try:
        summ = json.load(open(ver, encoding='utf-8'))['summary']       # verify_gom writes its summary into OUT_JSON
    except (OSError, ValueError, KeyError):
        summ = {'pass': False, 'note': 'verify_gom wrote no summary (exit %d): %s' % (rc, vtxt.strip()[-500:])}
    r = json.load(open(rep, encoding='utf-8'))
    res = {'order': o.get('order_id'), 'theme': o['theme'], 'video': video, 'report': rep, 'verify': ver,
           'length': r['lengths']['measured_mmss'], 'photos': r['counts']['photos'],
           'backgrounds_used': '%d of %d' % (r['counts']['backgrounds_used'], r['counts'].get('background_count', 57)),
           'style': o['style'], 'title_style': (o.get('title_style') or 'default'), 'text_cards': r['counts']['text_cards'],
           'small_photos_flagged': r['counts']['small_photos_flagged'], 'verify_pass': bool(summ.get('pass')),
           'verify_summary': summ, 'render_minutes': round((time.time() - t0) / 60, 1)}
    json.dump(res, open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    md = ['# Slideshow order %s (%s)' % (res['order'], o['theme']), '',
          '- Video: `%s` (%s)' % (video, res['length']), '- Photos: %d, backgrounds %s, text cards %d'
          % (res['photos'], res['backgrounds_used'], res['text_cards']),
          '- Style: %s, title: %s' % (res['style'], res['title_style']),
          '- Independent check (verify_gom): %s' % ('PASS' if res['verify_pass'] else 'FAIL - do not deliver'),
          '- Small photos flagged: %d' % res['small_photos_flagged'], '',
          'Next: pull 3+ frames and look; register the video + report in Central Outbox and DELIVERABLES; the owner '
          'sends it to the customer (nothing here contacts Etsy).']
    open(os.path.join(out, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    if not res['verify_pass']:
        sys.exit(3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('init'); i.add_argument('order_dir'); i.add_argument('--theme', default='memorial')
    i.add_argument('--name', default=''); i.add_argument('--dates', default='')
    i.add_argument('--title-style', choices=TITLE_STYLES, default=None); i.add_argument('--portrait')
    i.add_argument('--portrait-crop'); i.add_argument('--style', choices=('soft-edge', 'original'), default='soft-edge')
    i.add_argument('--order-id')
    p = sub.add_parser('proof'); p.add_argument('order_dir')
    r = sub.add_parser('render'); r.add_argument('order_dir'); r.add_argument('--owner-approved', action='store_true')
    r.add_argument('--size', help='test renders only, e.g. 640x360 (customer videos use the default 1920x1080)')
    a = ap.parse_args()
    {'init': cmd_init, 'proof': cmd_proof, 'render': cmd_render}[a.cmd](a)


if __name__ == '__main__':
    main()
