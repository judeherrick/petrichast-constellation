#!/usr/bin/env python3
"""pocket_dimension_v2.py — CHAMBER SOLID: validated, printable pocket dimension.
Fixes v1: interior cells sat at z=0 (coincident with bottom cap -> zero thickness).
v2 lifts the top by BASE_MM, works in mm, triangulates, exports OBJ + ASCII STL,
and validates manifold edges, winding, degenerate faces, volume, thickness."""
import argparse, json, math, sys
from dataclasses import dataclass
from pathlib import Path

BASE_MM, RELIEF_MM, WIDTH_MM, HEIGHT_MM = 2.0, 6.0, 100.0, 80.0

@dataclass(frozen=True)
class Viewport:
    x_min: float = -2.2; x_max: float = 0.8; y_min: float = -1.2; y_max: float = 1.2
    @property
    def aspect(self): return (self.y_max - self.y_min) / (self.x_max - self.x_min)

def escape(cx, cy, maxiter):
    zx = zy = 0.0
    for i in range(maxiter):
        zx, zy = zx*zx - zy*zy + cx, 2.0*zx*zy + cy
        if zx*zx + zy*zy > 4.0:
            ln = math.log(zx*zx + zy*zy) * 0.5
            return i + 1.0 - math.log(ln / math.log(2.0)) / math.log(2.0)
    return float(maxiter)

def h01(t, maxiter): return 0.0 if t >= maxiter else (t / maxiter) ** 0.5

def grid(w, h, maxiter, v):
    sx = (v.x_max - v.x_min) / w; sy = (v.y_max - v.y_min) / h
    return [[escape(v.x_min + sx*(i+.5), v.y_max - sy*(j+.5), maxiter) for i in range(w)] for j in range(h)]

@dataclass
class Mesh:
    verts: list; tris: list

def build_solid(w, h, maxiter, v, width_mm=WIDTH_MM, height_mm=HEIGHT_MM, base_mm=BASE_MM, relief_mm=RELIEF_MM):
    g = grid(w, h, maxiter, v); verts = []
    for layer, zf in ((0, lambda t: base_mm + h01(t, maxiter)*relief_mm), (1, lambda t: 0.0)):
        for j in range(h):
            y = (0.5 - j/(h-1)) * height_mm
            for i in range(w):
                verts.append(((i/(w-1)-0.5)*width_mm, y, zf(g[j][i])))
    n = w*h
    T = lambda i,j: j*w+i; B = lambda i,j: n+j*w+i
    tris = []
    for j in range(h-1):
        for i in range(w-1):
            a,b,c,d = T(i,j),T(i,j+1),T(i+1,j+1),T(i+1,j); tris += [(a,b,c),(a,c,d)]
            a,b,c,d = B(i,j),B(i+1,j),B(i+1,j+1),B(i,j+1); tris += [(a,b,c),(a,c,d)]
    for i in range(w-1):
        tris += [(T(i,0),T(i+1,0),B(i+1,0)),(T(i,0),B(i+1,0),B(i,0))]
    j = h-1
    for i in range(w-1):
        tris += [(T(i+1,j),T(i,j),B(i,j)),(T(i+1,j),B(i,j),B(i+1,j))]
    for j in range(h-1):
        tris += [(T(0,j+1),T(0,j),B(0,j)),(T(0,j+1),B(0,j),B(0,j+1))]
    i = w-1
    for j in range(h-1):
        tris += [(T(i,j),T(i,j+1),B(i,j+1)),(T(i,j),B(i,j+1),B(i,j))]
    return Mesh(verts, tris)

def _sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def _cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]

def validate(mesh, min_thickness=1.0):
    errs = []; V = mesh.verts
    if not all(all(math.isfinite(c) for c in p) for p in V): errs.append('non-finite vertex')
    if min(p[2] for p in V) < -1e-9: errs.append('below build plate')
    edges = {}; vol = 0.0; degen = 0
    for t in mesh.tris:
        a,b,c = V[t[0]],V[t[1]],V[t[2]]
        n = _cross(_sub(b,a), _sub(c,a)); a2 = math.sqrt(_dot(n,n))
        if a2 < 1e-12: degen += 1
        vol += _dot(a, _cross(b,c)) / 6.0
        for u,vv in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            k = (min(u,vv),max(u,vv)); e = edges.setdefault(k,[0,0]); e[0]+=1; e[1]+= 1 if u<vv else -1
    open_e = sum(1 for e in edges.values() if e[0]==1)
    nonman = sum(1 for e in edges.values() if e[0]>2)
    flip = sum(1 for e in edges.values() if e[0]==2 and e[1]!=0)
    if open_e: errs.append(f'{open_e} open edges')
    if nonman: errs.append(f'{nonman} non-manifold edges')
    if flip: errs.append(f'{flip} flipped edges')
    if degen: errs.append(f'{degen} degenerate triangles')
    if vol <= 0: errs.append('non-positive volume')
    zt = max(p[2] for p in V); zb = min(p[2] for p in V)
    if zt - zb < min_thickness: errs.append('below min thickness')
    return {'valid': not errs, 'errors': errs, 'triangles': len(mesh.tris), 'vertices': len(V),
            'volume_mm3': round(vol,2), 'z_min': round(zb,3), 'z_max': round(zt,3), 'degenerate': degen}

def to_obj(m):
    return '# pocket_dimension v2\n' + ''.join(f'v {x:.4f} {y:.4f} {z:.4f}\n' for x,y,z in m.verts) + ''.join(f'f {a+1} {b+1} {c+1}\n' for a,b,c in m.tris)

def to_stl(m):
    L = ['solid pocket_dimension']; V = m.verts
    for t in m.tris:
        a,b,c = V[t[0]],V[t[1]],V[t[2]]; n = _cross(_sub(b,a),_sub(c,a)); l = math.sqrt(_dot(n,n)) or 1.0
        L += [f'  facet normal {n[0]/l:.4f} {n[1]/l:.4f} {n[2]/l:.4f}', '    outer loop']
        L += [f'      vertex {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}' for p in (a,b,c)]
        L += ['    endloop', '  endfacet']
    L.append('endsolid pocket_dimension'); return '\n'.join(L)+'\n'

def run_tests():
    ok = True
    def t(name, cond, d=''):
        nonlocal ok; print(f"  [{'OK' if cond else 'FAIL'}] {name}{(' — '+str(d)) if d else ''}"); ok = ok and cond
    print('-- POCKET DIMENSION v2 TESTS --')
    v = Viewport(); m = build_solid(12, 9, 16, v); r = validate(m)
    t('mandelbrot heightmap is valid manifold solid', r['valid'], r['errors'])
    t('positive volume', r['volume_mm3'] > 0, r['volume_mm3'])
    t('no degenerate triangles', r['degenerate'] == 0)
    t('top above base (min thickness)', r['z_min'] >= 0 and r['z_max'] >= BASE_MM, f"z {r['z_min']}..{r['z_max']}")
    t('no open edges', not any('open' in e for e in r['errors']))
    t('no flipped winding', not any('flipped' in e for e in r['errors']))
    r2 = validate(build_solid(6, 5, 4, v, relief_mm=0.0))
    t('flat plate (zero relief) is still a solid', r2['valid'], r2['errors'])
    rb = validate(Mesh(list(m.verts), list(m.tris[:-1])))
    t('validator catches a broken mesh', not rb['valid'] and any('open' in e for e in rb['errors']))
    t('OBJ export complete', to_obj(m).count('\nv ') == len(m.verts) and to_obj(m).count('\nf ') == len(m.tris))
    s = to_stl(m); t('STL export well formed', s.startswith('solid') and s.count('facet normal') == len(m.tris) and s.rstrip().endswith('endsolid pocket_dimension'))
    t('mm width honoured', abs((max(p[0] for p in m.verts)-min(p[0] for p in m.verts)) - WIDTH_MM) < 1e-6)
    print('-- Results:', 'ALL PASS --' if ok else 'FAILURES --'); return 0 if ok else 1

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', nargs='?', default='all'); ap.add_argument('--out', default='pocket_dimension_out'); ap.add_argument('--width', type=int, default=96); ap.add_argument('--test', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'test' or a.test: sys.exit(run_tests())
    out = Path(a.out); out.mkdir(exist_ok=True); w = a.width; h = max(2, round(w*Viewport().aspect))
    m = build_solid(w, h, 128, Viewport()); r = validate(m)
    (out/'pocket_dimension.obj').write_text(to_obj(m)); (out/'pocket_dimension.stl').write_text(to_stl(m)); (out/'validation.json').write_text(json.dumps(r, indent=2))
    print(json.dumps(r, indent=2)); sys.exit(0 if r['valid'] else 1)
