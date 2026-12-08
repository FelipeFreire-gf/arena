"""Desenha a placa unificadora (vista de cima e de baixo) a partir do modelo."""
from PIL import Image, ImageDraw, ImageFont
import modelo as M

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NET_COLOR = {
    "BAT+": (200, 30, 30), "F1_OUT": (215, 60, 140), "VBUS": (235, 50, 40), "+BAT_MOT": (240, 140, 20),
    "GND": (30, 30, 30), "BAT-": (90, 60, 160), "CARGA+": (150, 80, 200), "K1_NC": (170, 110, 220),
    "K1_BOB": (120, 160, 40), "K2_BOB": (90, 150, 60), "SW2_RET": (190, 90, 40), "F2_OUT": (170, 100, 50),
    "D1_K": (150, 110, 60), "VIN_JETSON": (120, 200, 60),
    "+3V3": (230, 190, 0), "PWM_E": (40, 120, 220), "DIR_E": (20, 170, 200), "I_E": (110, 70, 200),
    "I_E_RAW": (150, 110, 230), "PWM_D": (40, 120, 220), "DIR_D": (20, 170, 200), "I_D": (110, 70, 200),
    "I_D_RAW": (150, 110, 230), "VBAT_SENSE": (200, 60, 200),
}
BODY_COLOR = {"borne": (40, 110, 210), "borne_s": (30, 150, 80), "fusivel": (35, 35, 35), "res": (222, 200, 140),
              "diodo": (45, 45, 45), "ind": (70, 70, 70), "cap_e": (40, 70, 170), "cap": (230, 150, 40),
              "generic": (120, 120, 120)}


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def render(path, view="top", S=14, title=None):
    MX, MY = 230, 215
    W, H = int(M.BW * S + 2 * MX), int(M.BH * S + 2 * MY + 120)
    img = Image.new("RGB", (W, H), (250, 250, 247))
    d = ImageDraw.Draw(img)
    mirror = view == "bottom"

    def px(xmm, ymm):
        if mirror:
            xmm = M.BW - xmm
        return (MX + xmm * S, MY + ymm * S)

    def hp(c, r):
        return px(*M.hole_mm(c, r))

    # placa
    x1, y1 = px(0, 0)
    x2, y2 = px(M.BW, M.BH)
    d.rounded_rectangle([min(x1, x2), y1, max(x1, x2), y2], radius=int(1.5 * S),
                        fill=(46, 110, 64) if not mirror else (196, 170, 110), outline=(20, 50, 30), width=2)
    # ilhas
    for c in range(M.NC):
        for r in range(M.NR):
            x, y = hp(c, r)
            rr = 0.9 * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(205, 140, 70) if mirror else (180, 150, 90))
            rh = 0.45 * S
            d.ellipse([x - rh, y - rh, x + rh, y + rh], fill=(30, 30, 30) if not mirror else (60, 45, 30))

    # numeração da grade (colunas a cada 5, linhas a cada 5)
    f9 = font(11)
    for c in range(0, M.NC, 5):
        x, y = hp(c, 0)
        d.text((x, y1 - 0.2 * S if False else min(y1, y2) + 2), "", font=f9)

    pads = {}
    for cp in M.COMP:
        for x, y, num, net in M.pads_of(cp):
            pads[(x, y)] = (cp, num, net)

    def line(pts, color, w):
        P = [hp(*p) for p in pts]
        d.line(P, fill=color, width=w, joint="curve")
        for p in P:
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=color)

    if mirror:
        # trilhas de solda (lado de baixo)
        for t in M.TR:
            if t["layer"] != "B":
                continue
            col = NET_COLOR.get(t["net"], (120, 120, 120))
            w = max(5, int(t["w"] * S * 1.15))
            line(t["pts"], (225, 225, 225), w + 4)
            line(t["pts"], col, w)
        for t in M.TR:
            if t["layer"] == "F":
                for e in (t["pts"][0], t["pts"][-1]):
                    x, y = hp(*e)
                    rr = 0.55 * S
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255),
                              outline=NET_COLOR.get(t["net"], (0, 0, 0)), width=3)
        for (c, r), (cp, num, net) in pads.items():
            x, y = hp(c, r)
            rr = 0.75 * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(230, 230, 235), outline=(60, 60, 60), width=2)
        # nomes dos componentes (espelhados na posição)
        fb = font(14, True)
        for cp in M.COMP:
            bd = M.body_of(cp)
            if bd[0] == "rect":
                cx, cy = (bd[1] + bd[3]) / 2, (bd[2] + bd[4]) / 2
            else:
                cx, cy = bd[1], bd[2]
            x, y = hp(cx, cy)
            d.text((x, y), cp["ref"], font=fb, fill=(70, 40, 10), anchor="mm")
    else:
        # corpos
        for cp in M.COMP:
            bd = M.body_of(cp)
            kind = M.FP[cp["fp"]]["kind"]
            if cp["fp"].startswith("KF128"):
                kind = "borne_s"
            col = BODY_COLOR.get(kind, (120, 120, 120))
            if bd[0] == "rect":
                (ax, ay), (bx, by) = hp(bd[1], bd[2]), hp(bd[3], bd[4])
                d.rounded_rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], radius=4, fill=col,
                                    outline=(15, 15, 15), width=2)
                if kind == "diodo":     # faixa do catodo (pino 2)
                    k = [p for p in M.pads_of(cp) if p[2] == "2"][0]
                    kx, ky = hp(k[0], k[1])
                    L0, T0, R0, B0 = min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)
                    bw = 0.12 * max(R0 - L0, B0 - T0)
                    if R0 - L0 > B0 - T0:
                        xb = L0 if abs(kx - L0) < abs(kx - R0) else R0 - bw
                        d.rectangle([xb, T0, xb + bw, B0], fill=(215, 215, 215))
                    else:
                        yb = T0 if abs(ky - T0) < abs(ky - B0) else B0 - bw
                        d.rectangle([L0, yb, R0, yb + bw], fill=(215, 215, 215))
            else:
                x, y = hp(bd[1], bd[2])
                rr = bd[3] * M.P * S
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col, outline=(15, 15, 15), width=2)
                if kind == "ind":
                    d.ellipse([x - rr * 0.75, y - rr * 0.75, x + rr * 0.75, y + rr * 0.75],
                              outline=(200, 120, 50), width=max(3, int(rr * 0.18)))
                if kind == "cap_e":   # faixa do negativo (pino 2)
                    p2 = [p for p in M.pads_of(cp) if p[2] == "2"][0]
                    qx, qy = hp(p2[0], p2[1])
                    ang = __import__("math").degrees(__import__("math").atan2(qy - y, qx - x))
                    d.pieslice([x - rr, y - rr, x + rr, y + rr], ang - 35, ang + 35, fill=(205, 205, 225))
                    p1 = [p for p in M.pads_of(cp) if p[2] == "1"][0]
                    ax_, ay_ = hp(p1[0], p1[1])
                    d.text((x + (ax_ - x) * 1.55, y + (ay_ - y) * 1.55), "+", font=font(16, True),
                           fill=(255, 255, 255), anchor="mm")
        # pinos visíveis (corpos são semitransparentes no pino)
        for (c, r), (cp, num, net) in pads.items():
            x, y = hp(c, r)
            rr = 0.5 * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(210, 210, 210), outline=(40, 40, 40), width=1)
        # jumpers (fios por cima)
        for t in M.TR:
            if t["layer"] != "F":
                continue
            col = NET_COLOR.get(t["net"], (90, 90, 90))
            w = max(5, int(t["w"] * S * 1.6))
            line(t["pts"], (255, 255, 255), w + 4)
            line(t["pts"], col, w)
        # textos dos componentes
        for cp in M.COMP:
            bd = M.body_of(cp)
            kind = M.FP[cp["fp"]]["kind"]
            if bd[0] == "rect":
                cx, cy = (bd[1] + bd[3]) / 2, (bd[2] + bd[4]) / 2
                wd, ht = abs(bd[3] - bd[1]), abs(bd[4] - bd[2])
            else:
                cx, cy = bd[1], bd[2]
                wd = ht = 2 * bd[3]
            x, y = hp(cx, cy)
            dark = kind in ("fusivel", "diodo", "ind", "cap_e", "borne")
            fc = (255, 255, 255) if dark or cp["fp"].startswith("KF128") else (20, 20, 20)
            if kind == "borne":
                continue
            txt = cp["ref"] if kind not in ("fusivel",) else f"{cp['ref']} {cp['value']}"
            vertical = ht > wd * 1.3
            fsz = 13 if max(wd, ht) > 3 else 11
            tim = Image.new("RGBA", (400, 40), (0, 0, 0, 0))
            td = ImageDraw.Draw(tim)
            td.text((200, 20), txt, font=font(fsz, True), fill=fc + (255,), anchor="mm")
            if vertical:
                tim = tim.rotate(90, expand=True)
            img.paste(tim, (int(x - tim.width / 2), int(y - tim.height / 2)), tim)
        # rótulos dos bornes (fora da placa)
        fl = font(12)
        for cp in M.COMP:
            if "edge" not in cp:
                continue
            edge = cp["edge"]
            for x_, y_, num, net in M.pads_of(cp):
                lab = cp["pinlabels"].get(num, net)
                col = NET_COLOR.get(net, (60, 60, 60))
                hx, hy = hp(x_, y_)
                tim = Image.new("RGBA", (420, 24), (0, 0, 0, 0))
                td = ImageDraw.Draw(tim)
                if edge in ("top", "bottom"):
                    td.text((0, 12), lab, font=fl, fill=col + (255,), anchor="lm")
                    bb = td.textbbox((0, 12), lab, font=fl, anchor="lm")
                    tim = tim.crop((0, 0, bb[2] + 2, 24)).rotate(90, expand=True)
                    if edge == "top":
                        img.paste(tim, (int(hx - 12), int(min(y1, y2) - 6 - tim.height)), tim)
                    else:
                        img.paste(tim.rotate(180), (int(hx - 12), int(max(y1, y2) + 6)), tim.rotate(180))
                else:
                    td.text((0, 12), lab, font=fl, fill=col + (255,), anchor="lm")
                    bb = td.textbbox((0, 12), lab, font=fl, anchor="lm")
                    tim = tim.crop((0, 0, bb[2] + 2, 24))
                    if edge == "right":
                        img.paste(tim, (int(max(x1, x2) + 6), int(hy - 12)), tim)
                    else:
                        img.paste(tim, (int(min(x1, x2) - 6 - tim.width), int(hy - 12)), tim)
            # nome do borne
        fr = font(13, True)
        for cp in M.COMP:
            if "edge" not in cp:
                continue
            pl = M.pads_of(cp)
            xs = [p[0] for p in pl]
            ys = [p[1] for p in pl]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            x, y = hp(cx, cy)
            tim = Image.new("RGBA", (300, 30), (0, 0, 0, 0))
            td = ImageDraw.Draw(tim)
            td.text((150, 15), cp["ref"], font=fr, fill=(255, 255, 255, 255), anchor="mm")
            if cp["edge"] in ("left", "right"):
                tim = tim.rotate(90, expand=True)
            off = {"top": (0, -0.85), "bottom": (0, 0.45), "left": (-0.75, 0), "right": (0.75, 0)}[cp["edge"]]
            x, y = hp(cx + off[0], cy + off[1])
            img.paste(tim, (int(x - tim.width / 2), int(y - tim.height / 2)), tim)

    # legenda
    fl2 = font(13)
    yl = max(y1, y2) + (165 if not mirror else 30)
    if mirror:
        items = [("fio nu / trilha de solda por baixo (cor = rede)", (120, 120, 120)),
                 ("○ furo onde entra um fio isolado que vem por cima", (255, 255, 255))]
        nets = sorted({t["net"] for t in M.TR if t["layer"] == "B"})
        xl = MX
        for n in nets:
            col = NET_COLOR.get(n, (120, 120, 120))
            d.rectangle([xl, yl, xl + 22, yl + 12], fill=col, outline=(80, 80, 80))
            d.text((xl + 28, yl + 6), n, font=fl2, fill=(20, 20, 20), anchor="lm")
            xl += 40 + d.textlength(n, font=fl2)
            if xl > W - 230:
                xl = MX
                yl += 22
        yl += 30
        d.text((MX, yl), "Trilhas largas = potência: use fio de cobre 1,5 mm² (16 AWG) soldado em todas as ilhas "
               "do caminho.", font=fl2, fill=(20, 20, 20))
    else:
        d.text((MX, yl), "Fios isolados por cima:", font=font(13, True), fill=(20, 20, 20))
        for t in [t for t in M.TR if t["layer"] == "F"]:
            yl += 20
            col = NET_COLOR.get(t["net"], (90, 90, 90))
            d.line([MX + 10, yl + 7, MX + 40, yl + 7], fill=col, width=6)
            d.text((MX + 50, yl + 7), f"{t['net']}: {t['desc']}", font=fl2, fill=(20, 20, 20), anchor="lm")
    # título
    ft = font(20, True)
    d.text((W / 2, 22), title or ("VISTA DE CIMA (lado dos componentes)" if not mirror else
                                  "VISTA DE BAIXO (lado da solda, espelhada)"), font=ft, fill=(20, 20, 20),
           anchor="mm")
    img.save(path)
    return path
