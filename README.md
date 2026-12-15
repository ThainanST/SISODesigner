<p align="center">
  <img src="docs/banner.svg" alt="SISO Designer — o sisotool do MATLAB no navegador: arraste polos e zeros e veja a resposta na hora" width="100%">
</p>

<p align="center">
  <a href="https://thainanst.github.io/SISODesigner/"><b>🚀 Abrir o SISO Designer</b></a>
  &nbsp;·&nbsp;
  <a href="https://thainanst.github.io/SISODesigner/docs/tutorial.html">🎓 Tutorial: do motor ao microcontrolador</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ThainanST/SISODesigner/issues">🐞 Reportar um erro</a>
</p>

---

## 🎛️ O que é isso?

Uma ferramenta de **projeto de controladores SISO** que roda inteira no navegador. É um equivalente funcional do **Control System Designer** (`sisotool`) do MATLAB:

- lugar das raízes, Bode e Nichols **editáveis por arraste**;
- resposta ao degrau em malha fechada **atualizada em tempo real**;
- requisitos de projeto, compensador em forma **zpk ou PID**;
- **projeto digital** com geração de **código C** para o microcontrolador;
- exportação para **MATLAB**.

Não precisa de instalação, servidor nem MATLAB: é um único arquivo `index.html`, sem dependências. Funciona no computador e no tablet. 💻

<p align="center">
  <img src="docs/screenshot.png" alt="SISO Designer: arquitetura da malha, lugar das raízes, Bode de malha aberta, degrau em malha fechada e Bode de malha fechada, com o compensador na forma PID" width="100%">
</p>

---

## 🎓 Tutorial para fazer junto

**Controle de velocidade de um motor CC, do modelo da planta ao código no microcontrolador**: projeto do PI, discretização a 1 kHz, código C gerado, teste no PC e firmware.

A página do tutorial abre a ferramenta ao lado, e **cada passo tem um link que carrega o estado correspondente**. Dá para seguir clicando.

👉 [Abrir o tutorial no navegador](https://thainanst.github.io/SISODesigner/docs/tutorial.html) · [ler no GitHub](docs/tutorial.md)

<p align="center">
  <img src="docs/tutorial/03-pi-mf75.png" alt="Tutorial: PI do motor CC projetado com margem de fase de 75 graus" width="32%">
  <img src="docs/tutorial/05-discreto-1khz.png" alt="Tutorial: o mesmo controlador discretizado a 1 kHz, com o lugar das raízes no plano z" width="32%">
  <img src="docs/tutorial/07-exportar-c.png" alt="Tutorial: exportação do controlador discreto como código C" width="32%">
</p>

---

## 🔁 Arquitetura da malha

- Blocos **F** (pré-filtro), **C** (compensador), **G** (planta) e **H** (sensor).
- **Configuração 1**: C no ramo direto.
- **Configuração 2**: C no ramo de realimentação.

---

## ✖️ Lugar das raízes

- Arraste os **polos de malha fechada** (quadrados magenta 🟪) ao longo do lugar para mudar o ganho K.
- Arraste os **polos e zeros do compensador** (× e ○ vermelhos) para mover a dinâmica. Os pares complexos se movem junto com o conjugado.
- **Clique direito** para adicionar: polo real, par de polos complexos, integrador, zero real, par de zeros complexos, diferenciador, avanço (*lead*), atraso (*lag*) ou *notch*.
- Grade ζ/ωn opcional (equivalente ao `sgrid`).
- Ganho negativo desenha o lugar complementar.

---

## 📉 Bode, Nichols e malha fechada

**Bode de malha aberta** (L = C·G·H):
- arraste a curva de magnitude para cima ou para baixo para mudar o ganho;
- arraste os marcadores do compensador: na horizontal muda ω; na vertical muda ζ dos pares complexos;
- margem de ganho e margem de fase, com as frequências de cruzamento marcadas no gráfico;
- indicação de malha fechada **estável ou instável**, calculada pelos polos de malha fechada e não só pelas margens.

**Nichols** de malha aberta com contornos de |T| constante (equivalente ao `ngrid`) e ganho ajustável por arraste.

**Bode de malha fechada** r→y, com a banda de −3 dB.

---

## 📈 Resposta ao degrau

- Respostas **r→y**, **r→u** (esforço de controle) e **d→y** (distúrbio na entrada da planta).
- Características: sobressinal, tempo de subida (10–90 %), tempo de acomodação (2 %), pico, valor final e erro em regime.
- Tempo final automático, calculado pelos polos dominantes, ou definido à mão.
- **Botão direito no gráfico**, como no MATLAB:
  - **Sistemas**: liga e desliga r→y, r→u e d→y;
  - **Características**: pico (com sobressinal), acomodação, subida e regime, com marcador e linhas pontilhadas para cada resposta;
  - **Opções das características**: faixa da acomodação (padrão 2 %) e limites da subida (padrão 10 a 90 %), com as mesmas definições do `stepinfo`;
  - **Normalizar**, **Grade**, **Especificar tempo final**, **Vista completa**, **Eixos**, **Exportar PDF** e **Requisitos**.
- **Rótulos de dados**: clique num marcador para fixar um rótulo com o valor, ou em qualquer ponto da curva para marcar t e y. Clique no rótulo para apagá-lo. Os rótulos também saem no PDF.

---

## 🎯 Requisitos de projeto

As regiões proibidas aparecem **sombreadas em amarelo**, como no MATLAB, e cada requisito mostra se está atendido (✓) ou não (✗):

| Gráfico | Requisitos |
| --- | --- |
| Lugar das raízes | tempo de acomodação, sobressinal (convertido em ζ mínimo), ζ mínimo, ωn mínimo e máximo |
| Degrau | sobressinal, tempo de subida, tempo de acomodação |
| Bode | margem de fase e margem de ganho mínimas |

---

## 🧮 Compensador nas formas zpk e PID

- **Aba Polos e zeros**: ganho e tabela de polos e zeros, com ζ e ωn editáveis.
- **Aba PID**: mostra e edita o mesmo C(s) como PID, em duas formas:
  - **paralela**: C(s) = Kp + Ki/s + Kd·s/(Tf·s + 1);
  - **padrão (ISA)**: C(s) = Kp·(1 + 1/(Ti·s) + Td·s/((Td/N)·s + 1)).
- As duas abas ficam **sincronizadas**: arrastar um polo ou zero atualiza Kp, Ki, Kd e Tf, e editar Kp, Ki, Kd e Tf move os polos e zeros.
- P, PI, PD, PID ideal e PID com filtro são reconhecidos automaticamente; compensadores *lead* também aparecem como PD com filtro.
- **Sintonia PID por margem de fase**: P, PI, PD e PID com filtro derivativo N.

---

## 🔢 Projeto digital (tempo discreto)

Projete em contínuo e depois clique em **Discretizar…**:

| Opção | Escolhas |
| --- | --- |
| Amostragem | período Ts (ou fs) e **atraso de cálculo** opcional de uma amostra (z⁻¹), típico de DSP e microcontrolador |
| Planta G·H | **ZOH** (padrão: é como o D/A ou o PWM a enxerga, exato nos instantes de amostragem), Tustin, casamento de polos e zeros |
| Controlador C e pré-filtro F | Tustin, Tustin com correção de frequência em ω₀, casamento de polos e zeros, ZOH, Euler para trás e para frente |

Antes de aplicar, a janela estima a fase perdida em ωc pelo ZOH (≈ ωc·Ts/2) e pelo atraso (≈ ωc·Ts), e avisa quando fs/fc é baixo.

Depois de discretizar:
- **Lugar das raízes no plano z**, com círculo unitário, grade ζ/ωn discreta (`zgrid`) e regiões de requisito levadas para o plano z.
- **Bode discreto** até π/Ts, com MG e MF do sistema amostrado e a curva contínua tracejada para comparação.
- **Degrau**: amostras (pontos) e saída contínua da planta entre amostras (simulação híbrida exata), r→u em escada e o projeto contínuo tracejado. O rodapé mostra o sobressinal da saída contínua e o das amostras.
- **Duas formas de editar**: **C(s) · emulação** (você edita C(s) e C(z) é recalculado) ou **C(z) · direto** (você arrasta os polos e zeros de C(z)).
- **Voltar ao contínuo** a qualquer momento: o projeto contínuo nunca é alterado pela discretização.

### 💾 Código C para o microcontrolador

A exportação gera o controlador como **equação de diferenças em forma direta**, compatível com C99 e C++:

- `controlador_passo()` e `controlador_reset()`;
- **saturação configurável que já faz o anti-windup** (`CTRL_U_MIN` / `CTRL_U_MAX`);
- tipo numérico configurável (`CTRL_REAL`: `double` ou `float`).

Também sai o código MATLAB com `c2d` (e `c2dOptions` para a correção de frequência). Veja o [tutorial](docs/tutorial.md).

> A discretização foi conferida contra o `python-control` (ZOH, Tustin, Tustin com correção de frequência e Euler), assim como as margens e o sobressinal do sistema discreto.

---

## 🖼️ Eixos e figuras para o relatório

- **Auto** em cada gráfico liga ou desliga a auto-escala. Zoom e movimento desligam a auto-escala só daquele gráfico, e a vista fica fixa enquanto você arrasta polos e ganhos.
- **Eixos…**: limites x e y digitados à mão (no Bode, a frequência é compartilhada por magnitude e fase).
- **Auto-escala tudo** na barra superior.
- **PDF**: exporta cada figura em **PDF vetorial recortado**, com largura, altura (cm) e fonte (pt) escolhidas, fundo branco e cores do tema claro. Fica pronto para `\includegraphics` no LaTeX, mantendo o zoom atual. 📄

---

## 🧰 E mais

- **Desfazer/refazer** (Ctrl+Z / Ctrl+Y).
- **Designs guardados**, com sobreposição da resposta ao degrau para comparar.
- **Exportação para MATLAB**: gera `tf`, `zpk`, `pid`/`pidstd` (quando C é um PID), `feedback`, `margin`, `stepinfo` e `sisotool(G, C, H, F)` para abrir o mesmo design no MATLAB.
- **Exemplos prontos**: planta clássica, motor CC, sistema oscilatório, pêndulo instável, fase não mínima, duplo integrador, conversor buck e planta térmica com atraso aproximado por Padé.
- **Fica salvo no navegador** (`localStorage`, separado em cada navegador). Um estado salvo inválido é descartado ao abrir; **Ajuda → Restaurar padrões** apaga tudo.

---

## ✍️ Como escrever G(s), H(s) e F(s)

| Formato | Exemplo |
| --- | --- |
| Expressão em `s` | `10/(s*(s+2)*(s+10))`, `(-s+1)/((s+1)*(s+2))`, `1/s^2` |
| Coeficientes (estilo MATLAB) | `tf([1 2], [1 3 2])` |
| Zeros, polos e ganho | `zpk([-1+2i -1-2i], [0 -3], 2)` |

Multiplicação implícita (`2s`), potências inteiras (inclusive negativas) e notação científica (`1e-8`) são aceitas.

---

## 🖱️ Interações

| Ação | Como |
| --- | --- |
| Mudar o ganho | arrastar um quadrado magenta no lugar das raízes, ou a curva no Bode ou no Nichols |
| Mover polo/zero do compensador | arrastar o marcador vermelho |
| Adicionar dinâmica | botões da barra superior e clique no gráfico, clique direito, ou o painel do compensador |
| Apagar polo/zero | modo **Apagar** e clique, ou ✕ na tabela |
| Zoom | roda do mouse (Shift + roda: só o eixo horizontal) |
| Mover a vista | arrastar em área vazia |
| Auto-escala | botão **Auto** do gráfico, **Auto-escala tudo**, ou duplo clique em área vazia |
| Limites manuais | botão **Eixos…** |
| Exportar figura | botão **PDF** (vetorial, para LaTeX) |
| Maximizar um gráfico | botão ⤢ no canto do painel |
| Voltar ao modo Arrastar | <kbd>Esc</kbd> |
| Desfazer / refazer | <kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd> |
| Apagar o projeto salvo | **Ajuda → Restaurar padrões** |

---

## ✅ Validação

Planta `1/(s(s+1)(s+5))` com K = 1:

| Grandeza | SISO Designer | Valor analítico |
| --- | --- | --- |
| Margem de ganho | 29,5 dB | 20·log₁₀(30) = 29,54 dB |
| Frequência de cruzamento de fase | 2,24 rad/s | √5 = 2,236 rad/s |

Para conferir qualquer design no MATLAB, use o botão **Exportar** e rode o script gerado.

---

## 🚧 Limitações

Em relação ao Control System Designer do MATLAB, ainda não há:
- importação de uma planta já discreta (a discretização parte sempre da planta contínua);
- atraso de transporte exato (use aproximação de Padé na própria expressão da planta);
- sintonia por LQG, IMC ou otimização;
- múltiplas malhas e sistemas MIMO;
- importação direta do workspace do MATLAB.

---

## 🙋 Achou algo estranho?

Margem que não bate com o MATLAB, polo que pula de ramo, gráfico que some, código C que não compila? Ajude a melhorar!
👉 [Abra uma issue aqui](https://github.com/ThainanST/SISODesigner/issues).

Para resolver mais rápido, conte na issue:

- **o que aconteceu** e **o que você esperava** (se for um número, qual deveria dar e de onde veio: MATLAB, `python-control`, conta à mão);
- **como repetir**: G(s), H(s), F(s), o compensador e a configuração. O botão **Exportar → MATLAB** gera tudo isso de uma vez, é só colar na issue;
- a **versão** que aparece no topo da página (ex.: v1.4);
- **navegador e sistema** (ex.: Chrome no Windows);
- se puder, um **print** ou o **PDF** da figura.

> **Dica:** se algo parece desatualizado, confira a versão no topo da página. Se ela não bater com a do repositório, recarregue com <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>R</kbd>.

<details>
<summary>🛠️ Para quem vai manter o projeto</summary>

<br>

**Rodar localmente:** clone o repositório e abra o `index.html` no navegador. Não precisa de servidor.

```bash
git clone https://github.com/ThainanST/SISODesigner.git
```

**Métodos numéricos** (tudo em JavaScript puro, sem bibliotecas):

- **Raízes de polinômios**: método de Aberth–Ehrlich. No lugar das raízes, cada passo de ganho parte das raízes do passo anterior, o que mantém a continuidade dos ramos; os ramos são associados por menor distância.
- **Lugar das raízes**: ganho em escala logarítmica, com refinamento adaptativo onde os ramos se movem rápido, como perto de pontos de separação.
- **Resposta em frequência**: L(jω) em grade logarítmica, com pontos extras perto de polos e zeros pouco amortecidos. A fase é desdobrada e ancorada pelo número de integradores ou diferenciadores.
- **Margens**: interpolação dos cruzamentos de 0 dB e de −180° + k·360°.
- **Resposta ao degrau**: forma canônica controlável e discretização **exata por ZOH**, com exponencial de matriz por Padé (6,6) e *scaling and squaring*. Funciona bem com sistemas rígidos (*stiff*), como conversores chaveados.
- **Sintonia PID**: impõe L(jωc) = 1∠(−180° + MF). O PID usa Ti = 4·Td (zero duplo); o ganho é recalculado depois de incluir o filtro derivativo.

**Testes:** a pasta `tests/` abre o `index.html` num Chromium sem janela e confere:
- números conhecidos (margens e degrau da planta clássica, ganho crítico K = 30);
- o leitor de funções de transferência (`s`, `tf`, `zpk`);
- PID ⇄ polos e zeros nas formas paralela e padrão, a sintonia PI e a exportação para MATLAB;
- o modo discreto: `c2d` contra o `python-control`, margens e sobressinal discretos, todos os métodos, edição direta de C(z), arraste no plano z, sensor dinâmico, configuração 2 e o código C gerado (compilado com `gcc`, quando disponível);
- interações: arrastar um polo de malha fechada, menu de contexto, desfazer, zoom que não se perde, eixos manuais;
- o layout do degrau em três larguras de tela e a exportação dos quatro gráficos em PDF.

```bash
pip install -r tests/requirements.txt
python -m playwright install chromium
pytest tests -v
```

**Estrutura:**

| Arquivo | Papel |
| --- | --- |
| `index.html` | aplicação completa (HTML, CSS e JavaScript) |
| `docs/banner.svg`, `docs/screenshot.png` | imagens deste README |
| `docs/tutorial.md` | tutorial: motor CC, do modelo ao código no microcontrolador |
| `docs/tutorial.html` | o mesmo tutorial como página, para fazer junto com a ferramenta |
| `docs/build_tutorial.py` | copia o `tutorial.md` para dentro do `tutorial.html` (rode após editar o `.md`) |
| `docs/vendor/` | marked e KaTeX (licença MIT), usados pela página do tutorial |
| `docs/tutorial/` | figuras, código C gerado, teste no PC e firmware de exemplo |
| `tests/test_siso.py`, `tests/requirements.txt` | testes automáticos (pytest + Playwright) e dependências |

</details>

---

## 🔗 Projetos relacionados

- [python-control](https://github.com/python-control/python-control): biblioteca Python com uma função `control.sisotool` inspirada no MATLAB.
- [Interactive Root Locus (Georgia Tech)](https://bonnie.ece.gatech.edu/book/OnlineDemos/InteractiveRootLocus/applet.html): applet de lugar das raízes com polos e zeros arrastáveis.

---

<p align="center">
  Feito com ⚡ por <b>Thainan Santos Theodoro</b><br>
  <b>Departamento de Engenharia Elétrica · DEELT/ICEA · UFOP</b><br>
  <sub>João Monlevade · Minas Gerais</sub>
</p>

<p align="center"><sub>MATLAB, Simulink e Control System Designer são marcas registradas da The MathWorks, Inc. Este projeto é independente e não tem vínculo com a MathWorks. · Licença: a definir.</sub></p>
