#!/usr/bin/env python3
"""Gera o projeto KiCad (esquemático hierárquico em folhas A4) do robô 4WD do TCC — revisão 2.6.

Saída: robo4wd.kicad_sch (raiz) + 5 folhas filhas, robo4wd.kicad_pro, tcc.kicad_sym, sym-lib-table
Coordenadas em "unidades de grade" (gu = 2,54 mm), y para baixo (como no Eeschema).
"""
import json
import uuid as _uuid

G = 2.54
PROJ = "placa_unificadora"
LIB = "placa"
ROOT_UUID = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "placa-unificadora-root"))
_n = 0


def U():
    global _n
    _n += 1
    return str(_uuid.uuid5(_uuid.NAMESPACE_DNS, f"placa-unificadora-{_n}"))


def mm(v):
    return round(v * G, 4)


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


FONT = "(effects (font (size 1.27 1.27)))"
FONT_HIDE = "(effects (font (size 1.27 1.27)) hide)"

# =============================================================== símbolos (biblioteca)
SYMS = {}      # nome -> texto do símbolo (sem prefixo)
PINS = {}      # nome -> {nome_pino: (dx_gu, dy_gu, numero)}  (dy para baixo)


def _props(ref, val, ref_at=(0, 0), val_at=(0, 0), hide_ref=False, hide_val=False):
    r = f'(property "Reference" {q(ref)} (at {ref_at[0]} {ref_at[1]} 0) {FONT_HIDE if hide_ref else FONT})'
    v = f'(property "Value" {q(val)} (at {val_at[0]} {val_at[1]} 0) {FONT_HIDE if hide_val else FONT})'
    f = f'(property "Footprint" "" (at 0 0 0) {FONT_HIDE})'
    d = f'(property "Datasheet" "~" (at 0 0 0) {FONT_HIDE})'
    return r + v + f + d


def stroke(w=0.254):
    return f"(stroke (width {w}) (type default))"


def poly(pts, w=0.254, fill="none"):
    p = " ".join(f"(xy {x} {y})" for x, y in pts)
    return f"(polyline (pts {p}) {stroke(w)} (fill (type {fill})))"


def rect(x1, y1, x2, y2, w=0.254, fill="background"):
    return f"(rectangle (start {x1} {y1}) (end {x2} {y2}) {stroke(w)} (fill (type {fill})))"


def circ(x, y, r, w=0.254, fill="none"):
    return f"(circle (center {x} {y}) (radius {r}) {stroke(w)} (fill (type {fill})))"


def arc(s, m, e, w=0.254):
    return f"(arc (start {s[0]} {s[1]}) (mid {m[0]} {m[1]}) (end {e[0]} {e[1]}) {stroke(w)} (fill (type none)))"


def gtext(t, x, y, size=1.27):
    return f"(text {q(t)} (at {x} {y} 0) (effects (font (size {size} {size}))))"


def pin(name, num, x, y, ang, length, kind="passive", hide=False):
    h = " hide" if hide else ""
    return (f'(pin {kind} line (at {x} {y} {ang}) (length {length}){h} '
            f'(name {q(name)} {FONT}) (number {q(str(num))} {FONT}))')


def defsym(name, body, pins, pinmap, power=False, show_names=True, show_numbers=False,
           ref="U", val=""):
    flags = ""
    if power:
        flags += "(power) "
    if not show_numbers:
        flags += "(pin_numbers hide) "
    flags += "(pin_names (offset 0.508)) " if show_names else "(pin_names (offset 0) hide) "
    s = (f'(symbol {q(name)} {flags}(in_bom {"no" if power else "yes"}) (on_board {"no" if power else "yes"}) '
         + _props(ref, val or name, hide_ref=power, hide_val=False)
         + f'(symbol {q(name + "_0_1")} {" ".join(body)}) '
         + f'(symbol {q(name + "_1_1")} {" ".join(pins)}))')
    SYMS[name] = s
    PINS[name] = pinmap


def box(name, left=(), right=(), w=6, top=(), bottom=(), ref="U"):
    """Caixa com pinos à esquerda/direita (linhas de 1 gu a partir de y=0) e em cima/embaixo.
    top/bottom: lista de (nome, dx_gu)."""
    n = max(len(left), len(right), 1)
    W = w * G
    body = [rect(-W / 2, G, W / 2, -n * G)]
    pins, pm, k = [], {}, 1
    for i, nm in enumerate(left):
        if nm is None:
            continue
        pins.append(pin(nm, k, -W / 2 - G, -i * G, 0, G))
        pm[nm] = (-w / 2 - 1, i, k)
        k += 1
    for i, nm in enumerate(right):
        if nm is None:
            continue
        pins.append(pin(nm, k, W / 2 + G, -i * G, 180, G))
        pm[nm] = (w / 2 + 1, i, k)
        k += 1
    for nm, dx in top:
        pins.append(pin(nm, k, dx * G, 2 * G, 270, G))
        pm[nm] = (dx, -2, k)
        k += 1
    for nm, dx in bottom:
        pins.append(pin(nm, k, dx * G, -(n + 1) * G, 90, G))
        pm[nm] = (dx, n + 1, k)
        k += 1
    defsym(name, body, pins, pm, ref=ref)


def two_pin(name, body, vertical, l1, l2, n1="1", n2="2", ref="X", names=("1", "2"), show_names=False):
    if vertical:   # pino 1 em cima
        pins = [pin(names[0], n1, 0, 2 * G, 270, l1), pin(names[1], n2, 0, -2 * G, 90, l2)]
        pm = {names[0]: (0, -2, n1), names[1]: (0, 2, n2)}
    else:          # pino 1 à esquerda
        pins = [pin(names[0], n1, -2 * G, 0, 0, l1), pin(names[1], n2, 2 * G, 0, 180, l2)]
        pm = {names[0]: (-2, 0, n1), names[1]: (2, 0, n2)}
    defsym(name, body, pins, pm, show_names=show_names, ref=ref)


# --- passivos
two_pin("R_V", [rect(-1.016, 2.54, 1.016, -2.54, fill="none")], True, G, G, ref="R")
two_pin("R_H", [rect(-2.54, 1.016, 2.54, -1.016, fill="none")], False, G, G, ref="R")
two_pin("C_V", [poly([(-2.032, 0.762), (2.032, 0.762)], 0.508), poly([(-2.032, -0.762), (2.032, -0.762)], 0.508)],
        True, 4.318, 4.318, ref="C")
two_pin("CP_V", [poly([(-2.032, 0.762), (2.032, 0.762)], 0.508),
                 arc((-2.032, -1.524), (0, -0.762), (2.032, -1.524), 0.508), gtext("+", -1.778, 1.778)],
        True, 4.318, 4.318, ref="C", names=("+", "-"))
two_pin("CP_H", [poly([(-0.762, 2.032), (-0.762, -2.032)], 0.508),
                 arc((1.524, 2.032), (0.762, 0), (1.524, -2.032), 0.508), gtext("+", -1.778, 1.778)],
        False, 4.318, 4.318, ref="C", names=("+", "-"))
two_pin("L_H", [arc((-2.54, 0), (-1.905, 0.635), (-1.27, 0)), arc((-1.27, 0), (-0.635, 0.635), (0, 0)),
                arc((0, 0), (0.635, 0.635), (1.27, 0)), arc((1.27, 0), (1.905, 0.635), (2.54, 0))],
        False, G, G, ref="L")
two_pin("F_H", [rect(-2.54, 0.762, 2.54, -0.762, fill="none"), poly([(-2.54, 0), (2.54, 0)], 0.15)],
        False, G, G, ref="F")
two_pin("D_H", [poly([(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)], fill="none"),
                poly([(1.27, 1.27), (1.27, -1.27)])], False, 3.81, 3.81, ref="D", names=("A", "K"))
two_pin("D_V", [poly([(-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)], fill="none"),
                poly([(-1.27, 1.27), (1.27, 1.27)])], True, 3.81, 3.81, ref="D", names=("K", "A"))
two_pin("SW_H", [circ(-2.032, 0, 0.508), circ(2.032, 0, 0.508), poly([(-1.651, 0.381), (2.286, 1.905)])],
        False, G, G, ref="SW")
two_pin("BAT_V", [poly([(-2.54, 1.27), (2.54, 1.27)]), poly([(-1.27, 0.508), (1.27, 0.508)], 0.508),
                  poly([(-2.54, -0.508), (2.54, -0.508)]), poly([(-1.27, -1.27), (1.27, -1.27)], 0.508),
                  gtext("+", -2.032, 2.286)], True, 3.81, 3.81, ref="BT", names=("+", "-"))
two_pin("BZ_V", [circ(0, 0, 2.54), gtext("BZ", 0, 0)], True, G, G, ref="BZ", names=("+", "-"))

# --- transistor NPN (B à esquerda, C em cima, E embaixo)
defsym("NPN", [circ(0.635, 0, 2.794), poly([(-0.635, 1.905), (-0.635, -1.905)], 0.508),
               poly([(-0.635, 0.635), (2.54, 2.54)]), poly([(-0.635, -0.635), (2.54, -2.54)]),
               poly([(1.27, -1.778), (1.778, -1.27), (2.286, -2.286), (1.27, -1.778)], fill="outline")],
       [pin("B", 1, -5.08, 0, 0, 4.445), pin("C", 2, 2.54, 5.08, 270, G), pin("E", 3, 2.54, -5.08, 90, G)],
       {"B": (-2, 0, 1), "C": (1, -2, 2), "E": (1, 2, 3)}, show_names=False, ref="Q")

# --- símbolos de alimentação
def defrail(name):
    if name not in SYMS:
        defsym(name, [poly([(0, 0), (0, 1.27)]), poly([(-0.762, 0.762), (0, 1.524), (0.762, 0.762)])],
               [pin(name, 1, 0, 0, 90, 0, kind="power_in", hide=True)], {"P": (0, 0, 1)}, power=True,
               ref="#PWR", val=name)


defsym("GND", [poly([(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)])],
       [pin("GND", 1, 0, 0, 270, 0, kind="power_in", hide=True)], {"P": (0, 0, 1)}, power=True, ref="#PWR")
defsym("PWR_FLAG", [poly([(0, 0), (0, 1.27), (-1.016, 1.905), (0, 2.54), (1.016, 1.905), (0, 1.27)])],
       [pin("pwr", 1, 0, 0, 90, 0, kind="power_out", hide=True)], {"P": (0, 0, 1)}, power=True, ref="#FLG")


# =============================================================== estado da folha atual
items = []          # elementos soltos (fios, rótulos, textos...)
symbols = []        # instâncias
WIRES = []
POINTS = set()
USED = set()        # símbolos de biblioteca usados na folha
refcount = {}
OX = OY = 0         # deslocamento (gu) aplicado ao bloco atual
CUR_PATH = f"/{ROOT_UUID}"
SHEETS = []         # (nome, arquivo, uuid_folha, página, descrição)


def mx(v):
    return round((v + OX) * G, 4)


def my(v):
    return round((v + OY) * G, 4)


class Inst:
    def __init__(self, lib, X, Y, ref, val):
        self.lib, self.X, self.Y, self.ref, self.val = lib, X, Y, ref, val

    def p(self, name):
        dx, dy, _ = PINS[self.lib][name]
        return (self.X + dx, self.Y + dy)


SYMREG = {}   # ref -> dict(path, uuid, footprint, value)


def place(lib, X, Y, ref, val, ref_at=None, val_at=None, hide_val=False, hide_ref=False, just="center",
          footprint=""):
    """ref_at/val_at em gu absolutos (x, y)."""
    inst = Inst(lib, X, Y, ref, val)
    USED.add(lib)
    pm = PINS[lib]
    for nm in pm:
        POINTS.add(inst.p(nm))
    pins_txt = " ".join(f'(pin {q(str(v[2]))} (uuid {U()}))' for v in pm.values())
    ra = ref_at or (X, Y - 2)
    va = val_at or (X, Y - 1.3)
    jj = "" if just == "center" else f" (justify {just})"

    def eff(hide):
        return f'(effects (font (size 1.27 1.27)){jj}{" hide" if hide else ""})'
    su = U()
    if not ref.startswith("#"):
        SYMREG[ref] = dict(path=CUR_PATH, uuid=su, footprint=footprint, value=val)
    s = (f'(symbol (lib_id {q(LIB + ":" + lib)}) (at {mx(X)} {my(Y)} 0) (unit 1) (in_bom yes) (on_board yes) '
         f'(dnp no) (uuid {su}) '
         f'(property "Reference" {q(ref)} (at {mx(ra[0])} {my(ra[1])} 0) {eff(hide_ref)}) '
         f'(property "Value" {q(val)} (at {mx(va[0])} {my(va[1])} 0) {eff(hide_val)}) '
         f'(property "Footprint" {q(footprint)} (at {mx(X)} {my(Y)} 0) {FONT_HIDE}) '
         f'(property "Datasheet" "~" (at {mx(X)} {my(Y)} 0) {FONT_HIDE}) '
         f'{pins_txt} '
         f'(instances (project {q(PROJ)} (path {q(CUR_PATH)} (reference {q(ref)}) (unit 1)))))')
    symbols.append(s)
    return inst


def nref(prefix):
    refcount[prefix] = refcount.get(prefix, 0) + 1
    return f"{prefix}{refcount[prefix]:02d}" if prefix.startswith("#") else f"{prefix}{refcount[prefix]}"


def wire(*pts):
    for a, b in zip(pts, pts[1:]):
        WIRES.append((tuple(a), tuple(b)))
        POINTS.add(tuple(a))
        POINTS.add(tuple(b))


def emit_wires():
    """Quebra cada segmento nos pontos (pinos, pontas de fio, junções, rótulos) que caem no meio dele."""
    for a, b in WIRES:
        cuts = [a, b]
        for p in POINTS:
            if p in (a, b):
                continue
            if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                cuts.append(p)
            elif a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                cuts.append(p)
        cuts = sorted(set(cuts), key=lambda p: (p[0], p[1]))
        for c, d in zip(cuts, cuts[1:]):
            items.append(f"(wire (pts (xy {mx(c[0])} {my(c[1])}) (xy {mx(d[0])} {my(d[1])})) "
                         f"(stroke (width 0) (type default)) (uuid {U()}))")
    WIRES.clear()


def offset(ox, oy):
    """Fecha o bloco anterior e passa a desenhar o próximo deslocado de (ox, oy) gu."""
    global OX, OY
    emit_wires()
    POINTS.clear()
    OX, OY = ox, oy


def junc(x, y):
    POINTS.add((x, y))
    items.append(f"(junction (at {mx(x)} {my(y)}) (diameter 0) (color 0 0 0 0) (uuid {U()}))")


def nc(pt):
    items.append(f"(no_connect (at {mx(pt[0])} {my(pt[1])}) (uuid {U()}))")


def glabel(name, x, y, side="right", shape="passive"):
    """side: para onde o rótulo se estende a partir do ponto de ligação."""
    POINTS.add((x, y))
    ang, just = (0, "left") if side == "right" else (180, "right")
    items.append(f'(global_label {q(name)} (shape {shape}) (at {mx(x)} {my(y)} {ang}) (fields_autoplaced) '
                 f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}) '
                 f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {mx(x)} {my(y)} 0) {FONT_HIDE}))')


def stub_label(pt, name, dx):
    """Fio curto horizontal a partir de um pino e rótulo global na ponta."""
    end = (pt[0] + dx, pt[1])
    wire(pt, end)
    glabel(name, end[0], end[1], "right" if dx > 0 else "left")


def text(t, x, y, size=1.27, bold=False, just="left"):
    b = " bold" if bold else ""
    items.append(f'(text {q(t)} (at {mx(x)} {my(y)} 0) (effects (font (size {size} {size}){b}) '
                 f'(justify {just} bottom)) (uuid {U()}))')


def frame(x1, y1, x2, y2, title):
    items.append(f"(rectangle (start {mx(x1)} {my(y1)}) (end {mx(x2)} {my(y2)}) "
                 f"(stroke (width 0.35) (type default)) (fill (type none)) (uuid {U()}))")
    text(title, x1 + 0.8, y1 + 1.6, 2.0, True)


def gline(pts, w=0.3, typ="default"):
    p = " ".join(f"(xy {mx(x)} {my(y)})" for x, y in pts)
    items.append(f"(polyline (pts {p}) (stroke (width {w}) (type {typ})) (uuid {U()}))")


def arrow(*pts, w=0.4):
    gline(pts, w)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    sx = (x2 > x1) - (x2 < x1)
    sy = (y2 > y1) - (y2 < y1)
    a, b = 0.7, 0.4
    if sx:
        gline([(x2 - a * sx, y2 - b), (x2, y2), (x2 - a * sx, y2 + b)], w)
    else:
        gline([(x2 - b, y2 - a * sy), (x2, y2), (x2 + b, y2 - a * sy)], w)


def table(x, y, cols, rows, dy=1.5, head=True):
    """cols: posições x (gu, relativas a x) de cada coluna; rows: listas de textos."""
    for i, row in enumerate(rows):
        for cx, t in zip(cols, row):
            if t:
                text(t, x + cx, y + i * dy, bold=(head and i == 0))


def rail(name, x, y):
    defrail(name)
    place(name, x, y, nref("#PWR"), name, ref_at=(x, y), val_at=(x, y - 1.4), hide_ref=True)


def gnd(x, y):
    place("GND", x, y, nref("#PWR"), "GND", ref_at=(x, y), val_at=(x, y + 1.6), hide_val=True, hide_ref=True)


def flag(x, y):
    place("PWR_FLAG", x, y, nref("#FLG"), "PWR_FLAG", ref_at=(x, y), val_at=(x, y - 1.8), hide_val=True,
          hide_ref=True)


def switch(x, y, ref, val):
    return place("SW_H", x, y, ref, val, ref_at=(x, y + 1.5), val_at=(x, y + 2.4))


def passive_v(lib, x, y, ref, val):
    return place(lib, x, y, ref, val, ref_at=(x + 1.2, y - 0.3), val_at=(x + 1.2, y + 0.6), just="left")


def passive_h(lib, x, y, ref, val):
    return place(lib, x, y, ref, val, ref_at=(x, y - 1.8), val_at=(x, y - 1.1))


# --------------------------------------------------------------- arquivos de folha
def title_block(titulo):
    return (f'(title_block (title {q(titulo)}) (date "2026-12-08") (rev "1") '
            '(company "FCTE – UnB · TCC Engenharia de Software") '
            '(comment 1 "Autor: Felipe das Neves Freire") '
            '(comment 2 "Robô 4WD — placa unificadora (placa universal 7x9 cm)"))')


def write_sch(fname, file_uuid, titulo, tail=""):
    lib_syms = " ".join(SYMS[n].replace(f'(symbol {q(n)} ', f'(symbol {q(LIB + ":" + n)} ', 1)
                        for n in SYMS if n in USED)
    sch = (f'(kicad_sch (version 20230121) (generator eeschema) (uuid {file_uuid}) (paper "A4") '
           f'{title_block(titulo)} (lib_symbols {lib_syms}) ' + " ".join(items) + " " + " ".join(symbols) +
           f" {tail})")
    open(fname, "w").write(sch)


def begin_sheet(nome, fname, desc):
    global CUR_PATH, OX, OY
    items.clear(); symbols.clear(); WIRES.clear(); POINTS.clear(); USED.clear()
    OX = OY = 0
    su = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "placa-unificadora-sheet-" + fname))
    CUR_PATH = f"/{ROOT_UUID}/{su}"
    SHEETS.append((nome, fname, su, len(SHEETS) + 2, desc))


def end_sheet():
    nome, fname, su, page, _ = SHEETS[-1]
    offset(0, 0)
    fu = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "placa-unificadora-file-" + fname))
    write_sch(fname, fu, f"Placa unificadora — {nome}")
    print(f"  pág. {page}: {fname}: {len(symbols)} símbolos, {len(items)} itens")


