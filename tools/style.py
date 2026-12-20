"""Shared drawing helpers.

Every project gets its own palette and its own idea of motion, so the cards read
as six different things rather than one template recoloured. What they share is
only the machinery: fonts, spark physics, and the SVG wrapper.
"""
import os, math, random
from glyphs import Font, n, d, flat, at

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, '..', 'assets')
BIG = Font(H + '/fonts/BigShoulders-Bold.ttf')
SANS = Font(H + '/fonts/InstrumentSans-Regular.ttf')
SANSB = Font(H + '/fonts/InstrumentSans-Bold.ttf')


class Theme:
    """One project's look.

    Colours are emitted as CSS variables on the SVG root rather than written
    into each shape, so a card can answer the reader's colour scheme. GitHub
    renders these through an <img>, where the SVG keeps its own stylesheet and
    prefers-color-scheme still applies.
    """
    SLOTS = ('bg1', 'bg2', 'ink', 'muted', 'grid', 'glow', 'surface', 'shade', 'm0', 'm1', 'm2')

    def __init__(self, bg1, bg2, ink, muted, marks, glow=None, grid=None,
                 surface='#FFFFFF', shade='#1A2B2E', display=BIG, dark=None):
        self.light = {
            'bg1': bg1, 'bg2': bg2, 'ink': ink, 'muted': muted,
            'grid': grid or muted, 'glow': glow or marks[0],
            'surface': surface, 'shade': shade,
            'm0': marks[0], 'm1': marks[1], 'm2': marks[2],
        }
        # A card that stays legible on a dark page. Only the pale themes need
        # one; the dark themes already sit well on either background.
        self.dark = {**self.light, **(dark or {})}
        self.display = display

    # Every scene reads these, so nothing downstream knows about the variables.
    bg1 = property(lambda self: 'var(--bg1)')
    bg2 = property(lambda self: 'var(--bg2)')
    ink = property(lambda self: 'var(--ink)')
    muted = property(lambda self: 'var(--muted)')
    grid = property(lambda self: 'var(--grid)')
    glow = property(lambda self: 'var(--glow)')
    surface = property(lambda self: 'var(--surface)')
    shade = property(lambda self: 'var(--shade)')
    marks = property(lambda self: ['var(--m0)', 'var(--m1)', 'var(--m2)'])

    def vars(self):
        light = ';'.join(f'--{k}:{self.light[k]}' for k in self.SLOTS)
        dark = ';'.join(f'--{k}:{self.dark[k]}' for k in self.SLOTS if self.dark[k] != self.light[k])
        css = f'svg{{{light}}}'
        if dark:
            css += f'@media(prefers-color-scheme:dark){{svg{{{dark}}}}}'
        return css


THEMES = {
    # Clinical instrument: paper white, petrol teal, one rust for disease.
    'medgraph': Theme('#FFFFFF', '#EAF0F2', '#10212B', '#53666F', ['#0B5563', '#0B6E8C', '#A83D14'],
                      grid='#C9D8DE',
                      dark={'bg1': '#16242B', 'bg2': '#0C161B', 'ink': '#E8F0F2', 'muted': '#8EA7B0',
                            'grid': '#2B424C', 'm0': '#4FBDD2', 'm1': '#58B0D8', 'm2': '#E8703F',
                            'glow': '#4FBDD2'}),
    # Seismograph drum: slate paper, amber trace.
    'quake': Theme('#1C2733', '#0E161F', '#E8EEF2', '#8FA3B3', ['#F2A33C', '#E4572E', '#7FB2CC'], grid='#2C3C4C'),
    # Night flight: deep navy, runway amber, approach white.
    'airline': Theme('#121E33', '#0A1322', '#E6ECF7', '#8496B5', ['#F4B740', '#7FC8F8', '#FFFFFF'], grid='#22314C'),
    # Road at dusk: asphalt, hazard amber, brake red.
    'detector': Theme('#232227', '#141418', '#F2F0EC', '#9A968E', ['#FFB224', '#E5484D', '#5BC8C0'],
                      grid='#34323A', surface='#F2F0EC', shade='#17171B'),
    # Gig poster: warm paper, ticket blue, stamp pink.
    'outing': Theme('#F4F3EE', '#E6E4DC', '#16161A', '#5E5E68', ['#2B2BE8', '#FF3D68', '#0E8A5F'],
                    grid='#D4D2C8', surface='#FFFFFF',
                    dark={'bg1': '#1E1E24', 'bg2': '#141418', 'ink': '#F2F1EC', 'muted': '#9D9DA8',
                          'grid': '#3A3A44', 'surface': '#26262E', 'm0': '#7D7DFF', 'm1': '#FF6B8E',
                          'm2': '#3FBF8A', 'glow': '#7D7DFF'}),
    # Receipt tape: bone paper, ink, one green for the margin line.
    'retail': Theme('#F2EFE7', '#E4E0D4', '#1F1C17', '#6B6459', ['#1F6F54', '#B4612A', '#3A3630'],
                    grid='#D2CCBC', surface='#FBF9F3',
                    dark={'bg1': '#232019', 'bg2': '#17150F', 'ink': '#EFEADF', 'muted': '#A69C8B',
                          'grid': '#3B362C', 'surface': '#2A271F', 'm0': '#5FC79E', 'm1': '#E0905A',
                          'm2': '#C9C2B4', 'glow': '#5FC79E'}),
    # Forge: brushed steel and sparks. Kept for the profile banner only.
    'forge': Theme('#1B3C5C', '#0F2740', '#DDEAF4', '#9DBCD6', ['#FFC93C', '#FF7B1C', '#D8401F'], grid='#2C5377'),
}

HOT = ['#FFF4D6', '#FFC93C', '#FFC93C', '#FF7B1C', '#FF7B1C', '#D8401F']


def T(t, x, y, size, fill, font=SANS, anchor='start', ls=0, extra=''):
    return f'<path fill="{fill}" {extra} d="{font.path(t, x, y, size, anchor, ls)}"/>'


def spark(R, x, y, floor, speed=(140, 420), ang=(-160, -20), g=900, life=(.45, 1.0)):
    """One ballistic spark, bouncing once off the floor."""
    a = math.radians(R.uniform(*ang)); v = R.uniform(*speed)
    vx, vy = v * math.cos(a), v * math.sin(a); T_ = R.uniform(*life)
    p = [(x, y)]; t = 0; dt = .05; bounced = False
    while t < T_:
        x += vx * dt; y += vy * dt + .5 * g * dt * dt; vy += g * dt; t += dt
        if y > floor and not bounced:
            y = floor; vy *= -.38; vx *= .6; bounced = True
        elif y > floor:
            break
        p.append((x, y))
    return 'M' + ' '.join('%d %d' % (round(a), round(b)) for a, b in p), T_


def burst(R, x, y, floor, count, loop, t0, theme, spread=.12, **k):
    """Sparks thrown from a point, once per loop."""
    css = ''; body = ''
    for L in (.6, .9):
        i = f'z{int(t0*100)}_{int(L*10)}_{int(x)}'
        css += (f'.{i}{{animation:{i} {loop}s linear var(--b) infinite}}'
                f'@keyframes {i}{{0%{{stroke-dashoffset:16;opacity:1}}'
                f'{L/loop*85:.2f}%{{opacity:1}}{L/loop*100:.2f}%,100%{{stroke-dashoffset:-100;opacity:0}}}}')
        for _ in range(count // 2):
            p, _l = spark(R, x, y, floor, life=(L, L), **k)
            body += (f'<path class="s fx {i}" pathLength="100" stroke="{R.choice(theme.marks)}" '
                     f'stroke-width="{R.choice([2, 2.6, 3.4])}" style="--b:{t0 + R.random()*spread:.2f}s" d="{p}"/>')
    return css, body


BASE_CSS = '.s{fill:none;stroke-dasharray:16 300;stroke-dashoffset:17}'


def svg(name, w, h, title, css, body, theme, defs='', pad=8, rx=16):
    """Wrap a scene. The padding is transparent, so cards never touch on GitHub."""
    out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {w+2*pad} {h+2*pad}" '
        f'role="img" aria-label="{title}"><title>{title}</title>'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{theme.bg1}"/><stop offset="1" stop-color="{theme.bg2}"/></linearGradient>'
        f'<radialGradient id="gl"><stop offset="0" stop-color="#FFFFFF"/>'
        f'<stop offset=".12" stop-color="{theme.glow}" stop-opacity=".9"/>'
        f'<stop offset=".4" stop-color="{theme.glow}" stop-opacity=".28"/>'
        f'<stop offset="1" stop-color="{theme.glow}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="cl"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs>'
        f'<style>{theme.vars()}{BASE_CSS}{css}'
        f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.fx{{display:none}}}}</style>'
        f'<g clip-path="url(#cl)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{body}</g></svg>'
    )
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(out)
    print(f'{name:46s} {len(out)//1024:4d} KB')
    return out


def head(theme, title, line, W, H):
    """Title block along the bottom edge, same geometry in every scene.

    Baselines are measured up from the bottom so nothing is ever clipped.
    """
    big = H > 380
    size = 56 if big else 44
    title_y = H - (60 if big else 52)
    sub_y = H - (26 if big else 22)
    return (T(title, 40, title_y, size, theme.ink, theme.display, ls=.5)
            + T(line, 40, sub_y, 23 if big else 19.5, theme.muted))
