/*
 * main.cpp (PlatformIO) — teste de locomoção: dirige o robô 4WD (2x MD10C) pelo ESP32.
 *
 * Gravar:  pio run -t upload      Monitor:  pio device monitor
 *
 * Comandos pelo monitor serial (USB, 115200) OU pelo celular via Bluetooth
 * (app "Serial Bluetooth Terminal", dispositivo "Robo4WD"):
 *   w frente      s ré          a gira p/ esquerda   d gira p/ direita
 *   q curva esq.  e curva dir.  x (ou espaço) PARA
 *   1..9 velocidade 10%..90%    0 = 100%
 *   l só o lado esquerdo p/ frente     r só o lado direito p/ frente   (teste de fiação)
 *   ? ajuda
 * Movimento enquanto a tecla está pressionada: segurando a tecla, o teclado repete o
 * caractere e o robô continua andando; ao soltar, ele para em ~TEMPO_SOLTAR_MS. Um toque
 * rápido anda só TEMPO_TOQUE_MS. Aceleração limitada por rampa.
 * TESTE PRIMEIRO COM AS RODAS NO AR.
 *
 * Ligação: MD10C esq: PWM -> D25, DIR -> D26, GND -> GND
 *          MD10C dir: PWM -> D27, DIR -> D13, GND -> GND
 *          (recomendado) resistor 10 kΩ entre PWM e GND em cada MD10C
 * Funciona com o core Arduino-ESP32 2.x e 3.x. Placa: esp32dev ("ESP32 Dev Module").
 * Precisa de ESP32 com Bluetooth clássico (ESP32/WROOM-32); não funciona no S3 nem no C3.
 */
#include <Arduino.h>
#include "BluetoothSerial.h"

// ------------------------------------------------------------ configuração
const int PWM_E = 25, DIR_E = 26;
const int PWM_D = 27, DIR_D = 13;

const bool INVERTE_E = false;   // troque se o lado andar ao contrário no comando 'w'
const bool INVERTE_D = true;    // lado direito costuma ser espelhado

const uint32_t PWM_HZ = 20000;  // MD10C aceita até 20 kHz
const uint8_t PWM_BITS = 10;    // duty 0..1023
const float FRACAO_GIRO = 0.8f;   // girar no lugar usa 80% da velocidade (4WD precisa de força)
const float FRACAO_CURVA = 0.35f; // em q/e, o lado de dentro anda a 35% do de fora
const float RAMPA_POR_S = 2.0f;   // variação máxima de duty por segundo (0 -> 100% em 0,5 s)
// Segurar a tecla: o sistema operacional espera ~250-660 ms e então repete o caractere
// ~25-30 vezes por segundo. Por isso há dois prazos:
const uint32_t TEMPO_TOQUE_MS = 700;   // 1º caractere: espera a repetição começar
const uint32_t TEMPO_SOLTAR_MS = 200;  // tecla segurada: para isso depois do último caractere

BluetoothSerial SerialBT;

float velocidade = 0.3f;        // nível escolhido com 1..9/0
float alvoE = 0, alvoD = 0;     // duty desejado (-1..1)
float atualE = 0, atualD = 0;   // duty aplicado (com rampa)
uint32_t ultimoComando = 0;
char teclaAtual = 0;            // tecla de movimento em execução (0 = parado)
bool segurando = false;         // true quando a repetição automática já começou

// ------------------------------------------------------------ PWM (2.x e 3.x)
#if ESP_ARDUINO_VERSION_MAJOR >= 3
void pwmIniciar(int pino, int) { ledcAttach(pino, PWM_HZ, PWM_BITS); }
void pwmEscrever(int pino, int, uint32_t d) { ledcWrite(pino, d); }
#else
void pwmIniciar(int pino, int canal) { ledcSetup(canal, PWM_HZ, PWM_BITS); ledcAttachPin(pino, canal); }
void pwmEscrever(int, int canal, uint32_t d) { ledcWrite(canal, d); }
#endif

void aplicar(int pinoPwm, int canal, int pinoDir, float duty, bool inverte) {
  if (inverte) duty = -duty;
  digitalWrite(pinoDir, duty >= 0 ? HIGH : LOW);
  float m = fabsf(duty);
  if (m > 1) m = 1;
  pwmEscrever(pinoPwm, canal, (uint32_t)(m * ((1 << PWM_BITS) - 1)));
}

// ------------------------------------------------------------ comandos
void responder(const String &s) {
  Serial.println(s);
  if (SerialBT.hasClient()) SerialBT.println(s);
}

void ajuda() {
  responder("w/s frente/re  a/d girar  q/e curvas  x parar  1-9,0 velocidade  l/r testa um lado  ? ajuda");
}

void mover(float e, float d, char tecla, const char *nome) {
  uint32_t agora = millis();
  // mesma tecla chegando de novo dentro do prazo = tecla segurada (repetição)
  bool repeticao = (tecla == teclaAtual) && (agora - ultimoComando <= TEMPO_TOQUE_MS);
  segurando = repeticao;
  alvoE = e;
  alvoD = d;
  ultimoComando = agora;
  if (!repeticao) {  // só escreve na 1ª vez, para não encher o monitor
    teclaAtual = tecla;
    responder(String(nome) + "  (vel " + String((int)(velocidade * 100)) + "%)");
  }
}

void parar(const char *motivo) {
  bool estavaAndando = teclaAtual != 0;
  alvoE = alvoD = 0;
  teclaAtual = 0;
  segurando = false;
  if (estavaAndando) responder(String("PARADO: ") + motivo);
}

void tratar(char c) {
  float v = velocidade;
  c = tolower(c);
  switch (c) {
    case 'w': mover(v, v, c, "frente"); break;
    case 's': mover(-v, -v, c, "re"); break;
    case 'a': mover(-v * FRACAO_GIRO, v * FRACAO_GIRO, c, "gira esquerda"); break;
    case 'd': mover(v * FRACAO_GIRO, -v * FRACAO_GIRO, c, "gira direita"); break;
    case 'q': mover(v * FRACAO_CURVA, v, c, "curva esquerda"); break;
    case 'e': mover(v, v * FRACAO_CURVA, c, "curva direita"); break;
    case 'l': mover(v, 0, c, "so lado ESQUERDO p/ frente"); break;
    case 'r': mover(0, v, c, "so lado DIREITO p/ frente"); break;
    case 'x': case ' ': parar("comando"); break;
    case '?': ajuda(); break;
    default:
      if (c >= '1' && c <= '9') { velocidade = (c - '0') / 10.0f; responder("velocidade " + String(c - '0') + "0%"); }
      else if (c == '0') { velocidade = 1.0f; responder("velocidade 100%"); }
  }
}

// ------------------------------------------------------------ setup / loop
void setup() {
  pinMode(DIR_E, OUTPUT);
  pinMode(DIR_D, OUTPUT);
  pwmIniciar(PWM_E, 0);
  pwmIniciar(PWM_D, 1);
  aplicar(PWM_E, 0, DIR_E, 0, false);
  aplicar(PWM_D, 1, DIR_D, 0, false);

  Serial.begin(115200);
  delay(200);
  // diagnostico: mostra por que o ESP32 reiniciou (antes de ligar o Bluetooth)
  const char *motivos[] = {"desconhecido", "energizado", "pino EN", "software",
                           "panico/travamento", "watchdog (int)", "watchdog (task)",
                           "watchdog", "deep sleep", "BROWNOUT (tensao baixa)", "SDIO"};
  int r = (int)esp_reset_reason();
  Serial.printf("\n# reset: %s (%d)\n", r >= 0 && r <= 10 ? motivos[r] : "?", r);

  SerialBT.begin("Robo4WD");
  delay(200);
  responder("# teste de locomocao - ESP32 + 2x MD10C (rodas no ar no primeiro teste!)");
  ajuda();
}

void loop() {
  while (Serial.available()) tratar(Serial.read());
  while (SerialBT.available()) tratar(SerialBT.read());

  // homem-morto: parou de chegar caractere (tecla solta), para
  uint32_t prazo = segurando ? TEMPO_SOLTAR_MS : TEMPO_TOQUE_MS;
  if (teclaAtual != 0 && millis() - ultimoComando > prazo)
    parar("tecla solta");

  // rampa: aproxima o duty aplicado do alvo, no máximo RAMPA_POR_S por segundo
  static uint32_t tAnt = millis();
  uint32_t agora = millis();
  float passo = RAMPA_POR_S * (agora - tAnt) / 1000.0f;
  tAnt = agora;
  atualE += constrain(alvoE - atualE, -passo, passo);
  atualD += constrain(alvoD - atualD, -passo, passo);
  aplicar(PWM_E, 0, DIR_E, atualE, INVERTE_E);
  aplicar(PWM_D, 1, DIR_D, atualD, INVERTE_D);

  delay(5);
}
