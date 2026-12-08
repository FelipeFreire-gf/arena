"""Posições e ligações da placa unificadora (rev. 1)."""
from modelo import comp, terminal, b, j

# ------------------------------------------------------------------ bornes
# em cima (KF301, fio entra por cima)
terminal("J1", "top", (1, 0), [("BAT+", "BAT +"), ("BAT-", "BAT −")], "BATERIA")
terminal("J6", "top", (5, 0), [("BAT-", "carregador −"), ("CARGA+", "carregador +")], "CARREGADOR")
terminal("J2", "top", (9, 0), [("K1_NC", "K1 NC"), ("F1_OUT", "K1 COM"), ("VBUS", "K1 NO")], "RELÉ K1")
terminal("J4", "top", (15, 0), [("VBUS", "K2 COM"), ("+BAT_MOT", "K2 NO")], "RELÉ K2")
terminal("J8", "top", (19, 0), [("+BAT_MOT", "MD10C esq. VB+"), ("+BAT_MOT", "MD10C dir. VB+"),
                                ("GND", "MD10C esq. VB−"), ("GND", "MD10C dir. VB−")], "MOTORES")
terminal("J7", "top", (27, 0), [("GND", "medidor fino preto"), ("GND", "medidor grosso verm. (GND★)")], "MEDIDOR")
# direita (KF301, fio entra pela direita)
terminal("J10", "right", (29, 3), [("GND", "Jetson −"), ("VIN_JETSON", "Jetson + (plugue P4)")], "JETSON")
terminal("J9", "right", (29, 7), [("SW2_RET", "SW2 (azul) retorno"), ("VBUS", "SW2 (azul) alimentação"),
                                  ("VBUS", "medidor finos verm. + amar.")], "SW2 / MEDIDOR")
terminal("J5", "right", (29, 13), [("VBUS", "SW3 (amarela) alimentação"), ("K2_BOB", "SW3 (amarela) retorno"),
                                   ("K2_BOB", "K2 DC+ / IN"), ("GND", "K2 DC−")], "SW3 / BOBINA K2")
# esquerda (KF301, fio entra pela esquerda)
terminal("J3", "left", (0, 4), [("K1_BOB", "K1 DC+ / IN"), ("K1_BOB", "SW1 (vermelha) retorno"),
                                ("F1_OUT", "SW1 (vermelha) alimentação"), ("GND", "K1 DC−")], "SW1 / BOBINA K1")
# embaixo (KF128 2,54 mm, fio entra por baixo)
terminal("J11", "bottom", (0, 23), [("GND", "GND MD10C esq."), ("GND", "GND INA240 esq."),
                                    ("PWM_E", "PWM MD10C esq."), ("DIR_E", "DIR MD10C esq."),
                                    ("I_E_RAW", "OUT INA240 esq."), ("+3V3", "VCC INA240 esq.")], "LADO ESQ.")
terminal("J12", "bottom", (9, 23), [("+3V3", "ESP 3V3"), ("I_E", "ESP GPIO34"), ("DIR_E", "ESP GPIO26"),
                                    ("PWM_E", "ESP GPIO25"), ("VBAT_SENSE", "ESP GPIO32"), ("GND", "ESP GND"),
                                    ("PWM_D", "ESP GPIO27"), ("DIR_D", "ESP GPIO13"), ("I_D", "ESP GPIO35"),
                                    ("+3V3", "ESP 3V3")], "ESP32")
terminal("J13", "bottom", (22, 23), [("+3V3", "VCC INA240 dir."), ("I_D_RAW", "OUT INA240 dir."),
                                     ("DIR_D", "DIR MD10C dir."), ("PWM_D", "PWM MD10C dir."),
                                     ("GND", "GND INA240 dir."), ("GND", "GND MD10C dir.")], "LADO DIR.")

# ------------------------------------------------------------------ fusíveis e filtro da Jetson
comp("F1", "ATO_PCB", (3, 4), 270, "15 A", {"1": "BAT+", "2": "F1_OUT"}, "Fusível lâmina 15 A")
comp("F4", "BLX-A_5x20", (8, 3), 270, "3 A", {"1": "K1_NC", "2": "CARGA+"}, "Fusível 5x20 3 A")
comp("F2", "BLX-A_5x20", (25, 6), 270, "3 A", {"1": "SW2_RET", "2": "F2_OUT"}, "Fusível 5x20 3 A")
comp("D1", "D_DO-201AD_P15.24", (23, 14), 180, "SB540", {"1": "F2_OUT", "2": "D1_K"})
comp("L1", "L_Radial_D12_P5.08", (16, 12), 90, "10 µH ≥5 A", {"1": "D1_K", "2": "VIN_JETSON"})
comp("C1", "CP_Radial_D10_P5.08", (20, 5), 90, "470 µF 35 V", {"1": "VIN_JETSON", "2": "GND"})
comp("C2", "C_Disc_P5.08", (23, 5), 90, "100 nF", {"1": "VIN_JETSON", "2": "GND"})
# divisor VBAT_SENSE
comp("R1", "R_Axial_P10.16", (13, 11), 270, "100 kΩ", {"1": "VBUS", "2": "VBAT_SENSE"})
comp("R2", "R_Axial_P10.16", (12, 12), 270, "18 kΩ", {"1": "VBAT_SENSE", "2": "GND"})
comp("C3", "C_Disc_P5.08", (14, 14), 270, "100 nF", {"1": "VBAT_SENSE", "2": "GND"})
# pull-downs dos PWM e filtros dos INA240
comp("R3", "R_Axial_P10.16", (1, 17), 270, "10 kΩ", {"1": "PWM_E", "2": "GND"})
comp("R4", "R_Axial_P10.16", (26, 17), 270, "10 kΩ", {"1": "PWM_D", "2": "GND"})
comp("R5", "R_Axial_P10.16", (4, 19), 0, "100 Ω", {"1": "I_E_RAW", "2": "I_E"})
comp("R6", "R_Axial_P10.16", (23, 19), 180, "100 Ω", {"1": "I_D_RAW", "2": "I_D"})
comp("C4", "C_Disc_P7.62", (9, 19), 90, "100 nF", {"1": "I_E", "2": "GND"})
comp("C5", "C_Disc_P7.62", (18, 19), 90, "100 nF", {"1": "I_D", "2": "GND"})

# ------------------------------------------------------------------ ligações por baixo (solda / fio nu)
G = 2.5   # trilhas de potência: reforçar com fio de cobre 1,5 mm² (16 AWG)
# bateria, F1 e relé K1
b("BAT+", (1, 0), (1, 1), (2, 1), (2, 4), w=G)
b("BAT-", (3, 0), (5, 0), w=1.2)
b("F1_OUT", (4, 9), (4, 14), (11, 14), (11, 0), w=G)
b("F1_OUT", (2, 9), (1, 9), (1, 8), (0, 8))
b("K1_NC", (9, 0), (9, 2), (8, 2), (8, 3), w=1.2)
b("CARGA+", (7, 0), (7, 12), (8, 12), w=1.2)
b("K1_BOB", (0, 4), (0, 6))
# VBUS
b("VBUS", (13, 0), (15, 0), w=G)
b("VBUS", (14, 0), (14, 11), w=G)
b("VBUS", (13, 11), (29, 11), w=1.5)
b("VBUS", (29, 9), (29, 13), w=1.5)
# motores
b("+BAT_MOT", (17, 0), (21, 0), w=G)
# GND de potência (estrela) em cima à direita
b("GND", (23, 0), (29, 0), w=G)
b("GND", (29, 0), (29, 3), w=1.5)
b("GND", (29, 3), (17, 3), w=1.2)
# Jetson
b("SW2_RET", (29, 7), (28, 7), (28, 6), (25, 6), w=1.2)
b("F2_OUT", (25, 15), (24, 15), (24, 14), (23, 14), w=1.2)
b("D1_K", (17, 14), (16, 14), (16, 12), w=1.2)
b("VIN_JETSON", (16, 10), (16, 4), (27, 4), (27, 5), (29, 5), w=1.2)
b("VIN_JETSON", (20, 4), (20, 5), w=1.2)
b("VIN_JETSON", (23, 4), (23, 5), w=1.2)
# bobina K2
b("K2_BOB", (29, 15), (29, 17))
b("GND", (29, 19), (28, 19), (28, 16), w=1.2)
# divisor
b("VBAT_SENSE", (13, 23), (13, 12), (12, 12))
b("VBAT_SENSE", (13, 14), (14, 14))
# GND de sinal
b("GND", (0, 10), (0, 23), w=1.2)
b("GND", (0, 23), (1, 23))
b("GND", (1, 21), (1, 23))
b("GND", (0, 16), (12, 16), w=1.2)
b("GND", (14, 23), (14, 16), (28, 16), w=1.2)
b("GND", (27, 16), (27, 23))
b("GND", (26, 21), (26, 23), (27, 23))
# lado esquerdo
b("PWM_E", (2, 23), (2, 17), (12, 17), (12, 23))
b("PWM_E", (1, 17), (2, 17))
b("DIR_E", (3, 23), (3, 18), (11, 18), (11, 23))
b("I_E_RAW", (4, 23), (4, 19))
b("I_E", (8, 19), (10, 19), (10, 23))
b("+3V3", (5, 23), (5, 20), (9, 20), (9, 23))
# lado direito
b("PWM_D", (25, 23), (25, 17), (15, 17), (15, 23))
b("PWM_D", (26, 17), (25, 17))
b("DIR_D", (24, 23), (24, 18), (16, 18), (16, 23))
b("I_D_RAW", (23, 23), (23, 19))
b("I_D", (19, 19), (17, 19), (17, 23))
b("+3V3", (22, 23), (22, 20), (18, 20), (18, 23))

# ------------------------------------------------------------------ fios por cima (isolados)
j("GND", (27, 3), (27, 16), w=1.0, desc="GND de potência → GND de sinal (ao lado do F2)")
j("GND", (11, 16), (15, 16), w=0.6, desc="ponte de GND sobre o VBAT_SENSE")
j("+3V3", (7, 20), (20, 20), w=0.5, desc="liga os dois +3V3 (INA esq. ↔ INA dir.)")
