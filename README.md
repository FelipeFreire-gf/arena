# ARENA — teste de locomoção com ESP32

Programa de teste para dirigir o robô 4WD do ARENA pelo ESP32, com dois
drivers Cytron MD10C (um por lado). Os comandos chegam pelo monitor serial
(USB) ou pelo celular via Bluetooth.

> **Teste primeiro com as rodas no ar.**

## Estrutura

```
.
├── platformio.ini   # configuração do PlatformIO (placa, velocidades, monitor)
├── src/main.cpp     # programa de teste
└── README.md
```

## Hardware

| Sinal | Pino do ESP32 |
|---|---|
| MD10C esquerdo — PWM | GPIO 25 |
| MD10C esquerdo — DIR | GPIO 26 |
| MD10C direito — PWM | GPIO 27 |
| MD10C direito — DIR | GPIO 13 |
| GND dos dois MD10C | GND |

- Recomendado: resistor de 10 kΩ entre PWM e GND em cada MD10C, para o
  motor ficar parado enquanto o ESP32 inicia.
- O GND do ESP32, o dos MD10C e o negativo da bateria devem estar ligados
  entre si.
- Placa: ESP32 com Bluetooth clássico (ESP32-WROOM-32, "ESP32 Dev
  Module"). **Não funciona no ESP32-S3 nem no C3**, que não têm Bluetooth
  clássico.

### Alimentação do ESP32

- Pelo USB do computador ou por um *power bank*; ou
- pela bateria de 12 V **por meio de um conversor buck ajustado para
  5,0 V**, ligado ao pino **5V/VIN** e ao GND.

Cuidados:

- **Nunca** ligue 12 V direto em nenhum pino do ESP32.
- **Nunca** ligue o pino 3V3 ao pino 5V.
- 3,3 V no pino 5V não basta: o regulador da placa entrega só ~2,2 V e o
  ESP32 reinicia (*brownout*).
- Não ligue o USB e o buck ao mesmo tempo.

## Instalação do PlatformIO (Arch Linux)

```bash
sudo pacman -S platformio-core platformio-core-udev
sudo udevadm control --reload-rules && sudo udevadm trigger
pio --version
```

O usuário precisa estar no grupo `uucp` para acessar `/dev/ttyUSB0`
(confira com `id -nG`; se faltar: `sudo usermod -aG uucp $USER` e saia e
entre de novo na sessão).

## Compilar, gravar e monitorar

```bash
pio run                                   # compila
pio run -t upload                         # grava no ESP32 (USB)
pio device monitor                        # monitor serial (Ctrl+C sai)
pio run -t upload && pio device monitor   # grava e já abre o monitor
```

Na primeira compilação o PlatformIO baixa o toolchain do ESP32, o que leva
alguns minutos.

## Comandos

| Tecla | Ação |
|---|---|
| `w` / `s` | frente / ré |
| `a` / `d` | gira no lugar para a esquerda / direita |
| `q` / `e` | curva para a esquerda / direita |
| `x` ou espaço | para |
| `1` … `9`, `0` | velocidade de 10 % a 90 %, e 100 % |
| `l` / `r` | só o lado esquerdo / direito para frente (teste de fiação) |
| `?` | ajuda |

**O robô anda enquanto a tecla estiver pressionada.** Segurando a tecla, o
teclado repete o caractere e o robô continua andando; ao soltar, ele para
em cerca de 0,2 s. Um toque rápido anda cerca de 0,7 s. A aceleração é
limitada por uma rampa.

### Pelo celular (Bluetooth)

1. Pareie o celular com o dispositivo **Robo4WD**.
2. Abra o app *Serial Bluetooth Terminal* e conecte-se ao Robo4WD.
3. Envie as mesmas teclas da tabela.

Os botões do app em geral enviam um caractere por toque, então cada toque
anda cerca de 0,7 s; o movimento contínuo funciona pelo teclado do PC.

## Ajustes no código (`src/main.cpp`)

| Constante | Padrão | Para que serve |
|---|---|---|
| `INVERTE_E`, `INVERTE_D` | `false`, `true` | inverta se um lado andar ao contrário no `w` |
| `PWM_HZ` | 20000 | frequência do PWM (o MD10C aceita até 20 kHz) |
| `FRACAO_GIRO` | 0,8 | fração da velocidade ao girar no lugar |
| `FRACAO_CURVA` | 0,35 | velocidade do lado de dentro nas curvas `q`/`e` |
| `RAMPA_POR_S` | 2,0 | variação máxima do PWM por segundo |
| `TEMPO_TOQUE_MS` | 700 | quanto anda um toque; aumente se o robô "engasgar" ao segurar a tecla |
| `TEMPO_SOLTAR_MS` | 200 | quanto demora para parar depois de soltar a tecla |

## Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| `pio: command not found` | PlatformIO não instalado | ver [Instalação](#instalação-do-platformio-arch-linux) |
| `Failed to start stub flasher` ou `Checksum error` na gravação | monitor serial aberto ou comunicação ruidosa | feche o monitor (`pkill -f "pio device monitor"`), segure o BOOT durante o "Connecting...", use cabo USB curto sem hub, desligue os MD10C; se preciso, `upload_speed = 57600` no `platformio.ini` |
| Fica em "Connecting...." | placa não entrou no modo de gravação | segure o botão BOOT até começar a gravar |
| A ajuda aparece repetidamente | ESP32 reiniciando | veja a linha `# reset:` no início do monitor; `BROWNOUT` indica alimentação fraca |
| Um lado anda ao contrário | sentido do motor | troque `INVERTE_E` ou `INVERTE_D` |
