#!/usr/bin/env python3
"""Gera o projeto KiCad (esquemático hierárquico em folhas A4) do robô 4WD do TCC — revisão 2.6.

Saída: robo4wd.kicad_sch (raiz) + 5 folhas filhas, robo4wd.kicad_pro, tcc.kicad_sym, sym-lib-table
Coordenadas em "unidades de grade" (gu = 2,54 mm), y para baixo (como no Eeschema).
"""
import json
import uuid as _uuid

G = 2.54
PROJ = "robo4wd"
LIB = "tcc"
ROOT_UUID = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "robo4wd-root"))
_n = 0


def U():
    global _n
    _n += 1
    return str(_uuid.uuid5(_uuid.NAMESPACE_DNS, f"robo4wd-{_n}"))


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

# --- módulos
box("RELE_30A", left=["COM"], right=["NO", None, "NC", None], w=6,
    bottom=[("DC+", -2), ("IN", 0), ("DC-", 2)], ref="K")
box("MD10C", left=[None, None, "DIR", "PWM", "GND"], right=[None, None, "MA", "MB"], w=6,
    top=[("VB+", -2), ("VB-", 2)], ref="U")
box("INA240_MOD", left=["IN+", None, None], right=["IN-"], w=4, bottom=[("VCC", -1), ("GND", 0), ("OUT", 1)], ref="U")
box("MOTOR_JGB37", right=["M+/branco", "M-/vermelho", "VCC/azul", "A/verde", "B/amarelo",
                          "GND/preto"], w=10, ref="M")
box("ESP32_DEVKIT", left=["VIN/5V", "3V3", "GND", None, "micro-USB"],
    right=["GPIO25", "GPIO26", "GPIO27", "GPIO13", None, "GPIO18", "GPIO19", "GPIO22", "GPIO23", None,
           "GPIO34/ADC1", "GPIO35/ADC1", "GPIO32/ADC1", None, "GPIO4"], w=10, ref="U")
box("JETSON_ORIN_NANO", left=["DC-IN+", "DC-IN-", None, "USB-A1", "USB-A2", "USB-A3"],
    right=["pino1/3V3", "pino8/TX", "pino10/RX", "pino6/GND"], w=12, ref="U")
box("BNO055", left=["VIN", "GND", "RX", "TX", "PS0", "PS1"], w=4, ref="U")
box("VOLT_AMP", left=["grosso-preto", "grosso-vermelho"], right=["fino-vermelho", "fino-amarelo", "fino-preto"],
    w=16, ref="PM")
box("USB_DEV", left=["USB"], w=8, ref="U")
box("CONN_CARGA", left=["+", "-"], w=4, ref="J")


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


def place(lib, X, Y, ref, val, ref_at=None, val_at=None, hide_val=False, hide_ref=False, just="center"):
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
    s = (f'(symbol (lib_id {q(LIB + ":" + lib)}) (at {mx(X)} {my(Y)} 0) (unit 1) (in_bom yes) (on_board yes) '
         f'(dnp no) (uuid {U()}) '
         f'(property "Reference" {q(ref)} (at {mx(ra[0])} {my(ra[1])} 0) {eff(hide_ref)}) '
         f'(property "Value" {q(val)} (at {mx(va[0])} {my(va[1])} 0) {eff(hide_val)}) '
         f'(property "Footprint" "" (at {mx(X)} {my(Y)} 0) {FONT_HIDE}) '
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
    return (f'(title_block (title {q(titulo)}) (date "2026-12-08") (rev "2.6") '
            '(company "FCTE – UnB · TCC Engenharia de Software") '
            '(comment 1 "Autor: Felipe das Neves Freire") '
            '(comment 2 "Robô 4WD autônomo — esquemático elétrico"))')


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
    su = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "robo4wd-sheet-" + fname))
    CUR_PATH = f"/{ROOT_UUID}/{su}"
    SHEETS.append((nome, fname, su, len(SHEETS) + 2, desc))


def end_sheet():
    nome, fname, su, page, _ = SHEETS[-1]
    offset(0, 0)
    fu = str(_uuid.uuid5(_uuid.NAMESPACE_DNS, "robo4wd-file-" + fname))
    write_sch(fname, fu, f"Robô 4WD — {nome}")
    print(f"  pág. {page}: {fname}: {len(symbols)} símbolos, {len(items)} itens")


# ================================================================ PÁG. 2 — ALIMENTAÇÃO
begin_sheet("Alimentação", "alimentacao.kicad_sch",
            ["Bateria 12 V 9 Ah, F1, relés K1/K2,", "SW1/SW3, carregador, medidor", "e divisor VBAT_SENSE"])
offset(12, 0)
frame(6, 6, 81, 50, "ALIMENTAÇÃO — bateria, relés, carregador e medidor")
bt = passive_v("BAT_V", 10, 18, nref("BT"), "12 V 9 Ah")
f1 = passive_h("F_H", 16, 12, nref("F"), "15 A")
wire(bt.p("+"), (10, 12), f1.p("1"))
k1 = place("RELE_30A", 30, 12, nref("K"), "Relé geral 30 A 12 V", ref_at=(30, 9.2), val_at=(30, 10.2))
wire(f1.p("2"), k1.p("COM"))
junc(22, 12)
sw1 = switch(24, 19, nref("SW"), "Geral (vermelha) 6 A")
wire((22, 12), sw1.p("1"))
wire(sw1.p("2"), (28, 19), k1.p("DC+"))
wire(k1.p("IN"), (30, 18), (28, 18))
junc(28, 18)
gnd(*k1.p("DC-"))
text("SW1 liga a bobina do K1:", 13, 24.5)
text("ligada = robô | desligada = carga", 13, 25.5)

wire(k1.p("NO"), (44, 12))
junc(38, 12)
wire((38, 12), (38, 10))
rail("VBUS", 38, 10)
junc(36, 12)
flag(36, 12)

k2 = place("RELE_30A", 48, 12, nref("K"), "Relé motores 30 A 12 V", ref_at=(48, 9.2), val_at=(48, 10.2))
nc(k2.p("NC"))
wire(k2.p("NO"), (56, 12), (56, 10))
rail("+BAT_MOT", 56, 10)
junc(54, 12)
flag(54, 12)
junc(40, 12)
sw3 = switch(42, 19, "SW3", "Motores (amarela) 6 A")
wire((40, 12), sw3.p("1"))
wire(sw3.p("2"), (46, 19), k2.p("DC+"))
wire(k2.p("IN"), (48, 18), (46, 18))
junc(46, 18)
gnd(*k2.p("DC-"))

f4 = passive_h("F_H", 40, 27, "F4", "3 A")
wire(k1.p("NC"), (36, 14), (36, 27), f4.p("1"))
j1 = place("CONN_CARGA", 47, 27, nref("J"), "Carregador (XT60 fêmea)", ref_at=(47, 24.4), val_at=(47, 25.4))
wire(f4.p("2"), j1.p("+"))
stub_label(j1.p("-"), "BAT-", -3)

pm1 = place("VOLT_AMP", 30, 40, nref("PM"), "Volt-amperímetro 20 A (5 fios)", ref_at=(30, 37.4), val_at=(30, 38.4))
wire(bt.p("-"), (10, 40), pm1.p("grosso-preto"))
junc(10, 34)
stub_label((10, 34), "BAT-", 3)
wire(pm1.p("grosso-vermelho"), (19, 41))
gnd(19, 41)
text("GND estrela", 13, 43.2, bold=True)
text("(todas as cargas)", 13, 44.2)
wire(pm1.p("fino-vermelho"), (41, 40), (41, 38))
wire(pm1.p("fino-amarelo"), (41, 41), (41, 40))
junc(41, 40)
rail("VBUS", 41, 38)
wire(pm1.p("fino-preto"), (43, 42))
gnd(43, 42)

rail("VBUS", 62, 27)
r1 = passive_v("R_V", 62, 30, nref("R"), "100 kΩ")
wire((62, 27), r1.p("1"))
r2 = passive_v("R_V", 62, 37, nref("R"), "18 kΩ")
wire(r1.p("2"), r2.p("1"))
wire((62, 34), (66, 34))
junc(62, 34)
c3 = passive_v("C_V", 66, 37, nref("C"), "100 nF")
wire((66, 34), c3.p("1"))
junc(66, 34)
wire((66, 34), (69, 34))
glabel("VBAT_SENSE", 69, 34, "right")
gnd(*r2.p("2"))
gnd(*c3.p("2"))
text("VBAT_SENSE = VBAT × 0,153", 58, 43.5)
text("(14,4 V → 2,2 V no ADC)", 58, 44.5)
text("Ordem: SW1 → SW2 → SW3", 58, 15.5, bold=True)
text("desligar ao contrário", 58, 16.5)

offset(12, 0)
notas = [
    "• Negativo da bateria (BAT−) SÓ no fio grosso preto do medidor e no − do carregador; todas as cargas no GND estrela.",
    "• K1/K2: módulo relé 1 canal 30 A 12 V (SLA-12VDC-SL-C), jumper em HIGH e IN no DC+; as chaves de 6 A só acionam as bobinas.",
    "• SW1 desligada: K1 em NC → bateria ligada só ao carregador (F4); robô isolado. SW1 ligada: carregador sem tensão.",
    "• Fusíveis: F1 15 A (fio 16 AWG), F2 3 A (Jetson, pág. 3), F4 3 A (carregador).",
    "• Carga (chumbo 12 V 9 Ah): 14,4–14,7 V, 0,9 A ideal (máx. 2,7 A). Não descarregar abaixo de ~11,8 V em repouso.",
    "• Botão de emergência (sugerido): em série com a alimentação das bobinas de K1/K2.",
]
text("Notas", 7, 54, 1.5, True)
for i, n in enumerate(notas):
    text(n, 7, 56 + i * 1.45)
end_sheet()

# ================================================================ PÁG. 3 — JETSON E SENSORES
begin_sheet("Jetson e sensores", "jetson_sensores.kicad_sch",
            ["Filtro LC de entrada, Jetson", "Orin Nano, BNO055 (UART),", "RPLIDAR C1 e Astra Pro (USB)"])
offset(-73, 0)
frame(83, 6, 126, 50, "JETSON ORIN NANO (entrada filtrada)")
rail("VBUS", 86, 12)
sw2 = switch(89, 14, "SW2", "Jetson (azul) 6 A")
wire((86, 12), (86, 14), sw2.p("1"))
f2 = passive_h("F_H", 95, 14, "F2", "3 A")
wire(sw2.p("2"), f2.p("1"))
d1 = passive_h("D_H", 101, 14, nref("D"), "SB540")
wire(f2.p("2"), d1.p("A"))
l1 = passive_h("L_H", 107, 14, nref("L"), "10 µH ≥5 A")
wire(d1.p("K"), l1.p("1"))
wire(l1.p("2"), (117, 14))
c1 = place("CP_V", 111, 18, nref("C"), "470 µF 35 V", ref_at=(109.8, 17.7), val_at=(109.8, 18.6), just="right")
c2 = passive_v("C_V", 115, 18, nref("C"), "100 nF")
wire((111, 14), c1.p("+"))
wire((115, 14), c2.p("1"))
junc(111, 14)
junc(115, 14)
gnd(*c1.p("-"))
gnd(*c2.p("2"))
glabel("VIN_JETSON", 117, 14, "right")
text("Filtro LC: fc ≈ 2,3 kHz (−37 dB a 20 kHz)", 84, 23)

jet = place("JETSON_ORIN_NANO", 104, 30, nref("U"), "NVIDIA Jetson Orin Nano Dev Kit",
            ref_at=(104, 27.4), val_at=(104, 28.4))
stub_label(jet.p("DC-IN+"), "VIN_JETSON", -3)
wire(jet.p("DC-IN-"), (95, 31))
gnd(95, 31)
stub_label(jet.p("USB-A1"), "USB_LIDAR", -3)
stub_label(jet.p("USB-A2"), "USB_ASTRA", -3)
stub_label(jet.p("USB-A3"), "USB_ESP32", -3)
stub_label(jet.p("pino1/3V3"), "+3V3_JETSON", 3)
stub_label(jet.p("pino8/TX"), "JETSON_TX", 3)
stub_label(jet.p("pino10/RX"), "JETSON_RX", 3)
wire(jet.p("pino6/GND"), (113, 33))
gnd(113, 33)
text("Jetson: só 9–20 V no plugue P4", 84, 41.5)
text("(não alimentar pelo 5 V do conector nem pela USB-C)", 84, 42.5)
text("L1 não blindado: montar a ≥ 10 cm do BNO055", 84, 44)
text("D1: faixa (catodo) para o lado do indutor", 84, 45.5)

offset(-57, -46)
frame(112, 52, 159.4, 74, "IMU — BNO055")
imu = place("BNO055", 129, 58, nref("U"), "BNO055", ref_at=(129, 55.4), val_at=(129, 56.4))
stub_label(imu.p("VIN"), "+3V3_JETSON", -3)
stub_label(imu.p("GND"), "GND", -3)
stub_label(imu.p("RX"), "JETSON_TX", -3)
stub_label(imu.p("TX"), "JETSON_RX", -3)
stub_label(imu.p("PS0"), "GND", -3)
stub_label(imu.p("PS1"), "+3V3_JETSON", -3)
text("Modo UART: PS1 = 3,3 V, PS0 = GND", 136, 59)
text("Jetson /dev/ttyTHS0 (TX↔RX cruzados)", 136, 60.5)
text("Fixar longe de L1 e dos motores", 136, 62)

offset(-57, -46)
frame(112, 76, 159.4, 96, "SENSORES USB (na Jetson)")
li = place("USB_DEV", 132, 82, nref("U"), "Slamtec RPLIDAR C1", ref_at=(132, 79.4), val_at=(132, 80.4))
stub_label(li.p("USB"), "USB_LIDAR", -3)
cam = place("USB_DEV", 132, 89, nref("U"), "Orbbec Astra Pro", ref_at=(132, 86.4), val_at=(132, 87.4))
stub_label(cam.p("USB"), "USB_ASTRA", -3)
text("460800 baud · /dev/ttyUSB*", 137.5, 82.5)
text("RGB (UVC) + profundidade", 137.5, 89.5)
text("Fixe os nomes das portas com regras udev", 113, 94.5)
end_sheet()

# ================================================================ PÁG. 4 — ESP32
begin_sheet("ESP32", "esp32.kicad_sch",
            ["ESP32-WROOM-32D DevKit,", "mapa de pinos, buzzer", "e PWR_FLAGs"])
offset(-118, 0)
frame(128, 6, 159.4, 50, "ESP32-WROOM-32D (DevKit)")
esp = place("ESP32_DEVKIT", 143, 12, nref("U"), "ESP32-WROOM-32D DevKit", ref_at=(143, 9.4), val_at=(143, 10.4))
wire(esp.p("VIN/5V"), (133, 12))
rail("+5V", 133, 12)
wire(esp.p("3V3"), (131, 13))
rail("+3V3", 131, 13)
wire(esp.p("GND"), (135, 14))
gnd(135, 14)
stub_label(esp.p("micro-USB"), "USB_ESP32", -2)
for pinname, net in [("GPIO25", "PWM_E"), ("GPIO26", "DIR_E"), ("GPIO27", "PWM_D"), ("GPIO13", "DIR_D"),
                     ("GPIO18", "ENC_E_A"), ("GPIO19", "ENC_E_B"), ("GPIO22", "ENC_D_A"), ("GPIO23", "ENC_D_B"),
                     ("GPIO34/ADC1", "I_E"), ("GPIO35/ADC1", "I_D"), ("GPIO32/ADC1", "VBAT_SENSE"),
                     ("GPIO4", "BUZZER")]:
    stub_label(esp.p(pinname), net, 2)
text("Alimentado pela USB da Jetson (USB_ESP32)", 129, 31.5)
text("Fontes das redes (PWR_FLAG)", 129, 35, bold=True)
for i, name in enumerate(["+3V3", "+5V", "VBUS", "+BAT_MOT", "+3V3_JETSON"]):
    x = 131 + (i % 3) * 9
    y = 39 + (i // 3) * 5
    rail(name, x, y)
    wire((x, y), (x + 3, y))
    flag(x + 3, y)
gnd(158 - 9, 44)
wire((149, 44), (152, 44))
flag(152, 44)

offset(0, 0)
frame(43.8, 6, 106, 28, "MAPA DE PINOS DO ESP32")
table(44.6, 10.5, [0, 8, 16], [
    ["GPIO", "Rede", "Ligação"],
    ["25", "PWM_E", "MD10C esquerdo — PWM (pull-down 10 kΩ)"],
    ["26", "DIR_E", "MD10C esquerdo — DIR"],
    ["27", "PWM_D", "MD10C direito — PWM (pull-down 10 kΩ)"],
    ["13", "DIR_D", "MD10C direito — DIR"],
    ["18 / 19", "ENC_E_A/B", "encoder esq. dianteiro — verde (A) / amarelo (B)"],
    ["22 / 23", "ENC_D_A/B", "encoder dir. dianteiro — verde (A) / amarelo (B)"],
    ["34", "I_E", "INA240 esquerdo — OUT (filtro 100 Ω + 100 nF)"],
    ["35", "I_D", "INA240 direito — OUT (filtro 100 Ω + 100 nF)"],
    ["32", "VBAT_SENSE", "divisor 100 kΩ / 18 kΩ do VBUS (pág. 2)"],
    ["4", "BUZZER", "base do Q1 por 1 kΩ"],
], dy=1.45)

offset(-94, -23)
frame(137.8, 52, 159.4, 74, "BUZZER")
q1 = place("NPN", 152, 64, nref("Q"), "BC548", ref_at=(154.4, 63.6), val_at=(154.4, 64.6), just="left")
rb = passive_h("R_H", 146, 64, nref("R"), "1 kΩ")
wire(rb.p("2"), q1.p("B"))
stub_label(rb.p("1"), "BUZZER", -1)
bz = place("BZ_V", 153, 58, nref("BZ"), "Buzzer 5 V", ref_at=(150.8, 57.6), val_at=(150.8, 58.6), just="right")
wire(bz.p("-"), q1.p("C"))
wire(bz.p("+"), (153, 55))
rail("+5V", 153, 55)
d2 = place("D_V", 156, 58, nref("D"), "1N4148", ref_at=(156, 61.3), val_at=(156, 62.2))
wire(bz.p("+"), d2.p("K"))
wire(bz.p("-"), d2.p("A"))
junc(*bz.p("+"))
junc(*bz.p("-"))
gnd(*q1.p("E"))
text("D2 só se o buzzer for magnético", 139, 70)

offset(0, 0)
frame(67.8, 29, 106, 51, "OBSERVAÇÕES")
for i, t in enumerate([
        "• ADC1 linear só entre ~0,15 V e 2,45 V: calibrar I_E, I_D",
        "  e VBAT_SENSE com multímetro.",
        "• GPIO34/35 são só entrada (sem pull-up interno).",
        "• Não usar ADC2 (conflita com Wi-Fi/Bluetooth).",
        "• Encoders lidos por PCNT (contagem em hardware).",
        "• PWM por LEDC/MCPWM; 10 kΩ mantêm os motores",
        "  parados durante o boot.",
        "• GND do ESP32 = GND estrela (pela USB da Jetson).",
]):
    text(t, 68.6, 33 + i * 1.5)
end_sheet()


# ================================================================ PÁG. 5/6 — MOTORES
def lado(ox, s, nome):
    frame(6 + ox, 52, 57 + ox, 96, f"MOTORES — LADO {nome}")
    X = lambda v: v + ox
    rail("+BAT_MOT", X(20), 60)
    cp = place("CP_H", X(22), 62, nref("C"), "2200 µF 25 V", ref_at=(X(18.6), 63.2), val_at=(X(18.6), 64.1),
               just="right")
    wire((X(20), 60), cp.p("+"), (X(20), 64))
    wire(cp.p("-"), (X(24), 64))
    junc(X(20), 62)
    junc(X(24), 62)
    wire(cp.p("-"), (X(26), 62))
    gnd(X(26), 62)
    md = place("MD10C", X(22), 66, nref("U"), "Cytron MD10C R3", ref_at=(X(22), 73.2), val_at=(X(22), 74.2))
    stub_label(md.p("DIR"), f"DIR_{s}", -6)
    stub_label(md.p("PWM"), f"PWM_{s}", -6)
    junc(X(14), 69)
    rp = place("R_V", X(14), 72, nref("R"), "10 kΩ", ref_at=(X(12.8), 71.7), val_at=(X(12.8), 72.6), just="right")
    wire((X(14), 69), rp.p("1"))
    gnd(*rp.p("2"))
    wire(md.p("GND"), (X(16), 70))
    gnd(X(16), 70)
    ina = place("INA240_MOD", X(33), 68, nref("U"), "INA240A1 (shunt 10 mΩ)", ref_at=(X(33), 65.4),
                val_at=(X(33), 66.4))
    wire(md.p("MA"), ina.p("IN+"))
    stub_label(ina.p("IN-"), f"M_{s}+", 2)
    wire(md.p("MB"), (X(27), 69), (X(27), 77), (X(29), 77))
    glabel(f"M_{s}-", X(29), 77, "right")
    wire(ina.p("VCC"), (X(32), 74), (X(30), 74))
    rail("+3V3", X(30), 74)
    gnd(*ina.p("GND"))
    rf = passive_h("R_H", X(37), 75, nref("R"), "100 Ω")
    wire(ina.p("OUT"), (X(34), 75), rf.p("1"))
    wire(rf.p("2"), (X(43), 75))
    junc(X(41), 75)
    cf = passive_v("C_V", X(41), 78, nref("C"), "100 nF")
    wire((X(41), 75), cf.p("1"))
    gnd(*cf.p("2"))
    glabel(f"I_{s}", X(43), 75, "right")
    m1 = place("MOTOR_JGB37", X(14), 84, nref("M"), "JGB37-520 dianteiro", ref_at=(X(14), 81.4),
               val_at=(X(14), 82.4))
    m2 = place("MOTOR_JGB37", X(38), 84, nref("M"), "JGB37-520 traseiro", ref_at=(X(38), 81.4),
               val_at=(X(38), 82.4))
    stub_label(m1.p("M+/branco"), f"M_{s}+", 2)
    stub_label(m1.p("M-/vermelho"), f"M_{s}-", 2)
    stub_label(m1.p("VCC/azul"), "+3V3", 2)
    stub_label(m1.p("A/verde"), f"ENC_{s}_A", 2)
    stub_label(m1.p("B/amarelo"), f"ENC_{s}_B", 2)
    wire(m1.p("GND/preto"), (X(22), 89))
    gnd(X(22), 89)
    stub_label(m2.p("M+/branco"), f"M_{s}+", 2)
    stub_label(m2.p("M-/vermelho"), f"M_{s}-", 2)
    for pn in ["VCC/azul", "A/verde", "B/amarelo", "GND/preto"]:
        nc(m2.p(pn))
    text("Os 2 motores do lado ficam em paralelo; só o encoder dianteiro é lido.", X(7), 93)
    text("INA240A1 + shunt 10 mΩ: OUT = 1,65 V + 0,2 V/A × I  ·  filtro 100 Ω + 100 nF", X(7), 94.5)


def ligacoes(s, nome, g_pwm, g_dir, g_a, g_b, g_i):
    offset(0, 0)
    frame(63, 6, 106, 50, f"LIGAÇÕES — LADO {nome}")
    text("Cytron MD10C", 63.8, 10.5, bold=True)
    table(63.8, 12, [0, 9], [
        ["VB+ / VB−", "+BAT_MOT (saída do K2) / GND estrela"],
        ["PWM", f"GPIO{g_pwm} (PWM_{s}) + pull-down 10 kΩ"],
        ["DIR", f"GPIO{g_dir} (DIR_{s})"],
        ["GND (sinal)", "GND do ESP32"],
        ["MA", "INA240 IN+  →  IN− vai ao M+ dos 2 motores"],
        ["MB", "M− (vermelho) dos 2 motores"],
    ], head=False)
    text("Cabo do JGB37-520 (6 fios)", 63.8, 22.5, bold=True)
    table(63.8, 24, [0, 7, 15], [
        ["Fio", "Função", "Liga em"],
        ["branco", "M+", f"M_{s}+ (INA240 IN−) — os 2 motores"],
        ["vermelho", "M−", f"M_{s}− (MD10C MB) — os 2 motores"],
        ["azul", "VCC enc.", "+3V3 do ESP32 — só o dianteiro"],
        ["verde", "A", f"GPIO{g_a} (ENC_{s}_A) — só o dianteiro"],
        ["amarelo", "B", f"GPIO{g_b} (ENC_{s}_B) — só o dianteiro"],
        ["preto", "GND enc.", "GND — só o dianteiro"],
    ])
    text("INA240A1", 63.8, 36.5, bold=True)
    table(63.8, 38, [0, 9], [
        ["VCC / GND", "+3V3 do ESP32 / GND"],
        ["OUT", f"100 Ω → GPIO{g_i} (I_{s}); 100 nF ao GND"],
        ["Shunt", "R010 2512 (ou R100 + 0,01 Ω em paralelo)"],
        ["Leitura", "0 A = 1,65 V; 0,2 V/A; faixa ±8 A"],
    ], head=False)
    text("Encoders traseiros sem ligação (marcados com ×).", 63.8, 46)
    text("Inverter M+/M− se o lado girar ao contrário.", 63.8, 47.5)


begin_sheet("Motores — lado esquerdo", "motores_esquerdo.kicad_sch",
            ["MD10C, INA240A1 e os 2", "JGB37-520 do lado", "esquerdo"])
offset(4, -46)
lado(0, "E", "ESQUERDO")
ligacoes("E", "ESQUERDO", 25, 26, 18, 19, 34)
end_sheet()

begin_sheet("Motores — lado direito", "motores_direito.kicad_sch",
            ["MD10C, INA240A1 e os 2", "JGB37-520 do lado", "direito"])
offset(-49, -46)
lado(53, "D", "DIREITO")
ligacoes("D", "DIREITO", 27, 13, 22, 23, 35)
end_sheet()

# ================================================================ PÁG. 1 — VISÃO GERAL (raiz)
items.clear(); symbols.clear(); WIRES.clear(); POINTS.clear(); USED.clear()
OX = OY = 0
text("Robô 4WD autônomo — visão geral do esquemático (rev 2.6)", 8, 9, 2.5, True)
text("Cada bloco abaixo é uma folha A4. Redes com o mesmo nome (rótulos e símbolos de alimentação) "
     "estão ligadas entre as folhas.", 8, 11.5)

POS = {  # (x, y, w, h)
    "alimentacao.kicad_sch": (10, 17, 26, 11),
    "jetson_sensores.kicad_sch": (46, 17, 26, 11),
    "esp32.kicad_sch": (80, 17, 24, 11),
    "motores_esquerdo.kicad_sch": (46, 37, 26, 11),
    "motores_direito.kicad_sch": (80, 37, 24, 11),
}
for nome, fname, su, page, desc in SHEETS:
    x, y, w, h = POS[fname]
    items.append(
        f'(sheet (at {mx(x)} {my(y)}) (size {mm(w)} {mm(h)}) (fields_autoplaced) '
        f'(stroke (width 0.3) (type solid)) (fill (color 255 255 225 1.0000)) (uuid {su}) '
        f'(property "Sheetname" {q(f"{page} · {nome}")} (at {mx(x)} {round(my(y) - 0.7, 4)} 0) '
        f'(effects (font (size 1.6 1.6) bold) (justify left bottom))) '
        f'(property "Sheetfile" {q(fname)} (at {mx(x)} {round(my(y + h) + 0.6, 4)} 0) '
        f'(effects (font (size 1.27 1.27)) (justify left top))) '
        f'(instances (project {q(PROJ)} (path "/{ROOT_UUID}" (page {q(str(page))})))))')
    for i, t in enumerate(desc):
        text(t, x + 1, y + 3 + i * 1.6)

# fluxo de energia e sinais (setas só gráficas)
arrow((36, 21), (46, 21))
text("VBUS", 38.5, 20.5)
text("(SW2)", 38.5, 23)
arrow((72, 21), (80, 21))
text("USB", 74.5, 20.5)
text("5 V + serial", 73, 23)
arrow((23, 28), (23, 42.5), (46, 42.5))
text("+BAT_MOT (K2)", 24, 42)
arrow((23, 42.5), (23, 52), (92, 52), (92, 48))
arrow((86, 28), (86, 33), (59, 33), (59, 37))
arrow((95, 28), (95, 37))
text("PWM, DIR ↓   encoders, corrente ↑", 61, 32.5)
text("PWM, DIR / enc., I", 96, 32.5)

text("Páginas", 8, 57, 1.5, True)
for i, (nome, fname, su, page, desc) in enumerate(SHEETS):
    text(f"{page} — {nome}  ({fname})", 8, 59 + i * 1.45)
text("Ordem de ligação: SW1 (geral) → SW2 (Jetson) → SW3 (motores); desligar na ordem inversa.", 8, 67)
text("GND estrela no fio grosso vermelho do medidor (pág. 2); BAT− só no medidor e no carregador.", 8, 68.5)

sheet_inst = '(sheet_instances (path "/" (page "1")))'
write_sch(f"{PROJ}.kicad_sch", ROOT_UUID, "Robô 4WD — visão geral", sheet_inst)

lib_txt = '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor) ' + " ".join(SYMS.values()) + ")"
open(f"{LIB}.kicad_sym", "w").write(lib_txt)
open("sym-lib-table", "w").write(
    '(sym_lib_table\n  (lib (name "tcc")(type "KiCad")(uri "${KIPRJMOD}/tcc.kicad_sym")(options "")'
    '(descr "Símbolos do robô 4WD do TCC"))\n)\n')
open(f"{PROJ}.kicad_pro", "w").write(json.dumps(
    {"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
     "sheets": [[ROOT_UUID, "Root"]] + [[su, nome] for nome, _, su, _, _ in SHEETS]}, indent=2, ensure_ascii=False))
print("ok:", len(SHEETS) + 1, "folhas A4")
