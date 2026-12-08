# Esquemático elétrico do ARENA (KiCad)

Projeto KiCad do esquemático elétrico do robô 4WD, revisão 2.6. O
esquemático é hierárquico, com uma folha A4 por bloco:

| Folha | Arquivo | Conteúdo |
|---|---|---|
| 1 | `robo4wd.kicad_sch` | Visão geral e ligação entre as folhas |
| 2 | `alimentacao.kicad_sch` | Bateria 12 V 9 Ah, fusíveis, relés K1/K2, chaves SW1/SW3, carregador, volt-amperímetro e divisor `VBAT_SENSE` |
| 3 | `jetson_sensores.kicad_sch` | Filtro LC de entrada, Jetson Orin Nano, BNO055 (UART), RPLIDAR C1 e Astra Pro (USB) |
| 4 | `esp32.kicad_sch` | ESP32-WROOM-32D DevKit, mapa de pinos e buzzer |
| 5 | `motores_esquerdo.kicad_sch` | MD10C, INA240A1 e os dois JGB37-520 do lado esquerdo |
| 6 | `motores_direito.kicad_sch` | MD10C, INA240A1 e os dois JGB37-520 do lado direito |

- `robo4wd.pdf`: esquemático exportado em PDF.
- `tcc.kicad_sym` e `sym-lib-table`: biblioteca de símbolos do projeto.
- `gerar_kicad.py`: script que gera todos os arquivos acima
  (`python gerar_kicad.py`).

Abra `robo4wd.kicad_pro` no KiCad 10.
