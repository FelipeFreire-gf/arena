"""Modelo da placa unificadora (placa universal 7x9 cm, furos de 2,54 mm).

Grade: colunas c = 0..NC-1 (esquerda→direita), linhas r = 0..NR-1 (cima→baixo).
Tudo em "furos"; 1 furo = 2,54 mm.
"""
import math

P = 2.54
NC, NR = 30, 24                 # furos da placa 70 x 90 mm (24 x 30)
BW, BH = 90.0, 70.0             # placa (mm), deitada
X0 = (BW - (NC - 1) * P) / 2    # posição do furo (0,0) em mm
Y0 = (BH - (NR - 1) * P) / 2


def hole_mm(c, r):
    return (X0 + c * P, Y0 + r * P)


def rot(dx, dy, a):
    """Rotação no sentido do KiCad (anti-horário na tela, y para baixo)."""
    a %= 360
    if a == 0:
        return dx, dy
    if a == 90:
        return dy, -dx
    if a == 180:
        return -dx, -dy
    if a == 270:
        return -dy, dx
    raise ValueError(a)


# ------------------------------------------------------------------ footprints
# pads: lista (dx, dy, numero) em furos; body: ("rect", x1, y1, x2, y2) ou ("circ", cx, cy, r)
FP = {}


def fp(name, pads, body, desc, kind="generic", extra=None):
    FP[name] = dict(pads=pads, body=body, desc=desc, kind=kind, extra=extra or {})


def kf301(n):
    fp(f"KF301-{n}P", [(2 * i, 0, str(i + 1)) for i in range(n)],
       ("rect", -1.0, -1.7, 2 * (n - 1) + 1.0, 1.2),
       f"Borne de parafuso KF301 {n} vias, passo 5,08 mm (fio entra pelo lado -y)", "borne")


def kf128(n):
    fp(f"KF128-{n}P", [(i, 0, str(i + 1)) for i in range(n)],
       ("rect", -0.5, -1.5, n - 0.5, 1.0),
       f"Borne de parafuso KF128 {n} vias, passo 2,54 mm (fio entra pelo lado -y)", "borne")


for n in (2, 3, 4):
    kf301(n)
for n in (6, 10):
    kf128(n)

fp("BLX-A_5x20", [(0, 0, "1"), (9, 0, "2")], ("rect", -1.0, -1.9, 10.0, 1.9),
   "Porta-fusível BLX-A 5x20 mm de PCI (28 x 9,7 mm, máx. 6,3 A) — conferir passo dos pinos", "fusivel")
fp("ATO_PCB", [(0, -1, "1"), (0, 1, "1"), (5, -1, "2"), (5, 1, "2")], ("rect", -2.0, -1.6, 7.0, 1.6),
   "Porta-fusível de lâmina ATO/ATC para PCI, 4 pinos (conferir com a peça)", "fusivel")
fp("R_Axial_P10.16", [(0, 0, "1"), (4, 0, "2")], ("rect", 0.8, -0.45, 3.2, 0.45),
   "Resistor 1/4 W axial, passo 10,16 mm", "res")
fp("D_DO-35_P10.16", [(0, 0, "1"), (4, 0, "2")], ("rect", 1.1, -0.4, 2.9, 0.4),
   "Diodo DO-35 (1N4148), passo 10,16 mm (pino 1 = anodo, 2 = catodo)", "diodo")
fp("D_DO-201AD_P15.24", [(0, 0, "1"), (6, 0, "2")], ("rect", 1.0, -1.05, 5.0, 1.05),
   "Diodo DO-201AD (SB540), passo 15,24 mm (pino 1 = anodo, 2 = catodo)", "diodo")
fp("L_Radial_D12_P5.08", [(0, 0, "1"), (2, 0, "2")], ("circ", 1.0, 0.0, 2.35),
   "Indutor radial Ø12 mm, passo 5,08 mm (ajustar ao indutor real)", "ind")
fp("CP_Radial_D10_P5.08", [(0, 0, "1"), (2, 0, "2")], ("circ", 1.0, 0.0, 1.97),
   "Capacitor eletrolítico Ø10 mm, passo 5,08 mm (pino 1 = +)", "cap_e")
fp("C_Disc_P5.08", [(0, 0, "1"), (2, 0, "2")], ("rect", 0.35, -0.55, 1.65, 0.55),
   "Capacitor cerâmico, passo 5,08 mm", "cap")
fp("C_Disc_P7.62", [(0, 0, "1"), (3, 0, "2")], ("rect", 0.8, -0.55, 2.2, 0.55),
   "Capacitor cerâmico, terminais abertos para 7,62 mm", "cap")

# ------------------------------------------------------------------ componentes
COMP = []   # dict(ref, fp, at=(c,r), rot, value, nets={pad: net}, label)


def comp(ref, fpn, at, rot_, value, nets, label=None, pinlabels=None):
    COMP.append(dict(ref=ref, fp=fpn, at=at, rot=rot_, value=value, nets=nets, label=label or value,
                     pinlabels=pinlabels or {}))


def terminal(ref, edge, start, pins, title):
    """pins: lista (rede, rótulo) na ordem de leitura (top: esq→dir; right: cima→baixo;
    bottom: esq→dir; left: cima→baixo). start = furo do primeiro pino nessa ordem."""
    n = len(pins)
    big = edge != "bottom"
    step = 2 if big else 1
    name = f"KF301-{n}P" if big else f"KF128-{n}P"
    c, r = start
    if edge == "top":
        at, a, order = (c, r), 0, pins
    elif edge == "right":
        at, a, order = (c, r), 270, pins
    elif edge == "bottom":      # rot 180: pino 1 fica à direita
        at, a, order = (c + step * (n - 1), r), 180, list(reversed(pins))
    elif edge == "left":        # rot 90: pino 1 fica embaixo
        at, a, order = (c, r + step * (n - 1)), 90, list(reversed(pins))
    nets = {str(i + 1): order[i][0] for i in range(n)}
    pl = {str(i + 1): order[i][1] for i in range(n)}
    comp(ref, name, at, a, title, nets, title, pl)
    COMP[-1]["edge"] = edge


def pads_of(cp):
    out = []
    X, Y = cp["at"]
    for dx, dy, num in FP[cp["fp"]]["pads"]:
        rx, ry = rot(dx, dy, cp["rot"])
        out.append((X + rx, Y + ry, num, cp["nets"].get(num, "")))
    return out


def body_of(cp):
    b = FP[cp["fp"]]["body"]
    X, Y = cp["at"]
    if b[0] == "rect":
        p1 = rot(b[1], b[2], cp["rot"])
        p2 = rot(b[3], b[4], cp["rot"])
        return ("rect", X + min(p1[0], p2[0]), Y + min(p1[1], p2[1]), X + max(p1[0], p2[0]),
                Y + max(p1[1], p2[1]))
    cx, cy = rot(b[1], b[2], cp["rot"])
    return ("circ", X + cx, Y + cy, b[3])


def in_body(bd, x, y, m=0.0):
    if bd[0] == "rect":
        return bd[1] - m < x < bd[3] + m and bd[2] - m < y < bd[4] + m
    return (x - bd[1]) ** 2 + (y - bd[2]) ** 2 < (bd[3] + m) ** 2


# ------------------------------------------------------------------ ligações
TR = []   # dict(layer "B"/"F", net, pts=[(c,r)...], w=mm)


def b(net, *pts, w=0.8):
    TR.append(dict(layer="B", net=net, pts=[tuple(p) for p in pts], w=w))


def j(net, *pts, w=0.6, desc=""):
    TR.append(dict(layer="F", net=net, pts=[tuple(p) for p in pts], w=w, desc=desc))


def seg_holes(a, c):
    (x1, y1), (x2, y2) = a, c
    if x1 != x2 and y1 != y2:
        raise ValueError(f"segmento não ortogonal {a}->{c}")
    n = max(abs(x2 - x1), abs(y2 - y1))
    sx = (x2 > x1) - (x2 < x1)
    sy = (y2 > y1) - (y2 < y1)
    return [(x1 + sx * i, y1 + sy * i) for i in range(n + 1)]


# ------------------------------------------------------------------ verificação
def check(verbose=True):
    errs = []
    pad = {}
    for cp in COMP:
        for x, y, num, net in pads_of(cp):
            if not (0 <= x < NC and 0 <= y < NR):
                errs.append(f"{cp['ref']}.{num} fora da placa ({x},{y})")
            if (x, y) in pad:
                errs.append(f"furo ({x},{y}) com dois pinos: {pad[(x, y)][0]} e {cp['ref']}")
            pad[(x, y)] = (cp["ref"], num, net)
    # corpos x pinos / corpos x corpos
    bodies = [(cp["ref"], body_of(cp)) for cp in COMP]
    for ref, bd in bodies:
        for (x, y), (r2, num, net) in pad.items():
            if r2 != ref and in_body(bd, x, y, -0.05):
                errs.append(f"pino {r2}.{num} ({x},{y}) embaixo do corpo de {ref}")
    for i in range(len(bodies)):
        for k in range(i + 1, len(bodies)):
            r1, b1 = bodies[i]
            r2, b2 = bodies[k]
            hit = False
            for sx in range(-8, NC * 4 + 8):
                for sy in range(-8, NR * 4 + 8):
                    x, y = sx / 4, sy / 4
                    if in_body(b1, x, y, -0.02) and in_body(b2, x, y, -0.02):
                        hit = True
                        break
                if hit:
                    break
            if hit:
                errs.append(f"corpos de {r1} e {r2} se sobrepõem")
    # trilhas de baixo
    bh = {}
    for t in TR:
        if t["layer"] != "B":
            continue
        for a, c in zip(t["pts"], t["pts"][1:]):
            for h in seg_holes(a, c):
                bh.setdefault(h, set()).add(t["net"])
    for h, nets in bh.items():
        if len(nets) > 1:
            errs.append(f"CURTO no furo {h}: {sorted(nets)}")
        if h in pad and pad[h][2] not in nets:
            errs.append(f"trilha {sorted(nets)} passa no pino {pad[h][0]}.{pad[h][1]} ({pad[h][2]}) em {h}")
        if not (0 <= h[0] < NC and 0 <= h[1] < NR):
            errs.append(f"trilha fora da placa em {h}")
    # jumpers
    for t in TR:
        if t["layer"] != "F":
            continue
        for e in (t["pts"][0], t["pts"][-1]):
            if e in pad:
                errs.append(f"jumper {t['net']} termina no pino {pad[e][0]} {e}")
            elif t["net"] not in bh.get(e, set()):
                errs.append(f"jumper {t['net']} em {e} sem trilha da mesma rede embaixo")
            for ref, bd in bodies:
                if in_body(bd, e[0], e[1], -0.05):
                    errs.append(f"jumper {t['net']} em {e} embaixo de {ref}")
    # conectividade
    parent = {}

    def f(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def u(a, c):
        parent[f(a)] = f(c)

    for t in TR:
        pts = t["pts"]
        if t["layer"] == "B":
            for a, c in zip(pts, pts[1:]):
                hs = seg_holes(a, c)
                for h1, h2 in zip(hs, hs[1:]):
                    u(h1, h2)
        else:
            u(pts[0], pts[-1])
    for cp in COMP:                      # pinos com mesmo número = mesmo terminal
        grp = {}
        for x, y, num, net in pads_of(cp):
            grp.setdefault(num, []).append((x, y))
        for hs in grp.values():
            for h in hs[1:]:
                u(hs[0], h)
    nets = {}
    for h, (ref, num, net) in pad.items():
        if net:
            nets.setdefault(net, []).append((h, f"{ref}.{num}"))
    for net, lst in nets.items():
        roots = {}
        for h, name in lst:
            roots.setdefault(f(h), []).append(name)
        if len(roots) > 1:
            errs.append(f"rede {net} dividida em {len(roots)} partes: " +
                        " | ".join(",".join(v) for v in roots.values()))
    # pinos de redes diferentes ligados
    rootnet = {}
    for h, (ref, num, net) in pad.items():
        if not net:
            continue
        r_ = f(h)
        if r_ in rootnet and rootnet[r_] != net:
            errs.append(f"CURTO entre {rootnet[r_]} e {net} (em {ref}.{num})")
        rootnet.setdefault(r_, net)
    if verbose:
        print(f"{len(COMP)} componentes, {len(TR)} ligações, {len(errs)} problemas")
        for e in errs:
            print("  -", e)
    return errs
