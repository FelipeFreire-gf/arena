#!/usr/bin/env python3
"""Gera o projeto KiCad da PLACA UNIFICADORA (placa universal 7x9 cm) do robô 4WD.

Saída (nesta pasta):
  placa_unificadora.kicad_pro / .kicad_sch (raiz) + potencia.kicad_sch + sinais.kicad_sch  (A4)
  placa_unificadora.kicad_pcb  (placa 90 x 70 mm na grade de 2,54 mm)
  placa.kicad_sym, placa.pretty/, sym-lib-table, fp-lib-table
Posições e ligações vêm de layout.py (o mesmo modelo usado nas imagens de montagem).
"""
import json
import os
import uuid as _uuid

import modelo as M
import layout  # noqa: F401  (preenche M.COMP e M.TR)
import kisym as K
from kisym import (q, box, defsym, pin, rect, poly, place, wire, glabel, stub_label, text, frame, gnd,
                   junc, begin_sheet, end_sheet, write_sch, offset, SYMS, SYMREG, PINS)

FPLIB = "placa"
COMPS = {c["ref"]: c for c in M.COMP}


def fpid(ref):
    return f"{FPLIB}:{COMPS[ref]['fp']}"


# ------------------------------------------------------------------ símbolos dos bornes
SYM_PIN_NAMES = {
    "J1": ["BAT+", "BAT-"],
    "J6": ["carregador-", "carregador+"],
    "J2": ["K1-NC", "K1-COM", "K1-NO"],
    "J4": ["K2-COM", "K2-NO"],
    "J8": ["MD10C-esq/VB+", "MD10C-dir/VB+", "MD10C-esq/VB-", "MD10C-dir/VB-"],
    "J7": ["medidor/fino-preto", "medidor/grosso-verm"],
    "J10": ["Jetson-", "Jetson+(P4)"],
    "J9": ["SW2/retorno", "SW2/alimentacao", "medidor/finos-verm+amar"],
    "J5": ["SW3/alimentacao", "SW3/retorno", "K2/DC+-IN", "K2/DC-"],
    "J3": ["K1/DC+-IN", "SW1/retorno", "SW1/alimentacao", "K1/DC-"],
    "J11": ["MD10C-esq/GND", "INA-esq/GND", "MD10C-esq/PWM", "MD10C-esq/DIR", "INA-esq/OUT", "INA-esq/VCC"],
    "J12": ["ESP/3V3-a", "ESP/GPIO34", "ESP/GPIO26", "ESP/GPIO25", "ESP/GPIO32", "ESP/GND", "ESP/GPIO27",
            "ESP/GPIO13", "ESP/GPIO35", "ESP/3V3-b"],
    "J13": ["INA-dir/VCC", "INA-dir/OUT", "MD10C-dir/DIR", "MD10C-dir/PWM", "INA-dir/GND", "MD10C-dir/GND"],
}


def reading_order(cp):
    """Pinos do borne na ordem de leitura da placa (número do pad, rede)."""
    n = len(cp["nets"])
    nums = [str(i + 1) for i in range(n)]
    if cp["edge"] in ("bottom", "left"):
        nums = list(reversed(nums))
    return [(k, cp["nets"][k]) for k in nums]


def conn_symbol(ref):
    cp = COMPS[ref]
    order = reading_order(cp)
    names = SYM_PIN_NAMES[ref]
    w = max(len(s) for s in names) * 0.62 + 2
    w = int(w + 1) // 2 * 2
    n = len(order)
    W = w * K.G
    body = [rect(-W / 2, K.G, W / 2, -n * K.G)]
    pins, pm = [], {}
    for i, ((num, net), nm) in enumerate(zip(order, names)):
        pins.append(pin(nm, num, W / 2 + K.G, -i * K.G, 180, K.G))
        pm[nm] = (w / 2 + 1, i, num)
    name = f"BORNE_{ref}"
    defsym(name, body, pins, pm, ref="J", show_numbers=True)
    return name, order, names


# ------------------------------------------------------------------ helpers de desenho
def borne(ref, X, Y, titulo):
    name, order, names = conn_symbol(ref)
    hw = PINS[name][names[0]][0] - 1
    inst = place(name, X, Y, ref, titulo, ref_at=(X - hw, Y - 2.3), val_at=(X - hw, Y - 1.4),
                 just="left", footprint=fpid(ref))
    for (num, net), nm in zip(order, names):
        stub_label(inst.p(nm), net, 2)
    return inst


def label_pins(inst, pinnet, dx):
    for pn, (net, d) in pinnet.items():
        stub_label(inst.p(pn), net, d)


def h_part(lib, ref, X, Y, n1, n2, pins=("1", "2")):
    v = COMPS[ref]["value"]
    inst = place(lib, X, Y, ref, v, ref_at=(X, Y - 1.8), val_at=(X, Y - 1.0), footprint=fpid(ref))
    stub_label(inst.p(pins[0]), n1, -2)
    stub_label(inst.p(pins[1]), n2, 2)
    return inst


def v_part(lib, ref, X, Y, top_net, bot_net, pins=("1", "2"), bot_gnd=False):
    v = COMPS[ref]["value"]
    inst = place(lib, X, Y, ref, v, ref_at=(X + 1.2, Y - 0.3), val_at=(X + 1.2, Y + 0.6), just="left",
                 footprint=fpid(ref))
    return inst


# ================================================================ FOLHA "POTÊNCIA"
begin_sheet("Potência e Jetson", "potencia.kicad_sch",
            ["Bornes de bateria, carregador,", "relés, chaves, motores, medidor", "e Jetson; F1, F2, F4; filtro LC"])
text("Bornes KF301 (5,08 mm) — a etiqueta ao lado de cada pino é a rede ligada nele", 6, 6.5, 1.5, True)
y = 10
for ref, tit in [("J1", "BATERIA"), ("J6", "CARREGADOR"), ("J2", "RELÉ K1 (geral)"), ("J3", "SW1 + BOBINA K1"),
                 ("J4", "RELÉ K2 (motores)"), ("J5", "SW3 + BOBINA K2")]:
    borne(ref, 18, y, f"{tit}")
    y += len(COMPS[ref]["nets"]) + 3.5
y = 10
for ref, tit in [("J8", "MOTORES (MD10C)"), ("J7", "MEDIDOR (GND)"), ("J9", "SW2 + MEDIDOR (VBUS)"),
                 ("J10", "JETSON")]:
    borne(ref, 55, y, f"{tit}")
    y += len(COMPS[ref]["nets"]) + 3.5

# fusíveis F1 e F4
frame(76, 8, 110, 24, "FUSÍVEIS")
f1 = place("F_H", 86, 13, "F1", "15 A (lâmina)", ref_at=(86, 11.2), val_at=(86, 12.0), footprint=fpid("F1"))
stub_label(f1.p("1"), "BAT+", -3)
stub_label(f1.p("2"), "F1_OUT", 3)
f4 = place("F_H", 86, 19, "F4", "3 A (5x20)", ref_at=(86, 17.2), val_at=(86, 18.0), footprint=fpid("F4"))
stub_label(f4.p("1"), "K1_NC", -3)
stub_label(f4.p("2"), "CARGA+", 3)
text("F1: porta-fusível de lâmina para PCI", 77, 22.5)

# Jetson: SW2 -> F2 -> D1 -> L1 -> VIN
frame(76, 26, 110, 52, "ENTRADA DA JETSON")
f2 = place("F_H", 82, 32, "F2", "3 A (5x20)", ref_at=(82, 30.2), val_at=(82, 31.0), footprint=fpid("F2"))
stub_label(f2.p("1"), "SW2_RET", -2)
d1 = place("D_H", 88, 32, "D1", "SB540", ref_at=(88, 30.2), val_at=(88, 31.0), footprint=fpid("D1"))
wire(f2.p("2"), d1.p("A"))
wire((85, 32), (85, 35))
junc(85, 32)
glabel("F2_OUT", 85, 35, "left")
l1 = place("L_H", 94, 32, "L1", "10 µH ≥5 A", ref_at=(94, 30.2), val_at=(94, 31.0), footprint=fpid("L1"))
wire(d1.p("K"), l1.p("1"))
wire(l1.p("2"), (104, 32))
c1 = place("CP_V", 98, 36, "C1", "470 µF 35 V", ref_at=(96.8, 35.7), val_at=(96.8, 36.6), just="right",
           footprint=fpid("C1"))
c2 = place("C_V", 102, 36, "C2", "100 nF", ref_at=(103.2, 35.7), val_at=(103.2, 36.6), just="left",
           footprint=fpid("C2"))
wire((98, 32), c1.p("+"))
wire((102, 32), c2.p("1"))
junc(98, 32)
junc(102, 32)
gnd(*c1.p("-"))
gnd(*c2.p("2"))
glabel("VIN_JETSON", 104, 32, "right")
# rótulo da rede entre D1 e L1
wire((91, 32), (91, 35))
glabel("D1_K", 91, 35, "right")
junc(91, 32)
text("Filtro LC: fc ≈ 2,3 kHz", 77, 42)
text("D1: faixa (catodo) para o lado do L1", 77, 43.5)
text("Pinos do SB540 têm ~1,3 mm: alargar o furo", 77, 45)
text("da placa universal com broca de 1,5 mm.", 77, 46.2)

text("Correntes altas (BAT+, F1_OUT, VBUS, +BAT_MOT, GND dos motores): fio de cobre 1,5 mm² (16 AWG) por baixo.",
     6, 58)
text("GND estrela = fio grosso vermelho do medidor (J7). BAT− vai só ao borne do carregador; não ligar BAT− ao GND.",
     6, 59.5)
end_sheet()

# ================================================================ FOLHA "SINAIS"
begin_sheet("Sinais (ESP32, MD10C, INA240)", "sinais.kicad_sch",
            ["Bornes KF128 (2,54 mm) do ESP32", "e dos lados esq./dir.; pull-downs,", "filtros RC e divisor VBAT"])
text("Bornes KF128 (2,54 mm)", 6, 6.5, 1.5, True)
borne("J11", 16, 10, "LADO ESQUERDO")
borne("J13", 16, 21, "LADO DIREITO")
borne("J12", 16, 32, "ESP32 (placa própria)")

frame(48, 8, 110, 30, "PULL-DOWN DOS PWM E FILTRO DOS INA240")
# PWM pull-downs
for k, (ref, net) in enumerate([("R3", "PWM_E"), ("R4", "PWM_D")]):
    X = 52 + k * 9
    r = place("R_V", X, 15, ref, "10 kΩ", ref_at=(X + 1.2, 14.7), val_at=(X + 1.2, 15.6), just="left",
              footprint=fpid(ref))
    wire(r.p("1"), (X, 11.5))
    glabel(net, X, 11.5, "right")
    gnd(*r.p("2"))
# filtros RC
for k, (rr, cc, raw, out) in enumerate([("R5", "C4", "I_E_RAW", "I_E"), ("R6", "C5", "I_D_RAW", "I_D")]):
    X, Y = 76 + k * 18, 14
    r = place("R_H", X, Y, rr, "100 Ω", ref_at=(X, Y - 1.8), val_at=(X, Y - 1.0), footprint=fpid(rr))
    stub_label(r.p("1"), raw, -2)
    wire(r.p("2"), (X + 6, Y))
    c = place("C_V", X + 4, Y + 4, cc, "100 nF", ref_at=(X + 5.2, Y + 3.7), val_at=(X + 5.2, Y + 4.6), just="left",
              footprint=fpid(cc))
    wire((X + 4, Y), c.p("1"))
    junc(X + 4, Y)
    gnd(*c.p("2"))
    glabel(out, X + 6, Y, "right")
text("10 kΩ seguram o PWM em 0 enquanto o ESP32 inicia.", 49, 25.5)
text("INA240A1: OUT = 1,65 V + 0,2 V/A × I; filtro 100 Ω + 100 nF (fc ≈ 16 kHz).", 49, 27)

frame(48, 32, 110, 52, "DIVISOR DA BATERIA (VBAT_SENSE)")
r1 = place("R_V", 56, 38, "R1", "100 kΩ", ref_at=(57.2, 37.7), val_at=(57.2, 38.6), just="left", footprint=fpid("R1"))
glabel("VBUS", 56, 35, "right")
wire((56, 35), r1.p("1"))
r2 = place("R_V", 56, 45, "R2", "18 kΩ", ref_at=(57.2, 44.7), val_at=(57.2, 45.6), just="left", footprint=fpid("R2"))
wire(r1.p("2"), r2.p("1"))
c3 = place("C_V", 61, 45, "C3", "100 nF", ref_at=(62.2, 44.7), val_at=(62.2, 45.6), just="left", footprint=fpid("C3"))
wire((56, 42), (64, 42))
wire((61, 42), c3.p("1"))
junc(56, 42)
junc(61, 42)
gnd(*r2.p("2"))
gnd(*c3.p("2"))
glabel("VBAT_SENSE", 64, 42, "right")
text("VBAT_SENSE = VBUS × 0,153  (14,4 V → 2,2 V)", 76, 40)
text("vai ao GPIO32 (ADC1) do ESP32 pelo J12", 76, 41.5)

text("Os dois pinos 3V3 do J12 vão ao 3V3 do ESP32; na placa eles também estão unidos por um fio por cima.",
     6, 58)
text("GND de sinal liga ao GND de potência por um fio por cima (ao lado do F2).", 6, 59.5)
end_sheet()

# ================================================================ RAIZ
K.items.clear(); K.symbols.clear(); K.WIRES.clear(); K.POINTS.clear(); K.USED.clear()
K.OX = K.OY = 0
text("Placa unificadora — placa universal 7 x 9 cm (24 x 30 furos)", 8, 9, 2.5, True)
text("Concentra fusíveis, bornes de todas as ligações, filtro da Jetson, divisor da bateria, "
     "pull-downs e filtros dos INA240.", 8, 11.5)
POS = {"potencia.kicad_sch": (10, 16, 30, 10), "sinais.kicad_sch": (52, 16, 30, 10)}
for nome, fname, su, page, desc in K.SHEETS:
    x, y, w, h = POS[fname]
    K.items.append(
        f'(sheet (at {K.mx(x)} {K.my(y)}) (size {K.mm(w)} {K.mm(h)}) (fields_autoplaced) '
        f'(stroke (width 0.3) (type solid)) (fill (color 255 255 225 1.0000)) (uuid {su}) '
        f'(property "Sheetname" {q(f"{page} · {nome}")} (at {K.mx(x)} {round(K.my(y) - 0.7, 4)} 0) '
        f'(effects (font (size 1.6 1.6) bold) (justify left bottom))) '
        f'(property "Sheetfile" {q(fname)} (at {K.mx(x)} {round(K.my(y + h) + 0.6, 4)} 0) '
        f'(effects (font (size 1.27 1.27)) (justify left top))) '
        f'(instances (project {q(K.PROJ)} (path "/{K.ROOT_UUID}" (page {q(str(page))})))))')
    for i, t in enumerate(desc):
        text(t, x + 1, y + 3 + i * 1.6)

text("Lista de materiais", 8, 31, 1.6, True)
bom = [("Ref.", "Valor", "Peça / encapsulamento")]
for c in sorted(M.COMP, key=lambda c: (c["ref"][0], int(''.join(ch for ch in c["ref"] if ch.isdigit())))):
    d = M.FP[c["fp"]]["desc"].split(" (")[0].split(",")[0]
    bom.append((c["ref"], c["value"] if "edge" not in c else f"{len(c['nets'])} vias", d))
half = (len(bom) + 1) // 2
for col, rows in enumerate([bom[:half], [bom[0]] + bom[half:]]):
    x0 = 8 + col * 52
    for i, (a, b_, c_) in enumerate(rows):
        bold = i == 0
        text(a, x0, 33.5 + i * 1.45, bold=bold)
        text(b_, x0 + 4, 33.5 + i * 1.45, bold=bold)
        text(c_, x0 + 15, 33.5 + i * 1.45, bold=bold)
K.write_sch(f"{K.PROJ}.kicad_sch", K.ROOT_UUID, "Placa unificadora — visão geral",
            '(sheet_instances (path "/" (page "1")))')

lib_txt = '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor) ' + " ".join(SYMS.values()) + ")"
open(f"{K.LIB}.kicad_sym", "w").write(lib_txt)
open("sym-lib-table", "w").write(
    '(sym_lib_table\n  (lib (name "placa")(type "KiCad")(uri "${KIPRJMOD}/placa.kicad_sym")(options "")'
    '(descr "Símbolos da placa unificadora"))\n)\n')
open("fp-lib-table", "w").write(
    '(fp_lib_table\n  (lib (name "placa")(type "KiCad")(uri "${KIPRJMOD}/placa.pretty")(options "")'
    '(descr "Footprints da placa unificadora (grade 2,54 mm)"))\n)\n')
open(f"{K.PROJ}.kicad_pro", "w").write(json.dumps(
    {"meta": {"filename": f"{K.PROJ}.kicad_pro", "version": 1},
     "sheets": [[K.ROOT_UUID, "Root"]] + [[su, nome] for nome, _, su, _, _ in K.SHEETS]}, indent=2,
    ensure_ascii=False))

# ================================================================ PCB
OXM, OYM = 60.0, 50.0           # canto da placa na folha (mm)
_n = [0]


def T():
    _n[0] += 1
    return str(_uuid.uuid5(_uuid.NAMESPACE_DNS, f"placa-pcb-{_n[0]}"))


def f3(v):
    return f"{round(v, 4):g}"


def bxy(c, r):
    x, y = M.hole_mm(c, r)
    return OXM + x, OYM + y


nets = ["GND"] + sorted({n for c in M.COMP for n in c["nets"].values()} - {"GND"})
NET = {n: i + 1 for i, n in enumerate(nets)}

PAD = {"borne": (2.4, 1.3), "fusivel": (2.4, 1.3)}


def pad_size(cp):
    f = cp["fp"]
    if f.startswith("KF128"):
        return 1.8, 1.0
    if f.startswith("KF301"):
        return 2.4, 1.3
    if f in ("ATO_PCB", "BLX-A_5x20"):
        return 2.6, 1.5
    if f.startswith("D_DO-201"):
        return 2.4, 1.5
    if f.startswith("L_Radial"):
        return 2.4, 1.2
    return 1.8, 1.0


def fp_graphics(name, layer="F.SilkS"):
    bd = M.FP[name]["body"]
    if bd[0] == "rect":
        x1, y1, x2, y2 = [v * M.P for v in bd[1:]]
        s = (f'(fp_rect (start {f3(x1)} {f3(y1)}) (end {f3(x2)} {f3(y2)}) (stroke (width 0.15) (type solid)) '
             f'(fill none) (layer "{layer}") (tstamp {T()}))')
        cy = (f'(fp_rect (start {f3(x1 - 0.25)} {f3(y1 - 0.25)}) (end {f3(x2 + 0.25)} {f3(y2 + 0.25)}) '
              f'(stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd") (tstamp {T()}))')
        top = y1
    else:
        cx, cyy, r = bd[1] * M.P, bd[2] * M.P, bd[3] * M.P
        s = (f'(fp_circle (center {f3(cx)} {f3(cyy)}) (end {f3(cx + r)} {f3(cyy)}) (stroke (width 0.15) '
             f'(type solid)) (fill none) (layer "{layer}") (tstamp {T()}))')
        cy = (f'(fp_circle (center {f3(cx)} {f3(cyy)}) (end {f3(cx + r + 0.25)} {f3(cyy)}) (stroke (width 0.05) '
              f'(type solid)) (fill none) (layer "F.CrtYd") (tstamp {T()}))')
        top = cyy - r
    return s + " " + cy, top


def footprint_text(name):
    """Footprint para a biblioteca .pretty (sem posição nem redes)."""
    d = M.FP[name]
    g, top = fp_graphics(name)
    pads = []
    size, drill = (2.4, 1.3) if name.startswith("KF301") else (1.8, 1.0)
    if name.startswith(("ATO", "BLX")):
        size, drill = 2.6, 1.5
    if name.startswith("D_DO-201"):
        size, drill = 2.4, 1.5
    if name.startswith("L_Radial"):
        size, drill = 2.4, 1.2
    for dx, dy, num in d["pads"]:
        shape = "rect" if num == "1" else "circle"
        pads.append(f'(pad "{num}" thru_hole {shape} (at {f3(dx * M.P)} {f3(dy * M.P)}) (size {size} {size}) '
                    f'(drill {drill}) (layers "*.Cu" "*.Mask"))')
    return (f'(footprint "{name}" (version 20221018) (generator pcbnew) (layer "F.Cu") '
            f'(descr {q(d["desc"])}) (attr through_hole) '
            f'(fp_text reference "REF**" (at 0 {f3(top - 1.2)}) (layer "F.SilkS") '
            f'(effects (font (size 1 1) (thickness 0.15)))) '
            f'(fp_text value {q(name)} (at 0 {f3(top - 2.6)}) (layer "F.Fab") '
            f'(effects (font (size 1 1) (thickness 0.15)))) '
            + g + " " + " ".join(pads) + ")")


os.makedirs("placa.pretty", exist_ok=True)
for name in M.FP:
    open(f"placa.pretty/{name}.kicad_mod", "w").write(footprint_text(name))

items = []
for cp in M.COMP:
    ref = cp["ref"]
    X, Y = bxy(*cp["at"])
    a = cp["rot"]
    sym = SYMREG[ref]
    path = sym["path"].replace(f"/{K.ROOT_UUID}", "", 1) + "/" + sym["uuid"]
    sheetfile = [f for (_, f, su, _, _) in K.SHEETS if su in sym["path"]][0]
    sheetname = [n for (n, f, su, _, _) in K.SHEETS if su in sym["path"]][0]
    g, top = fp_graphics(cp["fp"])
    size, drill = pad_size(cp)
    pads = []
    for dx, dy, num in M.FP[cp["fp"]]["pads"]:
        net = cp["nets"].get(num, "")
        shape = "rect" if num == "1" else "circle"
        nt = f'(net {NET[net]} {q(net)}) ' if net else ""
        pads.append(f'(pad "{num}" thru_hole {shape} (at {f3(dx * M.P)} {f3(dy * M.P)} {a}) (size {size} {size}) '
                    f'(drill {drill}) (layers "*.Cu" "*.Mask") {nt}(tstamp {T()}))')
    items.append(
        f'(footprint "{FPLIB}:{cp["fp"]}" (layer "F.Cu") (tstamp {T()}) (at {f3(X)} {f3(Y)} {a}) '
        f'(descr {q(M.FP[cp["fp"]]["desc"])}) '
        f'(property "Sheetfile" {q(sheetfile)}) (property "Sheetname" {q(sheetname)}) '
        f'(path {q(path)}) (attr through_hole) '
        f'(fp_text reference {q(ref)} (at 0 {f3(top - 1.0)} {a}) (layer "F.SilkS") '
        f'(effects (font (size 1 1) (thickness 0.15))) (tstamp {T()})) '
        f'(fp_text value {q(cp["value"])} (at 0 {f3(top - 2.4)} {a}) (layer "F.Fab") '
        f'(effects (font (size 1 1) (thickness 0.15))) (tstamp {T()})) '
        + g + " " + " ".join(pads) + ")")

for t in M.TR:
    lay = "B.Cu" if t["layer"] == "B" else "F.Cu"
    for a_, c_ in zip(t["pts"], t["pts"][1:]):
        (x1, y1), (x2, y2) = bxy(*a_), bxy(*c_)
        items.append(f'(segment (start {f3(x1)} {f3(y1)}) (end {f3(x2)} {f3(y2)}) (width {t["w"]}) '
                     f'(layer "{lay}") (net {NET[t["net"]]}) (tstamp {T()}))')
    if t["layer"] == "F":
        for e in (t["pts"][0], t["pts"][-1]):
            x, y = bxy(*e)
            items.append(f'(via (at {f3(x)} {f3(y)}) (size 1.8) (drill 1) (layers "F.Cu" "B.Cu") '
                         f'(net {NET[t["net"]]}) (tstamp {T()}))')

# contorno e furos da placa universal (desenho)
items.append(f'(gr_rect (start {f3(OXM)} {f3(OYM)}) (end {f3(OXM + M.BW)} {f3(OYM + M.BH)}) '
             f'(stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (tstamp {T()}))')
padholes = {(x, y) for cp in M.COMP for x, y, _, _ in M.pads_of(cp)}
for c in range(M.NC):
    for r in range(M.NR):
        x, y = bxy(c, r)
        items.append(f'(gr_circle (center {f3(x)} {f3(y)}) (end {f3(x + 0.9)} {f3(y)}) '
                     f'(stroke (width 0.1) (type solid)) (fill none) (layer "Dwgs.User") (tstamp {T()}))')
items.append(f'(gr_text "PLACA UNIFICADORA — robô 4WD (rev 1)" (at {f3(OXM + M.BW / 2)} {f3(OYM - 3)}) '
             f'(layer "Cmts.User") (tstamp {T()}) (effects (font (size 2 2) (thickness 0.3))))')

layers = ('(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") '
          '(33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user) '
          '(36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) '
          '(39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments") '
          '(42 "Eco1.User" user "User.Eco1") (43 "Eco2.User" user "User.Eco2") (44 "Edge.Cuts" user) '
          '(45 "Margin" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") '
          '(48 "B.Fab" user) (49 "F.Fab" user))')
netdecl = '(net 0 "") ' + " ".join(f'(net {i} {q(n)})' for n, i in NET.items())
pcb = ('(kicad_pcb (version 20221018) (generator pcbnew) (general (thickness 1.6)) (paper "A4") '
       '(title_block (title "Placa unificadora — robô 4WD") (date "2026-12-08") (rev "1") '
       '(company "FCTE – UnB · TCC Engenharia de Software") (comment 1 "Autor: Felipe das Neves Freire") '
       '(comment 2 "Placa universal 7 x 9 cm, furos de 2,54 mm; F.Cu = fios isolados por cima")) '
       + layers + ' (setup (pad_to_mask_clearance 0)) ' + netdecl + " " + " ".join(items) + ")")
open(f"{K.PROJ}.kicad_pcb", "w").write(pcb)
print("ok:", len(M.COMP), "componentes,", len(NET), "redes,", len(K.SHEETS) + 1, "folhas")
