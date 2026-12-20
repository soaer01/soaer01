"""The profile banner: three torches weld the name, then one keeps working along the seam."""
import math, random
from glyphs import d, flat, at
from style import BIG, SANS, SANSB, HOT, T, THEMES, spark, svg

TH = THEMES['forge']
W, H = 1200, 430
FLOOR = 398
R = random.Random(7)

words = ['MIAN', 'AFZAL', 'SAEED']
sp, ls = 40, 4
size = next(z for z in range(230, 90, -1) if sum(BIG.width(w, z, ls) for w in words) + sp * 2 <= 1080)
Y, DUR = 226, 4.2
X0, X1, SY, LOOP, ST = 60, 1140, 284, 9.0, 5.0

css = (
    '.o{fill:none;stroke-width:3;stroke-dasharray:1;stroke-linejoin:round;'
    'animation:w var(--d) linear var(--b) backwards,c 2.2s ease-out var(--e) both}'
    '@keyframes w{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
    f'@keyframes c{{0%{{stroke:{HOT[0]}}}25%{{stroke:{TH.marks[0]}}}60%{{stroke:{TH.marks[1]}}}100%{{stroke:#8FB9DA}}}}'
    '.f{animation:f 2.6s ease-out var(--e) both}'
    f'@keyframes f{{0%{{fill:{HOT[0]};fill-opacity:0}}8%{{fill:{HOT[0]};fill-opacity:1}}'
    f'30%{{fill:{TH.marks[0]}}}58%{{fill:{TH.marks[1]}}}100%{{fill:{TH.ink};fill-opacity:1}}}}'
    '.in{animation:in .9s ease-out 4.6s both}@keyframes in{from{opacity:0}to{opacity:1}}'
    '.tc{offset-rotate:0deg;animation:tc var(--l) linear var(--b) 1}'
    '@keyframes tc{0%{offset-distance:0%;opacity:1}20%{opacity:.75}40%{opacity:1}60%{opacity:.8}'
    '100%{offset-distance:100%;opacity:1}}'
    f'.mv{{animation:mv {LOOP}s linear {ST}s infinite}}'
    f'@keyframes mv{{0%{{transform:translateX(0);opacity:1}}100%{{transform:translateX({X1-X0}px);opacity:1}}}}'
    '.fl{animation:fl .37s linear infinite}'
    '@keyframes fl{0%,40%,100%{opacity:1}20%{opacity:.65}70%{opacity:.8}}'
)

body = []
grain = ''.join(f'M{R.randint(-100,1100)} {R.randint(2,428)}h{R.randint(120,600)}' for _ in range(90))
body.append(f'<path d="{grain}" stroke="#fff" stroke-opacity=".035" fill="none"/>')

tw = sum(BIG.width(w, size, ls) for w in words) + sp * 2
x = (W - tw) / 2
sparks, torches = [], []
for w in words:
    chars = BIG.segs(w, x, Y, size, ls=ls)
    x += BIG.width(w, size, ls) + sp
    fl = [[flat(c) for c in ch] for ch in chars]
    total = sum(f[1][-1] for ch in fl for f in ch)
    t = .25
    for ch, fs in zip(chars, fl):
        strokes = ''
        for c, f in zip(ch, fs):
            dur = DUR * f[1][-1] / total
            strokes += (f'<path class="o" pathLength="1" style="--d:{dur:.2f}s;--b:{t:.2f}s;'
                        f'--e:{t+dur*.5:.2f}s" d="{d(c)}"/>')
            torches.append(f'<circle class="tc" r="46" fill="url(#gl)" opacity="0" '
                           f'style="offset-path:path(\'{d(c)}\');--l:{dur:.2f}s;--b:{t:.2f}s"/>')
            k = int(dur * 62)
            for j in range(k):
                u = (j + R.random()) / k
                p, l = spark(R, *at(f, u), FLOOR, speed=(120, 520))
                sparks.append((p, l, t + dur * u, 'i'))
            t += dur
        body.append(f'<path class="f" fill="{TH.ink}" style="--e:{t-.1:.2f}s" '
                    f'd="{"".join(d(c) for c in ch)}"/><g stroke="#8FB9DA">{strokes}</g>')

css += ('.s{fill:none;stroke-dasharray:14 300;stroke-dashoffset:15}'
        '.i{animation:i var(--l) linear var(--b) 1 both}'
        '@keyframes i{0%{stroke-dashoffset:14}85%{opacity:1}100%{stroke-dashoffset:-100;opacity:0}}')

body.append(f'<path d="M{X0} {SY}H{X1}" stroke="{TH.muted}" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/>')
body.append(f'<g class="fx" clip-path="url(#seam)"><rect class="mv" x="{X0-260}" y="{SY-2.5}" '
            f'width="260" height="5" rx="2.5" fill="url(#tr)" opacity="0"/></g>')

lives = [.5, .65, .8, 1.0]
for L in lives:
    i = int(L * 100)
    css += (f'.l{i}{{animation:k{i} {LOOP}s linear var(--b) infinite}}'
            f'@keyframes k{i}{{0%{{stroke-dashoffset:14;opacity:1}}{L/LOOP*85:.2f}%{{opacity:1}}'
            f'{L/LOOP*100:.2f}%,100%{{stroke-dashoffset:-100;opacity:0}}}}')
for j in range(380):
    u = (j + R.random()) / 380
    L = R.choice(lives)
    p, _ = spark(R, X0 + (X1 - X0) * u, SY, FLOOR, speed=(110, 470), ang=(-175, -40), life=(L, L))
    sparks.append((p, L, ST + LOOP * u, f'l{int(L*100)}'))

g = ''.join(f'<path class="s {c}" pathLength="100" stroke="{R.choice(HOT)}" '
            f'stroke-width="{R.choice([1.4,1.8,2.2,3])}" style="--l:{l:.2f}s;--b:{b:.2f}s" d="{p}"/>'
            for p, l, b, c in sparks)
body.append(f'<g class="fx">{g}{"".join(torches)}'
            f'<g class="fl"><circle class="mv" r="52" cx="{X0}" cy="{SY}" fill="url(#gl)" opacity="0"/></g></g>')

body.append('<g class="in">'
            + T('Data and AI/ML Engineer', 600, 338, 34, TH.ink, SANSB, 'middle')
            + T('Pipelines, models, and the apps that put them to work.', 600, 374, 23, '#9DBCD6', SANS, 'middle')
            + '</g>')

svg('hero.svg', W, H, 'Mian Afzal Saeed, data and AI/ML engineer', css, ''.join(body), TH,
    defs=(f'<clipPath id="seam"><rect x="{X0}" y="{SY-4}" width="{X1-X0}" height="8"/></clipPath>'
          f'<linearGradient id="tr"><stop offset="0" stop-color="{TH.marks[2]}" stop-opacity="0"/>'
          f'<stop offset=".6" stop-color="{TH.marks[1]}"/><stop offset="1" stop-color="{HOT[0]}"/></linearGradient>'),
    pad=0)
