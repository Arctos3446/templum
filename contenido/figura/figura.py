"""Generador de dibujos de línea: una figura humana de perfil en cualquier postura, con equipo.

La figura mira a la derecha (se puede espejar al final). Cada postura se describe con ángulos absolutos
(grados, 0 = derecha, 90 = abajo). Las partes se dibujan como contornos suaves y las de adelante tapan las
líneas de las de atrás (máscaras SVG), como en un dibujo a mano.
"""
import math
import re

TRAZO = 2.2


def v(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def suma(p, d, k=1.0):
    return (p[0] + d[0] * k, p[1] + d[1] * k)


def catmull(pts, cerrado=True):
    """Curva suave que pasa por los puntos (Catmull-Rom → Bézier cúbica)."""
    n = len(pts)
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in (range(n) if cerrado else range(n - 1)):
        p0 = pts[(i - 1) % n] if (cerrado or i > 0) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (cerrado or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + ("Z" if cerrado else "")


class Seg:
    """Un segmento del cuerpo: sale de A con ángulo `ang` y largo L. El lado anterior está a `g` grados."""

    def __init__(self, A, ang, L, g):
        self.A, self.ang, self.L, self.g = A, ang, L, g
        self.d, self.a = v(ang), v(ang + g)
        self.B = suma(A, self.d, L)

    def p(self, f, w):
        """Punto a la fracción f del largo, desplazado w hacia el lado anterior (negativo = posterior)."""
        return suma(suma(self.A, self.d, f * self.L), self.a, w)

    def contorno(self, ant, post):
        pts = [self.p(f, w) for f, w in ant]
        fin = max(ant[-1][0], post[-1][0])
        pts.append(self.p(fin, (ant[-1][1] - post[-1][1]) / 2 * 0.2) if False else
                   suma(self.p(fin, 0), self.d, (ant[-1][1] + post[-1][1]) / 2 * 0.85))
        pts += [self.p(f, -w) for f, w in reversed(post)]
        ini = min(ant[0][0], post[0][0])
        pts.append(suma(self.p(ini, 0), self.d, -(ant[0][1] + post[0][1]) / 2 * 0.85))
        return catmull(pts)

    def curva(self, *puntos):
        """Línea abierta por puntos (f, w) del segmento."""
        return catmull([self.p(f, w) for f, w in puntos], cerrado=False)


# Medidas del cuerpo (unidades del dibujo; la figura de pie mide unas 185)
L_TORSO, L_CUELLO, L_CABEZA = 54, 7, 23
L_BRAZO, L_ANTEBRAZO, L_MANO = 32, 28, 11
L_MUSLO, L_PIERNA, L_PIE = 47, 45, 22


class Figura:
    def __init__(self, cadera, torso=-90, cuello=None, cabeza=None,
                 brazo_cerca=(90, 90, 90), brazo_lejos=None,
                 pierna_cerca=(90, 90, 0), pierna_lejos=None,
                 desfase_lejos=(-3, -1), mano_abierta=False):
        self.H = cadera
        self.t = torso
        self.cu = torso if cuello is None else cuello
        self.ca = self.cu if cabeza is None else cabeza
        self.bc, self.bl = brazo_cerca, brazo_lejos or brazo_cerca
        self.pc, self.pl = pierna_cerca, pierna_lejos or pierna_cerca
        self.dl = desfase_lejos
        self.T = Seg(cadera, torso, L_TORSO, 90)
        self.S = self.T.p(0.93, -2)  # hombro
        self.C = self.T.p(1.0, -1)  # base del cuello
        self.x = {}

    def _brazo(self, raiz, angs, k=1.0, cerca=True):
        a1, a2, a3 = angs
        br = Seg(raiz, a1, L_BRAZO, -90)
        an = Seg(br.B, a2, L_ANTEBRAZO, -90)
        ma = Seg(an.B, a3, L_MANO, -90)
        partes = [
            br.contorno([(0, 9 * k), (0.4, 8.2 * k), (1, 5.6 * k)], [(0, 9.4 * k), (0.4, 7.8 * k), (1, 5.6 * k)]),
            an.contorno([(0, 5.6 * k), (0.25, 7 * k), (1, 3.9 * k)], [(0, 5.4 * k), (0.3, 6.2 * k), (1, 3.7 * k)]),
            ma.contorno([(0, 3.6), (0.5, 4.6), (1, 3.4)], [(0, 3.6), (0.5, 4.4), (1, 3.4)]),
        ]
        lineas = []
        if cerca:
            # Deltoides y codo
            lineas.append(br.curva((0.55, 8.0 * k), (0.32, 2), (0.42, -7.6 * k)))
            lineas.append(an.curva((0.05, -3.5 * k), (0.18, -4.6 * k)))
        self.x.update({'codo': br.B, 'muneca': an.B, 'mano': ma.p(0.55, 0)} if cerca else
                      {'codo_l': br.B, 'muneca_l': an.B, 'mano_l': ma.p(0.55, 0)})
        return partes, lineas

    def _pierna(self, raiz, angs, k=1.0, cerca=True):
        a1, a2, a3 = angs
        mu = Seg(raiz, a1, L_MUSLO, -90)
        pi = Seg(mu.B, a2, L_PIERNA, -90)
        partes = [
            mu.contorno([(0, 13 * k), (0.35, 12 * k), (0.8, 8.6 * k), (1, 7.4 * k)],
                        [(0, 13 * k), (0.3, 11 * k), (0.8, 8 * k), (1, 7 * k)]),
            pi.contorno([(0, 7.2 * k), (0.3, 6 * k), (0.85, 4 * k), (1, 4 * k)],
                        [(0, 6.8 * k), (0.27, 9.6 * k), (0.6, 6.4 * k), (1, 4.2 * k)]),
        ]
        # Pie: talón detrás del tobillo, punta hacia adelante; n = hacia la planta.
        tob, dp, n = pi.B, v(a3), v(a3 + 90)
        q = lambda f, w: suma(suma(tob, dp, f), n, w)
        partes.append(catmull([q(-4, -3), q(6, -3), q(15, 0.5), q(L_PIE, 3.5), q(20, 6.5), q(5, 7),
                               q(-5, 6), q(-7.5, 1.5)]))
        lineas = [mu.curva((0.52, 12 * k), (0.56, 0), (0.5, -10.5 * k))]  # borde del pantalón corto
        if cerca:
            lineas.append(mu.curva((0.86, 7.5 * k), (0.97, 5), (0.99, 1)))  # rodilla
            lineas.append(pi.curva((0.12, -6.5 * k), (0.3, -5.5 * k), (0.5, -3.5 * k)))  # pantorrilla
        self.x.update({'rodilla': mu.B, 'tobillo': tob, 'punta': q(L_PIE, 5), 'talon': q(-5, 7)} if cerca else
                      {'rodilla_l': mu.B, 'tobillo_l': tob, 'punta_l': q(L_PIE, 5), 'talon_l': q(-5, 7)})
        atras = suma(raiz, mu.d, -7)
        ocultar = [catmull([suma(atras, v(a), 11.5) for a in range(0, 360, 30)])]
        return partes, lineas, ocultar

    def capas(self):
        """Grupos de atrás hacia adelante: (nombre, contornos que tapan, líneas de detalle)."""
        T = self.T
        torso = T.contorno([(-0.06, 12.5), (0.25, 12), (0.5, 13), (0.72, 16.5), (0.9, 14.5), (1.03, 8)],
                           [(-0.15, 11), (-0.02, 16), (0.18, 13.5), (0.45, 12), (0.8, 14.5), (1.0, 11)])
        cu = Seg(self.C, self.cu, L_CUELLO + 5, 90)
        cuello = cu.contorno([(0, 7), (1, 5.6)], [(0, 7.5), (1, 5.8)])
        ca = Seg(cu.p(L_CUELLO / (L_CUELLO + 5), 0), self.ca, L_CABEZA, 90)
        # Cráneo redondo + cara (mandíbula, nariz): se unen como una sola silueta.
        cc = ca.p(0.6, -1.5)
        craneo = catmull([suma(cc, v(a), 11.2) for a in range(0, 360, 30)])
        cara = catmull([ca.p(0.0, 5.5), ca.p(0.08, 8.2), ca.p(0.2, 8.6), ca.p(0.32, 8.4), ca.p(0.42, 9.4),
                        ca.p(0.5, 11), ca.p(0.6, 9.6), ca.p(0.75, 9.4), ca.p(0.75, -3), ca.p(0.2, -4), ca.p(0.0, -5.5)])
        cabeza = [craneo, cara]
        self.x['cabeza'] = ca.B
        detalles = [
            T.curva((0.13, 11.2), (0.17, 0), (0.12, -13)),  # cintura del pantalón
            T.curva((0.6, 13.5), (0.66, 9), (0.8, 4)),  # pectoral
            ca.curva((0.42, -1), (0.47, -3.2), (0.56, -3), (0.55, -0.8)),  # oreja
        ]
        ant = v(self.t + 90)
        dt = v(self.t)
        raiz_bl = suma(suma(self.S, ant, self.dl[0]), dt, self.dl[1])
        raiz_pl = suma(suma(self.H, ant, self.dl[0] + 1), dt, self.dl[1])
        bl, lbl = self._brazo(raiz_bl, self.bl, 0.95, cerca=False)
        pl, lpl, opl = self._pierna(raiz_pl, self.pl, 0.97, cerca=False)
        pc, lpc, opc = self._pierna(T.p(0, 1), self.pc)
        bc, lbc = self._brazo(self.S, self.bc)
        return [('brazo_lejos', bl, lbl), ('pierna_lejos', pl, lpl, opl), ('cuerpo', [torso, cuello] + cabeza, detalles),
                ('pierna_cerca', pc, lpc, opc), ('brazo_cerca', bc, lbc)]


def _bbox(textos):
    nums = [float(x) for t in textos for x in re.findall(r'-?\d+(?:\.\d+)?', t)]
    xs, ys = nums[0::2], nums[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def svg(grupos, caja, espejo=False):
    """grupos: lista de (nombre, contornos, lineas) de atrás hacia adelante. caja: (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = caja
    defs, cuerpo = [], []
    zona = f'x="{x0 - 20:.0f}" y="{y0 - 20:.0f}" width="{x1 - x0 + 40:.0f}" height="{y1 - y0 + 40:.0f}"'
    rect = f'<rect {zona} fill="#fff"/>'
    grupos = [g if len(g) == 4 else (*g, []) for g in grupos]
    for gi, (nombre, contornos, lineas, ocultar) in enumerate(grupos):
        delante = [c for _, cs, _, _ in grupos[gi + 1:] for c in cs]
        for ci, c in enumerate(contornos):
            tapan = delante + ocultar + [x for j, x in enumerate(contornos) if j != ci]
            if tapan:
                mid = f"m{gi}_{ci}"
                defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" {zona}>{rect}'
                            + ''.join(f'<path d="{t}"/>' for t in tapan) + '</mask>')
                cuerpo.append(f'<path d="{c}" mask="url(#{mid})"/>')
            else:
                cuerpo.append(f'<path d="{c}"/>')
        if lineas:
            if delante:
                mid = f"l{gi}"
                defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" {zona}>{rect}'
                            + ''.join(f'<path d="{t}"/>' for t in delante) + '</mask>')
                cuerpo.append(f'<g mask="url(#{mid})">' + ''.join(f'<path d="{l}"/>' for l in lineas) + '</g>')
            else:
                cuerpo += [f'<path d="{l}"/>' for l in lineas]
    tr = f' transform="translate({x0 + x1:.1f} 0) scale(-1 1)"' if espejo else ''
    # En las máscaras, lo negro (relleno por defecto) tapa.
    return (f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{"".join(defs)}</defs>'
            f'<g fill="none" stroke="currentColor" stroke-width="{TRAZO}" stroke-linecap="round" stroke-linejoin="round"{tr}>'
            f'{"".join(cuerpo)}</g></svg>')


def armar(fig, atras=(), adelante=(), entre=None):
    """Une la figura con equipo. atras/adelante: listas de (contornos, lineas).
    entre = {indice_de_grupo: [(contornos, lineas)]} mete equipo justo antes de ese grupo del cuerpo."""
    out = [('eq', c, l) for c, l in atras]
    for i, x in enumerate(fig.capas()):
        for c, l in (entre or {}).get(i, []):
            out.append(('eq', c, l))
        out.append(x)
    out += [('eq', c, l) for c, l in adelante]
    return out


def par(fases, nombre, carpeta='.', margen=8, espejo=False):
    """Escribe nombre-relaxation.svg y nombre-tension.svg con la misma caja (para que no salten al alternar)."""
    todo = [t for g in fases for x in g for t in x[1] + x[2]]
    x0, y0, x1, y1 = _bbox(todo)
    caja = (x0 - margen, y0 - margen, x1 + margen, y1 + margen)
    for g, fase in zip(fases, ['relaxation', 'tension']):
        open(f"{carpeta}/{nombre}-{fase}.svg", 'w').write(svg(g, caja, espejo))
