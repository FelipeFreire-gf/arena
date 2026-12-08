# Placa unificadora do ARENA (KiCad)

Placa universal de 7 x 9 cm (24 x 30 furos, passo de 2,54 mm) que concentra
os fusíveis, os bornes de todas as ligações, o filtro de entrada da Jetson,
o divisor de tensão da bateria, os *pull-downs* dos PWM e os filtros RC das
saídas dos INA240. Revisão 1.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `placa_unificadora.kicad_pro` | Projeto KiCad (abrir no KiCad 10) |
| `placa_unificadora.kicad_sch` | Folha 1: visão geral e lista de materiais |
| `potencia.kicad_sch` | Folha 2: potência e Jetson (bornes, F1, F2, F4, filtro LC) |
| `sinais.kicad_sch` | Folha 3: sinais (ESP32, MD10C, INA240, divisor da bateria) |
| `placa_unificadora.kicad_pcb` | Posição dos componentes na placa de 90 x 70 mm |
| `placa_unificadora.pdf` | Esquemático exportado em PDF |
| `placa_unificadora_fisica.pdf` | Placa exportada do editor de PCI |
| `placa_unificadora_montagem.pdf`, `placa_vista_de_cima.png`, `placa_vista_de_baixo.png` | Guias de montagem: componentes por cima, trilhas de solda por baixo |
| `placa.kicad_sym`, `placa.pretty/`, `sym-lib-table`, `fp-lib-table` | Símbolos e *footprints* do projeto |

## Scripts

O projeto é gerado a partir de um modelo em Python:

- `modelo.py`: grade da placa e verificação do layout (curtos entre redes,
  trilhas passando por pinos de outra rede, componentes sobrepostos,
  conectividade);
- `layout.py`: posição dos componentes, trilhas de solda e fios por cima;
- `gerar_placa.py`: gera o esquemático e a placa no KiCad;
- `imagens.py` e `render.py`: geram as imagens e o PDF de montagem.

```bash
python gerar_placa.py
python imagens.py     # requer Pillow
```

As trilhas largas são de potência: reforce com fio de cobre de 1,5 mm²
(16 AWG) soldado em todas as ilhas do caminho.
