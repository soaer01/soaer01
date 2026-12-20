"""Minimal TrueType reader: turns text into SVG path outlines (no dependencies)."""
import struct, math

class Font:
    def __init__(s, path):
        b = s.b = open(path, 'rb').read()
        n = struct.unpack('>H', b[4:6])[0]
        s.t = {b[12+16*i:16+16*i].decode(): struct.unpack('>II', b[20+16*i:28+16*i]) for i in range(n)}
        h = s.t['head'][0]
        s.upm = struct.unpack('>H', b[h+18:h+20])[0]
        s.longloca = struct.unpack('>h', b[h+50:h+52])[0]
        s.nh = struct.unpack('>H', b[s.t['hhea'][0]+34:s.t['hhea'][0]+36])[0]
        s.cmap = {}
        c = s.t['cmap'][0]
        for i in range(struct.unpack('>H', b[c+2:c+4])[0]):
            o = c + struct.unpack('>I', b[c+8+8*i:c+12+8*i])[0]
            if struct.unpack('>H', b[o:o+2])[0] != 4: continue
            sc = struct.unpack('>H', b[o+6:o+8])[0]//2
            A = lambda k, f: struct.unpack('>%d%s' % (sc, f), b[k:k+2*sc])
            end, st = A(o+14, 'H'), A(o+16+2*sc, 'H')
            dl, ro = A(o+16+4*sc, 'h'), A(o+16+6*sc, 'H')
            for j in range(sc):
                for ch in range(st[j], end[j]+1):
                    if ch == 0xFFFF: continue
                    if ro[j] == 0: g = (ch+dl[j]) & 0xFFFF
                    else:
                        k = o+16+6*sc+2*j+ro[j]+2*(ch-st[j])
                        g = struct.unpack('>H', b[k:k+2])[0]
                        if g: g = (g+dl[j]) & 0xFFFF
                    if g: s.cmap[ch] = g
    def adv(s, g):
        k = s.t['hmtx'][0]+4*min(g, s.nh-1)
        return struct.unpack('>H', s.b[k:k+2])[0]
    def contours(s, g):
        b = s.b; l = s.t['loca'][0]
        a, e = struct.unpack('>II', b[l+4*g:l+4*g+8]) if s.longloca else [2*x for x in struct.unpack('>HH', b[l+2*g:l+2*g+4])]
        if a == e: return []
        o = s.t['glyf'][0]+a; nc = struct.unpack('>h', b[o:o+2])[0]; o += 10
        if nc < 0:
            out = []
            while True:
                fl, gi = struct.unpack('>HH', b[o:o+4]); o += 4
                if fl & 1: dx, dy = struct.unpack('>hh', b[o:o+4]); o += 4
                else: dx, dy = struct.unpack('>bb', b[o:o+2]); o += 2
                m = [1, 0, 0, 1]; f = lambda k: struct.unpack('>h', b[k:k+2])[0]/16384
                if fl & 8: m = [f(o), 0, 0, f(o)]; o += 2
                elif fl & 64: m = [f(o), 0, 0, f(o+2)]; o += 4
                elif fl & 128: m = [f(o), f(o+2), f(o+4), f(o+6)]; o += 8
                out += [[(x*m[0]+y*m[2]+dx, x*m[1]+y*m[3]+dy, on) for x, y, on in c] for c in s.contours(gi)]
                if not fl & 32: return out
        ends = struct.unpack('>%dH' % nc, b[o:o+2*nc]); o += 2*nc
        o += 2+struct.unpack('>H', b[o:o+2])[0]; n = ends[-1]+1; fl = []
        while len(fl) < n:
            f = b[o]; o += 1; fl.append(f)
            if f & 8: fl += [f]*b[o]; o += 1
        def co(sh, sm):
            nonlocal o; v = 0; r = []
            for f in fl:
                if f & sh: v += b[o] if f & sm else -b[o]; o += 1
                elif not f & sm: v += struct.unpack('>h', b[o:o+2])[0]; o += 2
                r.append(v)
            return r
        X = co(2, 16); Y = co(4, 32); out = []; p = 0
        for e in ends: out.append([(X[i], Y[i], fl[i] & 1) for i in range(p, e+1)]); p = e+1
        return out
    def width(s, t, size, ls=0):
        return sum(s.adv(s.cmap.get(ord(c), 0))*size/s.upm+ls for c in t)-ls
    def segs(s, t, x, y, size, anchor='start', ls=0):
        """Per character: list of contours, each a list of (p0, ctrl or None, p1)."""
        w = s.width(t, size, ls); x -= {'start': 0, 'middle': w/2, 'end': w}[anchor]; k = size/s.upm; out = []
        for c in t:
            g = s.cmap.get(ord(c), 0); cs = []
            for pts in s.contours(g):
                P = [(x+a*k, y-b*k, on) for a, b, on in pts]; Q = []
                for i, p in enumerate(P):
                    q = P[(i+1) % len(P)]; Q.append(p)
                    if not p[2] and not q[2]: Q.append(((p[0]+q[0])/2, (p[1]+q[1])/2, 1))
                while not Q[0][2]: Q = Q[1:]+Q[:1]
                Q.append(Q[0]); sg = []; i = 0
                while i < len(Q)-1:
                    if Q[i+1][2]: sg.append((Q[i][:2], None, Q[i+1][:2])); i += 1
                    else: sg.append((Q[i][:2], Q[i+1][:2], Q[i+2][:2])); i += 2
                cs.append(sg)
            out.append(cs); x += s.adv(g)*k+ls
        return out
    def path(s, t, x, y, size, anchor='start', ls=0):
        return ''.join(d(c) for ch in s.segs(t, x, y, size, anchor, ls) for c in ch)

def n(v): return ('%.1f' % v).rstrip('0').rstrip('.') if abs(v) > .04 else '0'
def d(sg):
    r = 'M%s %s' % (n(sg[0][0][0]), n(sg[0][0][1]))
    for a, c, b in sg: r += 'L%s %s' % (n(b[0]), n(b[1])) if c is None else 'Q%s %s %s %s' % (n(c[0]), n(c[1]), n(b[0]), n(b[1]))
    return r+'Z'
def flat(sg):
    """Polyline with cumulative length, so a point can be found at any fraction."""
    P = [sg[0][0]]
    for a, c, b in sg:
        if c is None: P.append(b)
        else:
            for i in range(1, 9):
                u = i/8; P.append(tuple((1-u)**2*a[j]+2*u*(1-u)*c[j]+u*u*b[j] for j in (0, 1)))
    L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1]+math.dist(a, b))
    return P, L
def at(fl, u):
    P, L = fl; t = u*L[-1]
    for i in range(1, len(L)):
        if L[i] >= t:
            k = (t-L[i-1])/((L[i]-L[i-1]) or 1); return tuple(P[i-1][j]+k*(P[i][j]-P[i-1][j]) for j in (0, 1))
    return P[-1]
