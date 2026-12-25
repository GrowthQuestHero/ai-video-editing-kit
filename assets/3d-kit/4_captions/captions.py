"""Centre captions: 1 to 3 words at a time, Inter Black, white with a black outline, key words in yellow, a small pop-in.
Plus the red hook box from the very first frame. Writes one .ass file. Every word of the script is shown, in order, spelled as in the script."""
import re, sys
from pathlib import Path
YEL, WHT = '&H00D4FF&', '&HFFFFFF&'
Y, SIZE, WIDTH = 960, 154, 900                    # centre line, biggest letters, widest row
WEAK = set('a an the of in on at to by up and or but so if as is are was were be it its his her their our your my this that these those he she we you they i with from for into than then when while not no can will just only very'.split())
clean = lambda w: re.sub(r"[^\w'%$€£₹+-]", '', w.lower().replace('’', "'"))
strip = lambda x: x.replace('*', '')
ts = lambda t: '%d:%02d:%05.2f' % (int(t // 3600), int(t // 60) % 60, t % 60)


def width(s): return sum(.33 if c in "ilI.,!'’|:;" else .92 if c in 'MWmw%' else .30 if c == ' ' else .66 for c in s.upper())     # in letter heights, Inter Black


def yellow_set(words, key):
    """indexes of the yellow words. key = ["tiny hole", "full", ...]; a phrase is coloured everywhere it is said"""
    W = [clean(w['w']) for w in words]; out = set()
    for k in key or []:
        q = [clean(x) for x in k.split()]
        hit = [i for i in range(len(W) - len(q) + 1) if W[i:i + len(q)] == q]
        if not hit: sys.exit(f'yellow word "{k}" is not in the script')
        for i in hit: out.update(range(i, i + len(q)))
    return out


def groups(words, yel):
    """cut each sentence into captions: 2 or 3 words, break at commas, never leave a small word hanging at the end"""
    out = []; i = 0
    while i < len(words):
        j = i
        while j < len(words) and words[j]['line'] == words[i]['line']: j += 1
        n = j - i; W = words[i:j]; best = [(1e9, None)] * (n + 1); best[0] = (0, None)
        for a in range(n):
            for k in (1, 2, 3, 4):
                b = a + k
                if b > n: break
                g = W[a:b]; txt = ' '.join(x['w'] for x in g); end = W[b]['a'] if b < n else g[-1]['b'] + .12; dur = end - g[0]['a']; c = {1: .9, 2: 0, 3: .15, 4: 2.2}[k]
                if k == 1 and (i + a in yel or len(txt) >= 7 or n == 1): c -= .8
                if any(re.search(r'[,;:.!?।—-]$', x['w']) for x in g[:-1]): c += 2.5
                if b < n and clean(g[-1]['w']) in WEAK and not re.search(r'[,;:.!?]$', g[-1]['w']): c += 1.1
                if b < n and re.search(r'[,;:]$', g[-1]['w']): c -= .5
                if b < n and i + b - 1 in yel and i + b in yel: c += 1.6                     # keep a yellow phrase together
                c += max(0, .34 - dur) * 9 + max(0, dur - 1.25) * 1.5
                if len(txt) > 20: c += (len(txt) - 20) * .4
                if best[a][0] + c < best[b][0]: best[b] = (best[a][0] + c, a)
        cut, b = [], n
        while b: a = best[b][1]; cut.append((i + a, i + b)); b = a
        out += cut[::-1]; i = j
    return out


def rows(txts, yel):
    """one row if it fits large, else the most even two rows"""
    size = lambda R: min(SIZE * (1.12 if len(R) == 1 and len(R[0]) <= 6 else 1), min(WIDTH / width(r) for r in R))
    one = [' '.join(txts)]; best = (size(one), [list(range(len(txts)))])
    for k in range(1, len(txts)):
        R = [' '.join(txts[:k]), ' '.join(txts[k:])]; s = size(R)
        if s > best[0] * 1.18: best = (s, [list(range(k)), list(range(k, len(txts)))])
    s, R = best; line = []
    for r in R: line.append(' '.join(('{\\1c%s}' % (YEL if i in yel else WHT)) + txts[i] for i in r))
    return int(s), '\\N'.join(line)


def rr(w, h, r):
    k = r * .45; return f'm {r} 0 l {w-r} 0 b {w-k:.0f} 0 {w} {k:.0f} {w} {r} l {w} {h-r} b {w} {h-k:.0f} {w-k:.0f} {h} {w-r} {h} l {r} {h} b {k:.0f} {h} 0 {h-k:.0f} 0 {h-r} l 0 {r} b 0 {k:.0f} {k:.0f} 0 {r} 0'


HEAD = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,-1,0,1,11,5,5,40,40,40,1
Style: Hook,Inter Black,126,&H00FFFFFF,&H00FFFFFF,&H00100A3C,&H00000000,0,0,0,0,100,100,-1,0,1,5,0,5,40,40,40,1
Style: Box,Inter Black,20,&H001C14E2,&H00FFFFFF,&H00FFFFFF,&H70000000,0,0,0,0,100,100,0,0,1,9,6,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''


def write(path, tl, key=(), hook=None, hook_at=None, y=Y):
    """hook = "HOW DOES|IT *KNOW?*". hook_at = where the box sits per shot, [[x, y, size %], ...]; it stays for as many shots as there are entries (default: the first 2 shots, centred)"""
    W = tl['words']; yel = yellow_set(W, key); G = groups(W, yel); ev = []; said = []; cuts = [t for t, _ in tl['shots']] + [tl['end']]
    at = hook_at or [[540, 318, 100], [540, 318, 100]]; at = at[:len(cuts) - 1]; hook_end = cuts[len(at)] if hook else 0
    for n, (a, b) in enumerate(G):
        g = W[a:b]; t0 = g[0]['a']; nx = G[n + 1][0] if n + 1 < len(G) else None; t1 = g[-1]['b'] + .14
        if nx is not None: gap = W[nx]['a'] - t1; t1 = W[nx]['a'] if gap < .30 else t1
        else: t1 = tl['end']
        txts = [x['w'].upper() for x in g]; said += [x['w'] for x in g]; fs, line = rows(txts, {i - a for i in yel if a <= i < b})
        yy = min(y, 828) if t0 < hook_end - .05 else y; pop = '' if n == 0 and t0 < .1 else '\\fscx72\\fscy72\\t(0,70,\\fscx107\\fscy107)\\t(70,130,\\fscx100\\fscy100)'
        for c in tl['clicks']:
            if t0 + .12 < c < t1: k = int((c - t0) * 1000); pop += f'\\t({k},{k+40},\\fscx124\\fscy124)\\t({k+40},{k+150},\\fscx100\\fscy100)'           # jumps with the click
        ev.append((0 if n == 0 else t0, t1, 1, 'Cap', '{\\an5\\pos(540,%d)\\fs%d%s}%s' % (yy, fs, pop, line)))
    if said != [w for w in tl['script'].split()]: sys.exit('the captions do not match the script word for word')
    if hook:
        R = hook.split('|'); fs = int(min(126, 610 / max(width(strip(r)) for r in R))); h = int(len(R) * fs * 1.21 + 14); on = False; txt = ''
        for ch in '\\N'.join(R):
            if ch == '*': on = not on; txt += '{\\1c%s}' % (YEL if on else WHT)
            else: txt += ch
        for i, (x, yy, k) in enumerate(at):
            a, b = cuts[i], cuts[i + 1]; mv = ''.join('\\t(%d,%d,\\fscx%d\\fscy%d)\\t(%d,%d,\\fscx%d\\fscy%d)' % (q, q + 60, k * 1.14, k * 1.14, q + 60, q + 185, k, k) for q in [int((c - a) * 1000) for c in tl['clicks'] if a <= c < b])
            ev.append((a, b, 3, 'Box', '{\\an5\\pos(%d,%d)\\fscx%d\\fscy%d%s\\p1}%s{\\p0}' % (x, yy, k, k, mv, rr(690, h, 46)))); ev.append((a, b, 4, 'Hook', '{\\an5\\pos(%d,%d)\\fs%d\\fscx%d\\fscy%d%s}%s' % (x, yy, fs, k, k, mv, txt)))
    head = HEAD.replace('Style: Cap,Inter Black,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,', 'Style: Cap,Noto Sans Devanagari,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,-1,') if re.search('[\u0900-\u097f]', tl['script']) else HEAD      # Hindi letters need another font (apt: fonts-noto-core)
    Path(path).write_text(head + ''.join('Dialogue: %d,%s,%s,%s,,0,0,0,,%s\n' % (ly, ts(a), ts(b), st, x) for a, b, ly, st, x in sorted(ev, key=lambda e: (e[0], e[2]))))
    return [' '.join(w['w'] for w in W[a:b]) for a, b in G]
