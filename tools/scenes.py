"""One scene per project. Each has its own palette and its own kind of motion.

Every scene takes a width and a height, so the same drawing renders as a square-ish
card for the profile grid and as a wide strip for the repository header.
"""
import math, random
from style import THEMES, T, BIG, SANS, SANSB, burst, head, spark, svg

def art_height(H):
    """Leave room for the title block along the bottom."""
    return H - (118 if H > 380 else 92)


# ---------------------------------------------------------------- MedGraph
def medgraph(W, H):
    """Light and clinical. Current runs through the graph, then the predicted link draws itself."""
    th = THEMES['medgraph']; R = random.Random(12); A = art_height(H); LOOP = 7
    cy = A / 2 + 6
    N = [(86, cy), (W - 86, cy)]
    while len(N) < (34 if W > 900 else 28):
        p = (R.uniform(150, W - 150), R.uniform(34, A - 18))
        if all(math.dist(p, q) > (44 if W > 900 else 40) for q in N):
            N.append(p)
    E = set()
    for i, p in enumerate(N):
        for j in sorted(range(len(N)), key=lambda j: math.dist(p, N[j]))[1:4]:
            E.add((min(i, j), max(i, j)))

    import heapq
    def route(ban):
        D = {0: 0}; P = {}; h = [(0, 0)]
        while h:
            c, a = heapq.heappop(h)
            for e in E:
                if a in e:
                    o = e[0] + e[1] - a
                    w = c + math.dist(N[a], N[o]) ** 1.3 * (6 if o in ban else 1)
                    if w < D.get(o, 1e12):
                        D[o] = w; P[o] = a; heapq.heappush(h, (w, o))
        r = [1]
        while r[-1]:
            r.append(P[r[-1]])
        return r[::-1]
    r1 = route(()); r2 = route(set(r1[1:-1])); r3 = route(set(r1[1:-1] + r2[1:-1]))

    body = '<path d="' + ''.join(f'M{N[i][0]:.0f} {N[i][1]:.0f}L{N[j][0]:.0f} {N[j][1]:.0f}' for i, j in E) + \
           f'" stroke="{th.grid}" stroke-width="2.4"/>'
    css = (f'.p{{stroke-dasharray:.2 2;animation:p {LOOP}s ease-in var(--b) infinite}}'
           f'@keyframes p{{0%{{stroke-dashoffset:.2;opacity:1}}34%{{stroke-dashoffset:-1;opacity:1}}'
           f'34.1%,100%{{stroke-dashoffset:-1;opacity:0}}}}'
           f'.a{{stroke-dasharray:1;animation:a {LOOP}s ease-out infinite}}'
           f'@keyframes a{{0%,42%{{stroke-dashoffset:1}}56%{{stroke-dashoffset:0}}'
           f'92%{{stroke-dashoffset:0;opacity:1}}99%,100%{{stroke-dashoffset:0;opacity:0}}}}'
           f'.h{{animation:h {LOOP}s linear infinite}}'
           f'@keyframes h{{0%,52%{{opacity:0;r:10}}58%{{opacity:1;r:30}}78%,100%{{opacity:0;r:34}}}}')
    for r, c, t in ((r1, th.marks[1], 0), (r2, th.marks[0], .3), (r3, th.marks[2], .6)):
        body += (f'<path class="p fx" pathLength="1" style="--b:{t}s" fill="none" stroke="{c}" '
                 f'stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M'
                 + ' '.join(f'{N[i][0]:.0f} {N[i][1]:.0f}' for i in r) + '"/>')
    body += ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{R.choice([7,8,10])}" fill="{th.grid}"/>' for x, y in N[2:])
    arc = f'M86 {cy:.0f}C{W*0.3:.0f} {cy-A*0.52:.0f} {W*0.7:.0f} {cy-A*0.52:.0f} {W-86} {cy:.0f}'
    body += f'<path class="a fx" pathLength="1" d="{arc}" fill="none" stroke="{th.marks[2]}" stroke-width="5" stroke-linecap="round"/>'
    body += f'<circle class="fx h" cx="{W-86}" cy="{cy:.0f}" r="10" fill="none" stroke="{th.marks[2]}" stroke-width="3"/>'
    body += (f'<rect x="58" y="{cy-16:.0f}" width="56" height="32" rx="16" fill="{th.marks[0]}"/>'
             f'<path d="M86 {cy-16:.0f}h12a16 16 0 0 1 0 32h-12z" fill="{th.marks[1]}"/>'
             f'<circle cx="{W-86}" cy="{cy:.0f}" r="22" fill="{th.marks[2]}"/>'
             f'<path d="M{W-86} {cy-11:.0f}v22M{W-97} {cy:.0f}h22" stroke="#fff" stroke-width="5.5"/>')
    body += T('Compound', 86, cy + 46, 21, th.muted, SANSB, 'middle') + T('Disease', W - 86, cy + 50, 21, th.muted, SANSB, 'middle')
    return css, body + head(th, 'MedGraph-Analytics', 'Ranks new uses for known drugs across 562,000 links.', W, H), th


# ---------------------------------------------------------------- Quake
def quake(W, H):
    """A seismograph drum: the trace redraws each loop and the main shock throws sparks."""
    th = THEMES['quake']; R = random.Random(4); A = art_height(H); LOOP = 7
    mid = A / 2
    pts = []; x = 40
    while x <= W - 40:
        u = (x - 40) / (W - 80)
        amp = 5 + (A * 0.46 * math.exp(-(u - .46) * 9) if u > .46 else 0) + \
              (A * 0.08 * math.exp(-abs(u - .42) * 70) if u < .46 else 0)
        pts.append((x, mid + amp * (1 if len(pts) % 2 else -1) * R.uniform(.45, 1))); x += 5.5
    trace = 'M' + ' '.join(f'{a:.0f} {b:.0f}' for a, b in pts)
    grid = ''.join(f'M40 {y}H{W-40}' for y in range(28, int(A), 40)) + \
           ''.join(f'M{x} 24V{A:.0f}' for x in range(40, W - 39, 74))
    px = 40 + (W - 80) * .47
    L = [0]
    for p, q in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(p, q))
    i0 = next(i for i, p in enumerate(pts) if p[0] >= px)
    t0 = LOOP * .62 * L[i0] / L[-1]
    kt = [0] + [round(.62 * l / L[-1], 4) for l in L[1:]] + [1]
    f = lambda v: ';'.join(f'{z:.0f}' for z in v)
    kk = ';'.join(str(z) for z in kt)
    css = (f'.t{{stroke-dasharray:1;animation:t {LOOP}s linear infinite}}'
           f'@keyframes t{{0%{{stroke-dashoffset:1;stroke:{th.marks[0]}}}62%{{stroke-dashoffset:0;stroke:{th.marks[0]}}}'
           f'80%,96%{{stroke-dashoffset:0;stroke:{th.marks[2]};opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}'
           f'.r{{transform-origin:{px:.0f}px {mid:.0f}px;animation:r {LOOP}s ease-out var(--b) infinite}}'
           f'@keyframes r{{0%{{transform:scale(.05);opacity:.9}}28%,100%{{transform:scale(1);opacity:0}}}}')
    needle = (f'<circle class="fx" r="30" fill="url(#gl)">'
              f'<animate attributeName="cx" dur="{LOOP}s" repeatCount="indefinite" keyTimes="{kk}" values="{f([p[0] for p in pts]+[W-40])}"/>'
              f'<animate attributeName="cy" dur="{LOOP}s" repeatCount="indefinite" keyTimes="{kk}" values="{f([p[1] for p in pts]+[pts[-1][1]])}"/>'
              f'<animate attributeName="opacity" dur="{LOOP}s" repeatCount="indefinite" keyTimes="0;.62;.66;1" values="1;1;0;0"/></circle>')
    c2, sp = burst(R, px, mid, A - 6, 54, LOOP, t0, th, .7, speed=(180, 520), ang=(-170, -10))
    rings = ''.join(f'<circle class="r fx" style="--b:{t0+i*.35:.2f}s" cx="{px:.0f}" cy="{mid:.0f}" r="{A*0.55:.0f}" '
                    f'fill="none" stroke="{th.marks[1]}" stroke-width="3" opacity="0"/>' for i in range(3))
    body = (f'<path d="{grid}" stroke="{th.grid}" stroke-width="2"/>{rings}'
            f'<path class="t" pathLength="1" d="{trace}" fill="none" stroke="{th.marks[2]}" stroke-width="3" stroke-linejoin="round"/>'
            f'{needle}{sp}')
    return css + c2, body + head(th, 'Quake Lakehouse', 'USGS earthquake data, cleaned and checked every day.', W, H), th


# ---------------------------------------------------------------- Airline
US = [(-124.7,48.4),(-123,48.9),(-95.2,49),(-94.6,48.7),(-89.6,48),(-84.8,46.6),(-82.5,45.3),(-82.4,43),(-83.4,41.8),(-79,42.8),(-76.5,43.6),(-75,45),(-71.5,45),(-69.2,47.4),(-67.8,47),(-67,44.8),(-70,43.6),(-70.7,42),(-70,41.6),(-74,40.6),(-75.5,38),(-76,36.8),(-75.6,35.3),(-78,33.9),(-81.2,31.8),(-80.1,26.8),(-80.6,25.2),(-81.8,26.2),(-82.8,28),(-84,30),(-86.5,30.4),(-89.6,30.2),(-91.5,29.4),(-94.7,29.5),(-97.2,27.8),(-97.3,26),(-99.2,26.6),(-101.4,29.8),(-103.2,29),(-104.7,29.8),(-106.5,31.8),(-111,31.3),(-114.8,32.5),(-117.2,32.6),(-118.6,34),(-120.6,34.6),(-122.4,37.3),(-124.2,40.3),(-124.3,43)]
AIRPORTS = {'ATL': (-84.4, 33.6), 'ORD': (-87.9, 42), 'DFW': (-97, 32.9), 'DEN': (-104.7, 39.9),
            'LAX': (-118.4, 33.9), 'SFO': (-122.4, 37.6), 'SEA': (-122.3, 47.4), 'JFK': (-73.8, 40.6),
            'MIA': (-80.3, 25.8), 'PHX': (-112, 33.4), 'MSP': (-93.2, 44.9), 'BOS': (-71, 42.4)}

def airline(W, H):
    """Night map: flights run between real airports and land with a flare."""
    th = THEMES['airline']; R = random.Random(3); A = art_height(H); LOOP = 6
    m = lambda lo, la: (40 + (lo + 125) * (W - 80) / 58.4, 24 + (49.4 - la) * (A - 40) / 25)
    def inside(x, y):
        c = False
        for (a, b_), (p, q) in zip(US, US[1:] + US[:1]):
            if (b_ > y) != (q > y) and x < (p - a) * (y - b_) / (q - b_) + a:
                c = not c
        return c
    dots = ''; la = 49; k = 0
    while la > 25:
        lo = -125 + (.55 if k % 2 else 0)
        while lo < -66:
            if inside(lo, la):
                x, y = m(lo, la); dots += f'M{x:.0f} {y:.0f}h0'
            lo += 1.05
        la -= .9; k += 1
    routes = ['JFK-LAX', 'SEA-ATL', 'ORD-DFW', 'DEN-BOS', 'SFO-ORD', 'MIA-JFK', 'DFW-SEA', 'ATL-DEN', 'PHX-MSP', 'LAX-MIA']
    body = f'<path d="{dots}" stroke="{th.grid}" stroke-width="5" stroke-linecap="round"/>'
    css = (f'.c{{stroke-dasharray:.3 2;animation:c {LOOP}s linear var(--b) infinite backwards}}'
           f'@keyframes c{{0%{{stroke-dashoffset:.3;opacity:1}}55%{{opacity:1}}62%,100%{{stroke-dashoffset:-1;opacity:0}}}}')
    for i, r in enumerate(routes):
        (x, y), (p, q) = (m(*AIRPORTS[kk]) for kk in r.split('-'))
        s = -LOOP * i / len(routes) * 1.7
        arc = math.dist((x, y), (p, q)) * .3
        dd = f'M{x:.0f} {y:.0f}Q{(x+p)/2:.0f} {(y+q)/2-arc:.0f} {p:.0f} {q:.0f}'
        body += (f'<path d="{dd}" fill="none" stroke="{th.marks[2]}" stroke-opacity=".12" stroke-width="2"/>'
                 f'<path class="c fx" pathLength="1" style="--b:{s:.2f}s" d="{dd}" fill="none" '
                 f'stroke="{R.choice(th.marks)}" stroke-width="4" stroke-linecap="round"/>'
                 f'<g class="fx" opacity="0"><path d="M13 0 L-4 -3 L-9 -14 L-13 -14 L-9 -3 L-17 -2 L-21 -8 L-24 -8 L-21 0 '
                 f'L-24 8 L-21 8 L-17 2 L-9 3 L-13 14 L-9 14 L-4 3Z" fill="{th.marks[2]}"/>'
                 f'<animateMotion dur="{LOOP}s" begin="{s:.2f}s" repeatCount="indefinite" rotate="auto" '
                 f'calcMode="linear" keyTimes="0;.48;1" keyPoints="0;1;1" path="{dd}"/>'
                 f'<animate attributeName="opacity" dur="{LOOP}s" begin="{s:.2f}s" repeatCount="indefinite" '
                 f'keyTimes="0;.02;.46;.49;1" values="0;1;1;0;0"/></g>')
    for kk, (lo, la) in AIRPORTS.items():
        x, y = m(lo, la)
        body += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6.5" fill="{th.marks[0]}"/>'
    return css, body + head(th, 'Airline Flight Warehouse', '300,000 flights, from star schema to live dashboard.', W, H), th


# ---------------------------------------------------------------- Detector
def detector(W, H):
    """A car closes in; the box and the readout change at the real alert tiers."""
    th = THEMES['detector']; R = random.Random(5); A = art_height(H); LOOP = 7
    cx = W / 2 + (60 if W > 900 else 0); hz = A * 0.42
    road = (f'<path d="M{cx-26:.0f} {hz:.0f}L{cx-W*0.75:.0f} {A:.0f}H{cx+W*0.75:.0f}L{cx+26:.0f} {hz:.0f}Z" fill="{th.shade}"/>'
            f'<path d="M0 {hz:.0f}H{W}" stroke="{th.grid}" stroke-width="2"/>')
    dash = ''.join(f'<path class="m" style="--b:{-i*.3:.2f}s" d="M{cx-1.2:.0f} {hz+2:.0f}h2.4l1.4 9h-5.2z" '
                   f'fill="{th.muted}" fill-opacity=".8"/>' for i in range(5))
    css = (f'.m{{transform-origin:{cx:.0f}px {hz:.0f}px;animation:m 1.5s cubic-bezier(.7,0,1,.6) var(--b) infinite}}'
           f'@keyframes m{{from{{transform:scale(1)}}to{{transform:scale(20)}}}}')
    car = (f'<path d="M-50 0v-34l12-6 14-26h48l14 26 12 6v34z" fill="{th.marks[2]}"/>'
           f'<path d="M-30 -42l9 -18h42l9 18z" fill="{th.shade}"/>'
           f'<rect x="-46" y="-28" width="20" height="10" rx="3" fill="{th.surface}"/>'
           f'<rect x="26" y="-28" width="20" height="10" rx="3" fill="{th.surface}"/>'
           f'<path d="M-44 0h18v10h-18zM26 0h18v10h-18z" fill="{th.bg2}"/>')
    corners = ''.join(f'<path d="M{sx*62} {-74 if sy<0 else 16}m{-sx*26} 0h{sx*26}v{26 if sy<0 else -26}"/>'
                      for sx in (-1, 1) for sy in (-1, 1))
    tiers = [('6.2 m', 'Clear', th.marks[2], 0, 25), ('4.1 m', 'Slow down', th.marks[0], 25, 50),
             ('2.3 m', 'Brake', th.marks[1], 50, 72), ('1.2 m', 'Brake', th.marks[1], 72, 92)]
    y0, y1 = A * 0.33, A * 0.86
    css += (f'.k{{transform-origin:0 0;animation:k {LOOP}s cubic-bezier(.45,0,.7,.6) infinite}}'
            f'@keyframes k{{0%{{transform:translate({cx:.0f}px,{y0:.0f}px) scale(.3)}}'
            f'72%,92%{{transform:translate({cx:.0f}px,{y1:.0f}px) scale(1.9)}}'
            f'100%{{transform:translate({cx:.0f}px,{y0:.0f}px) scale(.3)}}}}')
    bx = tx = ''
    for i, (dist, word, c, a, z) in enumerate(tiers):
        bx += f'<g class="u{i}" opacity="{1 if i==1 else 0}" fill="none" stroke="{c}" stroke-width="5">{corners}</g>'
        tx += (f'<g class="u{i}" opacity="{1 if i==1 else 0}">{T(dist, 40, 82, 68, c, BIG)}'
               f'{T(word, 40, 114, 24, c, SANSB)}</g>')
        pre = f'0%,{a-.1:.1f}%{{opacity:0}}' if a else ''
        css += (f'.u{i}{{animation:u{i} {LOOP}s linear infinite}}'
                f'@keyframes u{i}{{{pre}{a}%,{z-.1:.1f}%{{opacity:1}}{z}%,100%{{opacity:0}}}}')
    c2 = sp = ''
    for sx in (-72, 72):
        a, s = burst(R, cx + sx, y1 - 12, A - 4, 34, LOOP, LOOP * .70, th, .9,
                     speed=(150, 430), ang=((-178, -110) if sx < 0 else (-70, -2)))
        c2 += a; sp += s
    body = (f'{road}{dash}<g class="k" transform="translate({cx:.0f} {y0:.0f}) scale(1.1)">{car}{bx}</g>{sp}{tx}'
            f'<rect y="{A:.0f}" width="{W}" height="{H-A}" fill="{th.bg2}"/>')
    return css + c2, body + head(th, 'Obstacle Detector', 'Distance, closing speed and time to collision.', W, H), th


# ---------------------------------------------------------------- Outing
def outing(W, H):
    """A ticket slides in and gets stamped once the votes are in."""
    th = THEMES['outing']; R = random.Random(9); A = art_height(H); LOOP = 6
    tw = min(W - 150, 620); thh = min(A - 30, 230)
    tx0 = (W - tw) / 2; ty0 = (A - thh) / 2
    perf = tx0 + tw - 104
    stamp_x, stamp_y = tx0 + tw * 0.46, ty0 + thh * 0.82

    css = (f'.k{{animation:k {LOOP}s cubic-bezier(.2,.8,.2,1) infinite;transform-origin:{W/2:.0f}px {A/2:.0f}px}}'
           f'@keyframes k{{0%{{transform:translateX(-{W+240}px) rotate(-7deg)}}14%,88%{{transform:none}}'
           f'100%{{transform:translateX({W+240}px) rotate(5deg)}}}}'
           f'.z{{transform-origin:{stamp_x:.0f}px {stamp_y:.0f}px;animation:z {LOOP}s linear infinite}}'
           f'@keyframes z{{0%,26%{{transform:scale(3);opacity:0}}32%{{transform:scale(.95);opacity:1}}'
           f'35%,100%{{transform:none;opacity:1}}}}'
           f'.j{{animation:j {LOOP}s linear infinite}}'
           f'@keyframes j{{0%,32%,39%,100%{{transform:none}}33.5%{{transform:translate(4px,5px)}}'
           f'35%{{transform:translate(-4px,-3px)}}37%{{transform:translate(2px,2px)}}}}'
           f'.vb{{transform-origin:left center;animation:vb {LOOP}s cubic-bezier(.3,.8,.3,1) var(--b) infinite}}'
           f'@keyframes vb{{0%,16%{{transform:scaleX(0)}}27%,100%{{transform:scaleX(1)}}}}')

    bars = ''; x = perf + 14
    while x < tx0 + tw - 22:
        bw = R.choice([3, 3, 5, 8]); bars += f'M{x:.0f} {ty0+20:.0f}v{thh-40:.0f}h{bw}v{-(thh-40):.0f}z'; x += bw + R.choice([3, 4, 6])
    stub = (f'M{tx0:.0f} {ty0:.0f}H{tx0+tw*0.5:.0f}a15 15 0 0 0 30 0H{tx0+tw:.0f}'
            f'a13 13 0 0 1 13 13V{ty0+thh-13:.0f}a13 13 0 0 1-13 13H{tx0+tw*0.5+30:.0f}'
            f'a15 15 0 0 0-30 0H{tx0:.0f}a13 13 0 0 1-13-13V{ty0+13:.0f}a13 13 0 0 1 13-13Z')

    body = (f'<g class="j"><g class="k"><path d="{stub}" fill="{th.surface}" stroke="{th.grid}" stroke-width="2"/>'
            f'<path d="M{perf:.0f} {ty0+15:.0f}V{ty0+thh-15:.0f}" stroke="{th.grid}" stroke-width="3" '
            f'stroke-dasharray="4 11" stroke-linecap="round"/><path d="{bars}" fill="{th.ink}"/>')
    body += T('Friday night', tx0 + 28, ty0 + 58, 50, th.ink, BIG)
    body += T('3 options  ·  2 voted  ·  tied in front', tx0 + 28, ty0 + 82, 17.5, th.muted, SANS)
    for i, (lab, frac, col, delay) in enumerate([('Jazz night', .86, th.marks[2], 0),
                                                 ('Football', .86, th.marks[2], .12),
                                                 ('Comedy', .12, th.marks[1], .24)]):
        by = ty0 + 104 + i * 26
        body += (f'<rect x="{tx0+28:.0f}" y="{by:.0f}" width="132" height="10" rx="2" fill="{th.grid}"/>'
                 f'<rect class="vb fx" style="--b:{delay}s;transform-origin:{tx0+28:.0f}px {by+5:.0f}px" '
                 f'x="{tx0+28:.0f}" y="{by:.0f}" width="{132*frac:.0f}" height="10" rx="2" fill="{col}"/>'
                 + T(lab, tx0 + 172, by + 10, 16.5, th.muted, SANS))
    body += (f'<g class="z"><g transform="rotate(-8 {stamp_x:.0f} {stamp_y:.0f})">'
             f'<rect x="{stamp_x-104:.0f}" y="{stamp_y-24:.0f}" width="208" height="48" rx="6" '
             f'fill="{th.surface}" fill-opacity=".9" stroke="{th.marks[0]}" stroke-width="4.5"/>'
             + T('Decided', stamp_x, stamp_y + 13, 36, th.marks[0], BIG, 'middle', 1) + '</g></g></g></g>')

    c2 = sp = ''
    for i, (sx, an) in enumerate(((stamp_x - 86, (-215, -100)), (stamp_x + 86, (-80, 35)))):
        a, s2 = burst(R, sx, stamp_y, A + 14, 34, LOOP, LOOP * .32 + i * .01, th, .08, speed=(170, 500), ang=an)
        c2 += a; sp += s2
    return css + c2, body + sp + head(th, 'Outing Planner', 'Shortlist events, vote, and book the winner in.', W, H), th


# ---------------------------------------------------------------- Retail
def retail(W, H):
    """A receipt tape scrolls through: raw rows in, a clean total out."""
    th = THEMES['retail']; R = random.Random(17); A = art_height(H); LOOP = 9
    tw = min(W - 140, 520); tx0 = (W - tw) / 2
    rows = [('SKU 40192  Grocery', '1,284', 1), ('SKU 77310  Bakery', '   912', 1), ('SKU 10084  Dairy', 'NULL', 0),
            ('SKU 55217  Produce', '2,046', 1), ('SKU 31990  Frozen', '  —  ', 0), ('SKU 88402  Household', '1,730', 1),
            ('SKU 20156  Bakery', '  845', 1), ('SKU 66023  Dairy', '3,118', 1), ('SKU 94471  Produce', ' 77?', 0),
            ('SKU 12008  Grocery', '2,560', 1)]
    rh = 25
    visible = 0
    css = (f'.tape{{animation:tape {LOOP}s linear infinite}}'
           f'@keyframes tape{{from{{transform:translateY(0)}}to{{transform:translateY(-{len(rows)*rh}px)}}}}'
           f'.bad{{animation:bad {LOOP/len(rows):.2f}s steps(1) infinite}}'
           f'@keyframes bad{{0%,100%{{opacity:1}}}}')
    foot = 42                      # the band the validated line sits in
    tape_h = A - 20 - foot
    body = (f'<rect x="{tx0:.0f}" y="10" width="{tw}" height="{A-20:.0f}" rx="4" fill="{th.surface}" '
            f'stroke="{th.grid}" stroke-width="2"/>')
    body += f'<clipPath id="tapeclip"><rect x="{tx0:.0f}" y="10" width="{tw}" height="{tape_h:.0f}"/></clipPath>'
    body += f'<g clip-path="url(#tapeclip)"><g class="tape fx">'
    for pass_ in range(2):
        for i, (label, value, ok) in enumerate(rows):
            y = 34 + (pass_ * len(rows) + i) * rh
            col = th.ink if ok else th.marks[1]
            body += T(label, tx0 + 18, y, 16, th.muted, SANS)
            body += T(value, tx0 + tw - 18, y, 17, col, SANSB, 'end')
            if not ok:
                body += (f'<path d="M{tx0+12:.0f} {y-12:.0f}h{tw-24:.0f}" stroke="{th.marks[1]}" '
                         f'stroke-width="18" stroke-opacity=".12"/>')
    body += '</g></g>'
    # A fade at both ends so rows enter and leave instead of being chopped.
    body += (f'<rect x="{tx0:.0f}" y="10" width="{tw}" height="24" fill="url(#fadeTop)"/>'
             f'<rect x="{tx0:.0f}" y="{tape_h-24:.0f}" width="{tw}" height="{24+foot:.0f}" fill="url(#fadeBot)"/>')
    body += (f'<path d="M{tx0+12:.0f} {tape_h+4:.0f}h{tw-24:.0f}" stroke="{th.marks[0]}" stroke-width="2.5"/>'
             + T('Validated', tx0 + 18, tape_h + 30, 19, th.marks[0], SANSB)
             + T('14 checks passed', tx0 + tw - 18, tape_h + 30, 19, th.marks[0], SANSB, 'end'))
    defs = (f'<linearGradient id="fadeTop" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{th.surface}"/><stop offset="1" stop-color="{th.surface}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="fadeBot" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{th.surface}" stop-opacity="0"/><stop offset=".6" stop-color="{th.surface}"/></linearGradient>')
    return css, body + head(th, 'Retail ETL Pipeline', 'Multi-format extracts, cleaned and reconciled.', W, H), th, defs


SCENES = {
    'medgraph': medgraph, 'quake': quake, 'airline': airline,
    'detector': detector, 'outing': outing, 'retail': retail,
}

TITLES = {
    'medgraph': 'MedGraph-Analytics: ranks new uses for known drugs across a 562,000-link biomedical graph',
    'quake': 'Quake Lakehouse: USGS earthquake data, cleaned and checked every day',
    'airline': 'Airline Flight Warehouse: 300,000 flights from star schema to live dashboard',
    'detector': 'Real-time obstacle detector: distance, closing speed and time to collision',
    'outing': 'Outing Planner: shortlist live events, vote, and put the winner in the calendar',
    'retail': 'Retail ETL pipeline: multi-format extracts cleaned and reconciled',
}


def render(key, name, W, H, pad=8, rx=16):
    out = SCENES[key](W, H)
    css, body, th = out[0], out[1], out[2]
    defs = out[3] if len(out) > 3 else ''
    return svg(name, W, H, TITLES[key], css, body, th, defs, pad, rx)


if __name__ == '__main__':
    for key in SCENES:
        render(key, f'cards/{key}.svg', 820, 460)       # profile grid
        render(key, f'banners/{key}.svg', 1200, 300, pad=0, rx=10)  # repository header
