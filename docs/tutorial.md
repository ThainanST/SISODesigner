# Tutorial: do modelo da planta ao código no microcontrolador

Este tutorial percorre o fluxo completo de um projeto de controle digital com o SISO Designer, usando como exemplo o **controle de velocidade de um motor CC** acionado por ponte H com PWM e medido por encoder:

1. modelagem da planta a partir dos parâmetros físicos;
2. requisitos de desempenho;
3. projeto do controlador em tempo contínuo;
4. discretização, com amostragem e atraso de cálculo;
5. reprojeto para compensar o efeito da amostragem;
6. geração do código C;
7. teste do código no PC;
8. integração no microcontrolador.

Todos os números deste texto foram obtidos com a própria ferramenta (v1.4) e conferidos de forma independente.

**Como acompanhar:** abra esta página [no navegador](https://thainanst.github.io/SISODesigner/docs/tutorial.html) e use o botão **Abrir a ferramenta ao lado**. Faça cada passo na ferramenta. Os links **Fazendo junto** carregam o estado ao final de cada passo, para conferir o seu resultado ou alcançar o tutorial se algo der errado. Eles substituem a planta e o compensador que estiverem abertos na ferramenta.

**Arquivos deste tutorial** (pasta [`tutorial/`](tutorial/)):

| Arquivo | O que é |
|---|---|
| [`controlador_velocidade.h`](tutorial/controlador_velocidade.h) | código C gerado pelo SISO Designer (sem nenhuma edição); inclua em um único arquivo .c/.cpp |
| [`sim_pc.c`](tutorial/sim_pc.c) | teste no PC: malha fechada com a planta discretizada e o código gerado |
| [`firmware_exemplo.cpp`](tutorial/firmware_exemplo.cpp) | firmware de exemplo: interrupção de 1 kHz, encoder, PWM e ponte H |

---

## 1. Modelagem da planta

> **Fazendo junto:** [abrir o SISO Designer com a planta deste passo](https://thainanst.github.io/SISODesigner/#passo-1)

O motor CC é descrito por duas equações: a elétrica, da armadura, e a mecânica, do eixo.

$$L\,\frac{di}{dt} = v - R\,i - K_e\,\omega \qquad\qquad J\,\frac{d\omega}{dt} = K_t\,i - b\,\omega$$

Aplicando a transformada de Laplace e eliminando a corrente, a função de transferência da tensão aplicada $v$ para a velocidade $\omega$ é

$$G(s) = \frac{\Omega(s)}{V(s)} = \frac{K_t}{(J s + b)(L s + R) + K_t K_e}$$

Parâmetros de um motor pequeno de 12 V (no SI, $K_t = K_e$):

| Parâmetro | Símbolo | Valor |
|---|---|---|
| Resistência de armadura | $R$ | 2 Ω |
| Indutância de armadura | $L$ | 0,5 mH |
| Constante de torque / de força contraeletromotriz | $K_t = K_e$ | 0,03 N·m/A |
| Momento de inércia (rotor + carga) | $J$ | 2·10⁻⁵ kg·m² |
| Atrito viscoso | $b$ | 1·10⁻⁵ N·m·s |

No campo **G(s) planta**, digite a expressão com os números, sem fazer a conta à mão:

```
0.03/((2e-5*s+1e-5)*(5e-4*s+2)+0.03^2)
```

A ferramenta mostra a forma normalizada:

$$G(s) = \frac{3\cdot 10^{6}}{s^2 + 4000{,}5\,s + 92\,000}$$

Os polos ficam em **−23,1 rad/s** (mecânico, dominante) e **−3977 rad/s** (elétrico, rápido). O ganho em regime é $3\cdot10^6/92\,000 = 32{,}6$ rad/s por volt, então 12 V levam a cerca de 390 rad/s (3700 rpm).

O sensor é o próprio encoder, então **H(s) = 1**. Não há pré-filtro, então **F(s) = 1**.

![Planta digitada, com C = 1](tutorial/01-planta.png)

## 2. Requisitos

> **Fazendo junto:** [abrir o SISO Designer com a planta e os requisitos](https://thainanst.github.io/SISODesigner/#passo-2)

Para a resposta da velocidade a um degrau de referência:

- **sobressinal ≤ 10 %**;
- **tempo de acomodação (2 %) ≤ 80 ms**;
- **erro nulo em regime**, o que pede ação integral, ou seja, um PI;
- **margem de fase ≥ 60°**.

Em **Requisitos**, preencha *Sobressinal máx.* = 10, *Tempo de acomodação máx.* = 0.08 e *Margem de fase mínima* = 60. As regiões proibidas aparecem em amarelo no gráfico de degrau, e o rodapé marca cada característica com ✓ ou ✗.

## 3. Projeto em tempo contínuo

> **Fazendo junto:** [abrir o SISO Designer com o PI final deste passo (MF = 75°)](https://thainanst.github.io/SISODesigner/#passo-3)

Uma estimativa grosseira para a frequência de cruzamento é $t_s \approx 4/(\zeta\omega_n)$. Com margem de fase perto de 70°, um cruzamento em torno de **ωc = 100 rad/s** dá acomodação na casa de 70 ms, dentro do requisito.

Em **Sintonia PID**, escolha *PI*, *ωc* = 100 e *Margem de fase* = 70:

| Projeto | C(s) | MF | Sobressinal | ts (2 %) |
|---|---|---|---|---|
| PI, MF = 70° | Kp = 0,11596, Ki = 7,1293 | 70° | **11,6 % ✗** | 68 ms ✓ |
| PI, MF = 75° | Kp = 0,12173, Ki = 6,0915 | 75° | **8,49 % ✓** | 72,8 ms ✓ |

O primeiro PI passa do sobressinal (✗ no rodapé e a curva entrando na faixa amarela):

![PI com MF = 70°: sobressinal acima do limite](tutorial/02-pi-mf70.png)

Subir a margem de fase para 75°, mantendo ωc, resolve: tudo ✓ em tempo contínuo.

![PI com MF = 75°: requisitos atendidos em tempo contínuo](tutorial/03-pi-mf75.png)

## 4. Discretização

> **Fazendo junto:** [abrir o SISO Designer já discretizado a 1 kHz](https://thainanst.github.io/SISODesigner/#passo-4)

O controlador vai rodar num microcontrolador a **fs = 1 kHz (Ts = 1 ms)**. Ele lê o encoder, calcula u e só aplica o novo PWM na interrupção seguinte. Isso é **uma amostra de atraso de cálculo**, que é preciso incluir no modelo.

Clique em **Discretizar…** e escolha:

| Campo | Valor | Por quê |
|---|---|---|
| Ts | 0.001 | 1 kHz |
| Planta G·H | ZOH | o PWM segura a tensão média durante o período: é exatamente o modelo ZOH |
| Controlador C | Tustin | boa emulação do PI e de dinâmicas em geral |
| Atraso de cálculo | 1 amostra (z⁻¹) | o u calculado em k só é aplicado em k+1 |

Antes de aplicar, a janela estima o que a amostragem vai custar:

> Fase perdida estimada em ωc: ZOH ≈ 2,86° + atraso ≈ 5,73° = 8,59° (MF contínua: 75° → cerca de 66,4°).

São as aproximações clássicas $\omega_c T_s/2$ para o ZOH e $\omega_c T_s$ para uma amostra de atraso.

![Janela de discretização com a estimativa de perda de fase](tutorial/04-dialogo-discretizar.png)

Depois de discretizar, os gráficos passam ao plano z e ao Bode até π/Ts. O projeto contínuo fica tracejado para comparação:

| | Contínuo | Discreto (1 kHz + atraso) |
|---|---|---|
| Margem de fase | 75° | **66,4°** |
| Margem de ganho | ∞ | 20,1 dB em 890 rad/s |
| Sobressinal | 8,49 % | **10,4 % ✗** |
| ts (2 %) | 72,8 ms | 68,9 ms ✓ |

A perda de fase prevista se confirmou (75° → 66,4°), e o sobressinal passou do limite. Esse é o efeito típico de levar um projeto contínuo para o digital sem contar com a amostragem.

![Projeto discretizado: sobressinal acima do requisito](tutorial/05-discreto-1khz.png)

## 5. Reprojeto

> **Fazendo junto:** [abrir o SISO Designer com o reprojeto (MF = 80°, 1 kHz)](https://thainanst.github.io/SISODesigner/#passo-5)

Há dois caminhos:

- **Amostrar mais rápido.** Com fs = 2 kHz, a perda cai pela metade: MF 70,7° e sobressinal de 9,35 % ✓.
- **Projetar já contando a perda.** Mantém 1 kHz e pede ao PI cerca de 5° a mais de margem.

Seguimos pelo segundo, que não exige um microcontrolador mais rápido. Com a ferramenta ainda no modo discreto, em **Editar C(s) · emulação**, refaça a **Sintonia PID** com *PI*, *ωc* = 100 e *MF* = 80. O C(s) muda e o C(z) é recalculado automaticamente:

| | Contínuo (MF 80°) | Discreto (1 kHz + atraso) |
|---|---|---|
| C | Kp = 0,12658, Ki = 5,0074 | C(z) = (0,12908 z − 0,12407) / (z − 1) |
| Margem de fase | 80° | **71,4°** ✓ |
| Sobressinal | 5,35 % | **6,5 %** ✓ |
| ts (2 %) | 75,2 ms | **72,1 ms** ✓ |

![Reprojeto: requisitos atendidos no sistema discreto](tutorial/06-discreto-reprojeto.png)

Os valores discretos conferem com o `python-control` (MF 71,42° em 99,97 rad/s, MG 19,84 dB, sobressinal de 6,50 %). Para conferir no MATLAB, use o script gerado por **Exportar**. Trecho, simplificado para H = F = 1:

```matlab
Ts  = 0.001;
Gd  = c2d(G, Ts, 'zoh');
Gd  = Gd*tf(1, [1 0], Ts);          % atraso de cálculo de 1 amostra
Cd  = c2d(C, Ts, 'tustin');
Td  = minreal(Cd*Gd/(1 + Cd*Gd));
margin(Cd*Gd); figure; step(Td); stepinfo(Td)
% Resultados aqui: MF = 71.42 deg @ 99.97 rad/s, MG = 19.84 dB @ 896.1 rad/s
```

## 6. Código C

> **Fazendo junto:** [abrir o SISO Designer no projeto final e clicar em Exportar](https://thainanst.github.io/SISODesigner/#passo-5)

Em **Exportar**, escolha **Código C do controlador discreto**. O arquivo gerado é [`controlador_velocidade.h`](tutorial/controlador_velocidade.h), copiado aqui sem edição. O coração dele é a equação de diferenças:

$$u[k] = u[k-1] + 0{,}129081\,e[k] - 0{,}124074\,e[k-1]$$

É o PI discretizado por Tustin. Dá para conferir à mão: $b_0 = K_p + K_i T_s/2 = 0{,}12658 + 0{,}0025037 = 0{,}129081$ e $b_1 = -K_p + K_i T_s/2 = -0{,}124074$.

O arquivo traz:

- `controlador_passo(e)`: um passo do controlador, chamado uma vez por período;
- `controlador_reset()`: zera a memória, para ligar a malha sem transitório;
- `CTRL_U_MIN` / `CTRL_U_MAX`: limites de saturação. O u **já limitado** é o que entra no histórico, o que funciona como anti-windup;
- `CTRL_REAL`: `double` por padrão. Defina como `float` em microcontroladores com FPU de precisão simples, como Cortex-M4F e ESP32.

Os coeficientes saem com 17 algarismos, então a precisão fica por conta do tipo escolhido. Para um PI a 1 kHz, `float` sobra. Em controladores de ordem alta com polos muito perto de z = 1 (amostragem muito rápida), prefira `double`.

![Exportação do código C](tutorial/07-exportar-c.png)

## 7. Teste no PC antes do microcontrolador

[`sim_pc.c`](tutorial/sim_pc.c) monta a malha fechada no PC com a planta discretizada (ZOH, Ts = 1 ms), a amostra de atraso e o **arquivo gerado incluído sem modificação**:

```bash
gcc -std=c99 -O2 -Wall sim_pc.c -o sim_pc
./sim_pc > resposta.csv
```

Duas conferências:

1. **A simulação em C reproduz a ferramenta.** Para um degrau unitário, a saída nos instantes de amostragem difere da calculada pelo SISO Designer em menos de 2·10⁻⁹. Ou seja, o código implementa exatamente o C(z) projetado.
2. **A saturação faz diferença.** Para um degrau grande, de 300 rad/s, o PI linear pediria até 39 V, mas a ponte H só tem ±12 V:

| Caso | Sobressinal |
|---|---|
| Linear (sem limite de tensão) | 6,5 % |
| Saturação ±12 V **sem** anti-windup | **25 %** |
| Saturação ±12 V com o código gerado | sem sobressinal |

Sem anti-windup, o integrador continua acumulando enquanto a tensão está saturada e "descarrega" depois. O código gerado guarda no histórico o u já limitado e evita isso.

![Degrau de 300 rad/s com saturação de 12 V](tutorial/08-saturacao-anti-windup.png)

## 8. No microcontrolador

[`firmware_exemplo.cpp`](tutorial/firmware_exemplo.cpp) mostra a integração. Só três funções dependem da placa (encoder, PWM e timer); o resto serve para Arduino, ESP32, STM32 etc. O essencial:

```cpp
#define V_BARRAMENTO 12.0f
#define CTRL_REAL  float
#define CTRL_U_MAX ( V_BARRAMENTO)
#define CTRL_U_MIN (-V_BARRAMENTO)
#include "controlador_velocidade.h"

static void controle_isr(void)            // timer de 1 kHz
{
    aplicar_tensao(u_proximo);            // 1. aplica u[k-1]: o atraso de 1 amostra do projeto
    float w = medir_velocidade();         // 2. mede ω[k] pelo encoder
    float e = referencia_rad_s - w;       // 3. erro
    u_proximo = controlador_passo(e);     // 4. calcula u[k], já saturado
}
```

Pontos que fazem diferença na prática:

- **A ordem das operações dentro da interrupção** deve bater com o modelo. Aplicar primeiro o u anterior e só depois calcular o novo torna o atraso de cálculo exatamente uma amostra, independente de quanto tempo a conta leva. Se o PWM fosse atualizado logo após o cálculo, o atraso seria uma fração variável de Ts, diferente do projetado.
- **Período fixo:** use um timer de hardware, não `delay()` nem `millis()` no `loop()`. O projeto supõe Ts constante.
- **Medição de velocidade:** por diferença de contagens, a resolução é $2\pi/(\text{CPR}\cdot T_s)$, cerca de 1,57 rad/s com 4000 contagens por volta a 1 kHz. Em velocidades baixas, um filtro ou a medição por tempo entre pulsos melhora o sinal. Um filtro acrescenta dinâmica à malha: inclua-o em H(s) e refaça o projeto.
- **Tensão → PWM:** o controlador calcula volts. A conversão para duty usa a tensão do barramento, e o sentido vai para a ponte H. Se o barramento variar (bateria), meça e use o valor real na conversão.
- **Ligar a malha:** chame `controlador_reset()` e inicialize a contagem do encoder antes de habilitar a interrupção.

O mesmo firmware, compilado no PC contra um motor simulado com encoder quantizado, acompanha uma referência de 100 rad/s e estabiliza nela. A medição oscila de ±1 contagem, ou seja, cerca de ±1,6 rad/s.

---

## Resumo do fluxo

| Etapa | Onde, na ferramenta | Resultado neste exemplo |
|---|---|---|
| Modelo | campo G(s) | $G(s) = 3\cdot10^6/(s^2 + 4000{,}5 s + 92\,000)$ |
| Requisitos | Requisitos | Mp ≤ 10 %, ts ≤ 80 ms, MF ≥ 60° |
| Projeto contínuo | Sintonia PID (PI) | ωc = 100 rad/s, MF 75° → Mp 8,5 % |
| Discretização | Discretizar… | 1 kHz, ZOH + Tustin, atraso z⁻¹ → Mp 10,4 % ✗ |
| Reprojeto | Sintonia PID no modo discreto | MF 80° no contínuo → 71,4° discreto, Mp 6,5 % ✓ |
| Código | Exportar → Código C | `controlador_velocidade.h` |
| Teste no PC | `sim_pc.c` | mesma resposta da ferramenta; anti-windup verificado |
| Microcontrolador | `firmware_exemplo.cpp` | interrupção de 1 kHz: aplica, mede, calcula |
