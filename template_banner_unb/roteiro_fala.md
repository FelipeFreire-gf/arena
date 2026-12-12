# Roteiro de fala — apresentação do TCC 1 (ARENA)

Tempo total previsto: **cerca de 20 minutos** (27 slides com conteúdo, perto de
45 s cada). Se a banca der menos tempo, os slides marcados com *(pode pular)*
são os primeiros a sair. Os números são os do rodapé dos slides.

| Bloco | Slides | Tempo |
|---|---|---|
| Abertura e introdução | capa, 1–5 | 4 min |
| Fundamentação teórica | 6–8 | 2,5 min |
| Proposta de solução | 9–14 | 5 min |
| Metodologia | 15–17 | 2,5 min |
| Resultados parciais | 18–24 | 5 min |
| Próximos passos, cronograma e fechamento | 25–27 | 1,5 min |

## Como apresentar com as notas (pdfpc)

As falas abaixo também estão dentro dos slides, como notas. O
`apresentacao-notas.pdf` tem o slide à esquerda e as notas à direita; o pdfpc
mostra o slide no projetor e as notas, o próximo slide e o cronômetro no
notebook:

```
pdfpc --notes=right apresentacao-notas.pdf
```

- Ensaiar só no notebook: `pdfpc --notes=right -w both apresentacao-notas.pdf`.
- Telas trocadas: acrescente `-s`.
- Atalhos: setas (avançar e voltar), `B` (tela preta), `F` (congela o
  projetor), `G` (ir para um slide), `Esc` (sair).
- Sem pdfpc, use o `apresentacao.pdf` normal em qualquer leitor em tela cheia.

Para gerar de novo a versão com notas, use **LuaLaTeX** (com o XeLaTeX parte do
texto sai branca): `lualatex apresentacao-notas`, `bibtex apresentacao-notas` e
mais duas vezes `lualatex apresentacao-notas`. As notas ficam em `\note{...}`
no fim de cada frame do `apresentacao.tex`.

---

## Capa

> Bom dia. Meu nome é Felipe das Neves Freire, sou aluno de Engenharia de
> Software, e vou apresentar o meu TCC 1: o ARENA, um robô de tração nas quatro
> rodas com controle PI para navegação autônoma. O orientador é o professor
> Renato Coral e o coorientador, o professor Daniel Muñoz.

## 1. Roteiro

> A apresentação segue a ordem do texto: introdução, fundamentação, proposta,
> metodologia, resultados parciais e próximos passos. Em uma frase, o trabalho
> é construir uma base robótica confiável, com controle PI de corrente nos
> motores, pronta para navegar sozinha com ROS 2, e que valide a arquitetura
> da modernização dos robôs Pioneer. O nome ARENA vem de Autonomous Robot
> for Exploration and Navigation of Areas: robô autônomo para exploração e
> navegação de áreas.

## 2. Contexto

> Os laboratórios da UnB usam robôs Pioneer há anos. Eles não são mais
> fabricados, não têm suporte e a eletrônica original não roda os algoritmos
> atuais. Por isso está em andamento a modernização: sai a placa controladora,
> entram um microcontrolador, que cuida dos motores, e um computador embarcado,
> que cuida da navegação.
>
> O ARENA fica no meio desse caminho (aponte o diagrama): ele tem a mesma
> arquitetura, em escala menor, e é nele que essa arquitetura é testada antes
> de ir para os Pioneer.

## 3. Justificativa

> Por que um robô intermediário? Porque mexer na eletrônica de um Pioneer é
> arriscado: se algo queimar, não há reposição. No ARENA os erros custam pouco.
>
> E por que controlar a corrente? Porque no motor CC o torque é proporcional à
> corrente. Controlar a corrente é controlar o esforço nas rodas, o que deixa o
> robô menos sensível à carga. Além disso, a corrente denuncia roda travada ou
> robô empurrando parede, o que vira proteção. E o PI é simples e conhecido.
> Como sou de Software, a preocupação central é a arquitetura modular, com
> interfaces bem definidas entre o firmware e o ROS 2.

## 4. Questões de pesquisa

> São três perguntas. Primeiro: dá para construir, com componentes acessíveis,
> uma plataforma com essa arquitetura de dois níveis? Segundo: um PI de
> corrente por lado basta para mover o robô com estabilidade e segurança e para
> navegar? Terceiro: como ligar o baixo nível ao ROS 2, transformando os
> comandos de velocidade do Nav2 em referências de corrente?

## 5. Objetivos

> O objetivo geral está no bloco. Os específicos seguem as camadas do robô:
> hardware, caracterização dos motores, firmware com PI e proteção, sintonia,
> integração com o ROS 2, mapeamento e navegação, e a documentação para levar
> tudo aos Pioneer.

## 6. Cinemática e odometria

> O robô é skid-steer: as rodas de cada lado giram juntas, e ele vira pela
> diferença de velocidade entre os lados, escorregando. Nos desenhos: com os
> dois lados iguais ele anda reto; com um lado mais rápido, faz curva; com os
> lados em sentidos opostos, gira no lugar.
>
> A odometria vem dos encoders, que contam as voltas das rodas e dão a
> distância e a posição do robô. Como as rodas escorregam na curva, o giro
> medido pelos encoders erra, e por isso entra o giroscópio da IMU. A
> velocidade máxima teórica fica em torno de 1,13 m/s.

## 7. Motor CC, medição de corrente e controle PI

> A ideia central é que, no motor CC, o torque é proporcional à corrente.
> Então controlar a corrente é controlar a força nas rodas. Para isso, a
> corrente é medida por um resistor shunt e um amplificador dedicado, o INA240.
>
> O controlador é um PI: a parte proporcional reage ao erro, e a integral
> elimina o erro que sobra em regime. É simples e fácil de sintonizar.
>
> Embaixo, o arranjo usual em motores, em cascata: a malha de corrente, rápida,
> fica dentro da malha de velocidade, mais lenta.
>
> (Se a banca pedir o modelo: são as equações elétrica e mecânica do motor; a
> malha de corrente é de primeira ordem, com constante de tempo de
> milissegundos, e o PI tem anti-windup para não integrar com o PWM saturado.
> Está no capítulo de fundamentação.)

## 8. ROS 2, SLAM e navegação *(pode pular)*

> No ROS 2, cada parte é um nó que troca mensagens por tópicos. Sobre isso
> uso três pacotes: o robot_localization, um filtro de Kalman que junta rodas e
> giroscópio; o slam_toolbox, que monta o mapa com o LiDAR; e o Nav2, que
> planeja o caminho e gera os comandos de velocidade. O fluxo está embaixo.

## 9. Arquitetura em dois níveis

> Esse é o slide central. À esquerda, o baixo nível, no ESP32: ele gera o PWM
> dos dois drivers, lê a corrente de cada lado pelos INA240 e os encoders pelo
> contador de pulsos em hardware. São tarefas de tempo real.
>
> À direita, o alto nível, na Jetson Orin Nano: ela recebe as medidas do ESP32
> pela USB, lê o LiDAR, a câmera e a IMU e roda o ROS 2. O notebook, por
> Wi-Fi, só mostra o mapa e define o destino. A bateria alimenta os motores e a
> Jetson pela placa unificadora, que tem os fusíveis, os relés e o filtro.

## 10. Componentes de hardware *(pode pular, ou passar rápido)*

> Aqui estão os componentes. Destaco o ESP32, escolhido pelos periféricos de
> controle de motor e pelos dois núcleos, e o INA240, que mede corrente mesmo
> com o PWM chaveando a tensão de modo comum. A bateria é a mesma dos Pioneer.

## 11. Requisitos

> Os requisitos foram definidos com os orientadores. Os funcionais dizem o que
> o robô faz: controlar, publicar no ROS 2, navegar, registrar e se proteger.
> Os não funcionais dizem como: os dois níveis separados, a malha com período
> fixo, a chave física dos motores e a portabilidade para os Pioneer.

## 12. Backlog MoSCoW

> Esses requisitos viraram um backlog priorizado com MoSCoW. O Must Have é a
> base: PI de corrente, leitura dos sensores, proteções e navegação até um
> ponto. O Won't Have deixa explícito o que não faço neste TCC, como comparar
> MPC ou controle fuzzy: isso fica como trabalho futuro, sobre a base pronta.

## 13. Arquitetura de software

> O software tem quatro camadas, e cada uma só conversa com as vizinhas: o
> firmware do ESP32, o nó da base, a navegação e a visualização. Isso permite,
> por exemplo, trocar o controlador do ESP32 sem mexer no resto. A tabela mostra
> os tópicos principais.

## 14. Estratégia de controle

> O fluxo de controle: o /cmd_vel chega na Jetson, a cinemática inversa dá a
> velocidade de cada lado, e isso vira uma referência de corrente. No ESP32, o
> PI compara essa referência com a corrente medida pelo INA240 e ajusta o PWM
> do driver. O encoder volta para a odometria.
>
> Sendo transparente: como gerar a referência de corrente a partir da
> velocidade, a frequência da malha e o método de sintonia ainda serão
> definidos no TCC 2. A tendência é uma malha externa de velocidade, em cascata.

## 15. Abordagem incremental

> A metodologia é incremental: uma etapa só começa quando a anterior foi
> validada em bancada, para que cada falha aponte para uma única camada. A
> primeira fase, em verde, é a do TCC 1 e está concluída. A segunda fica para o
> TCC 2. Os primeiros acionamentos são feitos com fonte de bancada, para não
> misturar problema de bateria com problema de controle.

## 16. Ensaios e métricas *(pode passar rápido)*

> Os ensaios seguem a mesma ordem: encoders, sentido de giro, varredura,
> degrau, malha de corrente e seguimento de velocidade, primeiro com o robô
> suspenso e depois no chão. Para o controle, as métricas são IAE, sobressinal,
> tempo de acomodação e esforço; para a navegação, erro final e colisões. Tudo
> é gravado com ros2 bag.

## 17. Segurança

> Como há motores e correntes altas, cada risco tem uma medida. Algumas são
> físicas e não dependem de software, como a chave que corta só os motores e os
> fusíveis. Outras são do firmware e funcionam mesmo se a Jetson travar: corte
> por sobrecorrente e parada quando os comandos deixam de chegar.

## 18. Projeto mecânico

> Passando aos resultados. O robô foi todo modelado no Fusion 360 antes da
> montagem. Tem 270 por 207 mm e dois níveis: embaixo, motores e bateria no
> centro, o que baixa o centro de massa; em cima, a eletrônica, com a IMU perto
> do eixo de rotação.

## 19. Montagem

> Essas são fotos da montagem: o nível inferior com a bateria e os relés, o
> nível superior com os drivers empilhados (o robô pesou 3,70 kg nessa
> montagem) e o robô na bancada durante os ensaios.

## 20. Projeto elétrico

> O esquemático foi feito no KiCad, em seis folhas hierárquicas. Na
> alimentação, as chaves só acionam as bobinas dos relés, então a corrente dos
> motores não passa por elas, e a chave dos motores corta os drivers sem
> desligar a Jetson. A Jetson tem fusível próprio, diodo contra inversão e um
> filtro LC contra o ruído dos motores.

## 21. Medição de corrente

> Cada lado tem um shunt de 10 miliohms e um INA240 de ganho 20, alimentado em
> 3,3 V, com o zero no meio da faixa para medir nos dois sentidos. O ponto de
> atenção está no gráfico: a faixa linear do ADC do ESP32 cobre só de −7,5 a
> +4 A. Por isso as leituras serão calibradas, e o limite positivo, verificado
> nos ensaios.

## 22. Placa unificadora

> Os primeiros testes foram com jumpers e protoboard, o que gera mau contato e
> fio solto. A solução foi a placa unificadora: tudo o que não é módulo pronto
> fica nela, e todo fio termina em borne parafusado. Destaco o terra de potência
> e o de sinal unidos em um único ponto, para a corrente dos motores não passar
> pelo terra dos sinais.

## 23. Placa descrita em código

> Aqui entra a Engenharia de Software. A placa não foi desenhada à mão: ela é
> descrita em um arquivo Python, e scripts geram o esquemático, a placa e as
> imagens de soldagem. Antes de gerar, uma verificação procura erros que numa
> placa universal só apareceriam depois da solda, como curto entre redes. Como
> tudo sai da mesma fonte, o esquemático e a placa não divergem.

## 24. Validação em bancada

> Os componentes foram validados um a um. Os programas dos motores estão
> prontos, o ESP32 já acionou os dois lados, o LiDAR funcionou a 10 Hz e a
> câmera a uns 30 quadros por segundo.
>
> A lição mais importante veio da primeira versão, com Raspberry Pi 3: com
> LiDAR, câmera e Wi-Fi ligados, ele teve subtensão, reduziu o clock e perdeu a
> USB, e não aguentaria SLAM e Nav2 a bordo. Daí a troca pela Jetson.

## 25. Próximos passos

> Para o TCC 2: fechar o hardware, soldando a placa e medindo os parâmetros que
> faltam; escrever o firmware do PI e o protocolo com a Jetson; sintonizar; e
> integrar com o ROS 2 até a navegação autônoma, com os ensaios e a
> documentação para os Pioneer.

## 26. Cronograma do TCC 2

> Em vez de um cronograma com datas rígidas, uso um roadmap, porque cada etapa
> depende da validação da anterior. De janeiro a março: soldar a placa,
> calibrar os sensores, escrever o firmware do PI e o nó da base. Em abril e
> maio: sintonia, primeiro suspenso e depois no chão, o EKF e o mapa; a
> bateria entra só depois da sintonia. Em junho e julho: navegação com o Nav2
> e os ensaios de validação. A escrita corre o tempo todo, até a defesa.

## 27. Considerações finais

> Resumindo: o escopo está definido, a arquitetura está especificada, o robô
> está projetado e montado, e os componentes estão validados. O próximo passo é
> o controle e a integração com o ROS 2. Obrigado. Fico à disposição para as
> perguntas.

---

## Perguntas prováveis da banca

**Por que controlar corrente e não direto a velocidade?**
Porque a corrente é proporcional ao torque. A malha de corrente deixa o robô
menos sensível à carga e dá, de graça, a proteção contra roda travada. A
velocidade continua sendo seguida, por uma malha externa em cascata.

**Por que um ESP32 e não controlar os motores pela Jetson?**
A Jetson não tem ADC nem garantia de tempo real. A malha de corrente precisa de
período fixo e curto, que o ESP32 garante com os dois núcleos (um para o
controle, outro para a comunicação) e periféricos dedicados (PCNT, MCPWM, ADC).

**Por que só dois encoders, se são quatro motores?**
Os dois motores de cada lado estão em paralelo no mesmo driver e recebem o
mesmo comando, então um encoder por lado basta para a velocidade daquele lado.

**O ADC do ESP32 não é ruim?**
É ruidoso e não linear. Por isso: filtro RC antes do ADC, amostragem num
instante fixo do ciclo do PWM, calibração com multímetro e atenção à faixa
linear, que limita a medida positiva a cerca de 4 A.

**Por que skid-steer, se a odometria é ruim?**
É o tipo de chassi do robô (e dos Pioneer de tração nas quatro rodas). A
rotação é estimada com o giroscópio da IMU, fundida com a velocidade linear das
rodas no EKF.

**Como fica a transferência para o Pioneer?**
O firmware muda só pinagem, parâmetros dos motores e limites de corrente; os
nós do ROS 2 mudam parâmetros como diâmetro das rodas e distância entre elas. A
Jetson usada aqui vai para um Pioneer depois do trabalho.

**Por que não MPC, fuzzy ou PSO?**
Foi uma decisão de escopo com os orientadores: primeiro uma base sólida, com
controle simples. Os controladores avançados ficam como trabalhos futuros, e a
arquitetura em camadas permite trocá-los no ESP32 sem mexer no resto.

**Onde está a Engenharia de Software no trabalho?**
Requisitos e backlog priorizado (MoSCoW), arquitetura em camadas com interfaces
definidas, versionamento com uma branch por parte do projeto e a placa descrita
em código, com verificação automática antes da bancada.

## Pontos que ainda estão em aberto (bom saber antes de entrar)

- Contagens por volta (N_CPR) e distância entre as rodas (L) ainda não medidas.
- Geração da referência de corrente a partir do /cmd_vel, frequência da malha e
  método de sintonia: TCC 2.
- Formato das mensagens seriais ESP32 ↔ Jetson e taxas de amostragem: a definir.
- Placa unificadora projetada, mas ainda não soldada e testada.
- Cronograma do TCC 2: os meses (jan. a jul. de 2027) ainda precisam ser
  ajustados ao calendário acadêmico e à data da defesa.
