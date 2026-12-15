# SISO Designer

Ferramenta interativa de projeto de controladores SISO que roda inteiramente no navegador. É um equivalente funcional do **Control System Designer** (`sisotool`) do MATLAB: lugar das raízes, Bode e Nichols editáveis por arraste, resposta ao degrau em malha fechada atualizada em tempo real, requisitos de projeto e exportação para MATLAB.

Não precisa de instalação, servidor nem MATLAB. É um único arquivo `index.html`, sem dependências.

**▶ Acesse online: [thainanst.github.io/SISODesigner](https://thainanst.github.io/SISODesigner/)**

**Tutorial para fazer junto:** [abrir no navegador](https://thainanst.github.io/SISODesigner/docs/tutorial.html) (ou [ler no GitHub](docs/tutorial.md)). Controle de velocidade de um motor CC, do modelo da planta ao código no microcontrolador: projeto do PI, discretização a 1 kHz, código C gerado, teste no PC e firmware. A página abre a ferramenta ao lado, e cada passo tem um link que carrega o estado correspondente.

![Captura de tela do SISO Designer](docs/screenshot.png)

## Recursos

### Arquitetura da malha
- Blocos **F** (pré-filtro), **C** (compensador), **G** (planta) e **H** (sensor).
- **Configuração 1**: C no ramo direto.
- **Configuração 2**: C no ramo de realimentação.

### Editor do lugar das raízes
- Arraste os **polos de malha fechada** (quadrados magenta) ao longo do lugar para mudar o ganho K.
- Arraste os **polos e zeros do compensador** (× e ○ vermelhos) para mover a dinâmica. Os pares complexos se movem junto com o conjugado.
- Clique direito para adicionar polo real, par de polos complexos, integrador, zero real, par de zeros complexos, diferenciador, avanço (lead), atraso (lag) ou notch.
- Grade ζ/ωn opcional (equivalente ao `sgrid`).
- Ganho negativo desenha o lugar complementar.

### Editor de Bode de malha aberta (L = C·G·H)
- Arraste a curva de magnitude para cima ou para baixo para mudar o ganho.
- Arraste os marcadores do compensador: na horizontal muda ω; na vertical muda ζ dos pares complexos.
- Margem de ganho e margem de fase com as frequências de cruzamento, marcadas no gráfico.
- Indicação de malha fechada estável ou instável, calculada pelos polos de malha fechada e não só pelas margens.

### Nichols e Bode de malha fechada
- **Nichols** de malha aberta com contornos de |T| constante (equivalente ao `ngrid`) e ganho ajustável por arraste.
- **Bode de malha fechada** r→y, com a banda de −3 dB.

### Resposta ao degrau
- Respostas **r→y**, **r→u** (esforço de controle) e **d→y** (distúrbio na entrada da planta).
- Características: sobressinal, tempo de subida (10–90 %), tempo de acomodação (2 %), pico, valor final e erro em regime.
- Tempo final automático, calculado pelos polos dominantes, ou definido manualmente.
- **Botão direito no gráfico**, como no MATLAB:
  - **Sistemas**: liga e desliga r→y, r→u e d→y;
  - **Características**: resposta de pico (com sobressinal), tempo de acomodação, tempo de subida e regime permanente, com marcador e linhas pontilhadas para cada resposta;
  - **Opções das características**: faixa da acomodação (padrão 2 %) e limites da subida (padrão 10 a 90 %), com as mesmas definições do `stepinfo`;
  - **Normalizar**, **Grade**, **Especificar tempo final**, **Vista completa**, **Eixos**, **Exportar PDF** e **Requisitos**.
- **Rótulos de dados**: clique num marcador para fixar um rótulo com o valor (por exemplo, amplitude, sobressinal e tempo do pico), ou clique em qualquer ponto da curva para marcar t e y. Clique no rótulo para apagá-lo. Os rótulos também saem no PDF.

### Requisitos de projeto
As regiões proibidas aparecem sombreadas em amarelo, como no MATLAB:
- **Lugar das raízes**: tempo de acomodação, sobressinal (convertido em ζ mínimo), ζ mínimo e ωn mínimo e máximo.
- **Degrau**: sobressinal, tempo de subida e tempo de acomodação.
- **Bode**: margem de fase e margem de ganho mínimas.

Cada requisito mostra se está atendido (✓) ou não (✗).

### Compensador nas formas zpk e PID
- **Aba Polos e zeros**: ganho e tabela de polos e zeros, com ζ e ωn editáveis.
- **Aba PID**: mostra e edita o mesmo C(s) como PID, em duas formas:
  - **paralela**: C(s) = Kp + Ki/s + Kd·s/(Tf·s + 1);
  - **padrão (ISA)**: C(s) = Kp·(1 + 1/(Ti·s) + Td·s/((Td/N)·s + 1)).
- As duas abas ficam sincronizadas: arrastar um polo ou zero atualiza Kp, Ki, Kd e Tf, e editar Kp, Ki, Kd e Tf move os polos e zeros. P, PI, PD, PID ideal e PID com filtro são reconhecidos automaticamente; compensadores lead também aparecem como PD com filtro.

### Projeto digital (tempo discreto)
Projete em contínuo e depois clique em **Discretizar…**:
- **Período de amostragem** Ts (ou fs) e **atraso de cálculo** opcional de uma amostra (z⁻¹), típico de DSP e microcontrolador.
- **Planta G·H**: ZOH por padrão, que é como o conversor D/A ou o PWM a enxerga (exato nos instantes de amostragem). Também Tustin e casamento de polos e zeros.
- **Controlador C e pré-filtro F**: Tustin, Tustin com correção de frequência em ω₀, casamento de polos e zeros, ZOH, Euler para trás e para frente.
- A janela estima, antes de aplicar, a fase perdida em ωc pelo ZOH (≈ ωc·Ts/2) e pelo atraso (≈ ωc·Ts), e avisa quando fs/fc é baixo.

Depois de discretizar:
- **Lugar das raízes no plano z**, com círculo unitário, grade ζ/ωn discreta (`zgrid`) e regiões de requisito levadas para o plano z.
- **Bode discreto** até π/Ts, com MG e MF do sistema amostrado e a curva contínua tracejada para comparação.
- **Degrau**: amostras (pontos) e saída contínua da planta entre amostras (simulação híbrida exata), r→u em escada e o projeto contínuo tracejado. O rodapé mostra o sobressinal da saída contínua e o das amostras.
- **Duas formas de editar**: **C(s) · emulação** (você edita C(s) e C(z) é recalculado) ou **C(z) · direto** (você arrasta os polos e zeros de C(z)).
- **Exportar**: código MATLAB com `c2d` (e `c2dOptions` para a correção de frequência) e **código C** do controlador: equação de diferenças em forma direta, compatível com C99 e C++, com `controlador_reset()`, saturação configurável que já faz o anti-windup (`CTRL_U_MIN`/`CTRL_U_MAX`) e tipo numérico configurável (`CTRL_REAL`, `double` ou `float`). Veja o [tutorial](docs/tutorial.md).
- **Voltar ao contínuo** a qualquer momento: o projeto contínuo nunca é alterado pela discretização.

A discretização foi conferida contra o `python-control` (ZOH, Tustin, Tustin com correção de frequência e Euler), assim como as margens e o sobressinal do sistema discreto.

### Eixos e exportação de figuras
- **Auto** em cada gráfico liga ou desliga a auto-escala contínua. Zoom e movimento desligam a auto-escala só daquele gráfico, e a vista fica fixa enquanto você arrasta polos e ganhos.
- **Eixos…**: limites x e y digitados à mão (no Bode, o eixo de frequência é compartilhado por magnitude e fase).
- **Auto-escala tudo** na barra superior.
- **PDF**: exporta cada figura em **PDF vetorial recortado**, com largura, altura (cm) e fonte (pt) escolhidas, fundo branco e cores do tema claro, pronto para `\includegraphics` no LaTeX. O zoom atual é mantido.

### Outros
- **Desfazer/refazer** (Ctrl+Z / Ctrl+Y).
- **Designs guardados**, com sobreposição da resposta ao degrau para comparar.
- **Sintonia PID por margem de fase**: P, PI, PD e PID com filtro derivativo N.
- **Exportação para MATLAB**: gera `tf`, `zpk`, `pid`/`pidstd` (quando C é um PID), `feedback`, `margin`, `stepinfo` e `sisotool(G, C, H, F)` para abrir o mesmo design no MATLAB.
- **Persistência local**: o projeto fica salvo no navegador (`localStorage`, separado em cada navegador). Um estado salvo inválido é descartado ao abrir; **Ajuda → Restaurar padrões** apaga tudo. A versão aparece no topo da página (ex.: v1.3): se ela não bater com a do repositório, recarregue com Ctrl+Shift+R.
- **Exemplos prontos**: planta clássica, motor CC, sistema oscilatório, pêndulo instável, fase não mínima, duplo integrador, conversor buck e planta térmica com atraso aproximado por Padé.

## Como usar

### Online
Acesse **[https://thainanst.github.io/SISODesigner/](https://thainanst.github.io/SISODesigner/)**. Funciona em qualquer navegador moderno, também em tablet.

Código-fonte: [github.com/ThainanST/SISODesigner](https://github.com/ThainanST/SISODesigner).

### Localmente
Clone o repositório e abra o `index.html` no navegador. Não precisa de servidor.

```bash
git clone https://github.com/ThainanST/SISODesigner.git
```

### Entrada de funções de transferência
Os campos G(s), H(s) e F(s) aceitam três formatos:

| Formato | Exemplo |
|---|---|
| Expressão em `s` | `10/(s*(s+2)*(s+10))`, `(-s+1)/((s+1)*(s+2))`, `1/s^2` |
| Coeficientes (estilo MATLAB) | `tf([1 2], [1 3 2])` |
| Zeros, polos e ganho | `zpk([-1+2i -1-2i], [0 -3], 2)` |

Multiplicação implícita (`2s`), potências inteiras (inclusive negativas) e números em notação científica (`1e-8`) são aceitos.

### Interações

| Ação | Como |
|---|---|
| Mudar o ganho | Arrastar um quadrado magenta no lugar das raízes, ou a curva no Bode ou no Nichols |
| Mover polo/zero do compensador | Arrastar o marcador vermelho |
| Adicionar dinâmica | Botões da barra superior e clique no gráfico, clique direito, ou o painel do compensador |
| Apagar polo/zero | Modo **Apagar** e clique, ou ✕ na tabela |
| Zoom | Roda do mouse (Shift + roda: só o eixo horizontal) |
| Mover a vista | Arrastar em área vazia |
| Auto-escala | Botão **Auto** do gráfico, **Auto-escala tudo**, ou duplo clique em área vazia |
| Limites manuais | Botão **Eixos…** |
| Exportar figura | Botão **PDF** (PDF vetorial para LaTeX) |
| Maximizar um gráfico | Botão ⤢ no canto do painel |
| Voltar ao modo Arrastar | Esc |
| Apagar o projeto salvo no navegador | **Ajuda → Restaurar padrões** |

## Métodos numéricos

Tudo é calculado em JavaScript puro, sem bibliotecas externas.

- **Raízes de polinômios**: método de Aberth–Ehrlich. No lugar das raízes, cada passo de ganho parte das raízes do passo anterior, o que mantém a continuidade dos ramos. Os ramos são associados por menor distância.
- **Lugar das raízes**: ganho em escala logarítmica, com refinamento adaptativo onde os ramos se movem rápido, como perto de pontos de separação.
- **Resposta em frequência**: avaliação direta de L(jω) em grade logarítmica, com pontos extras perto de polos e zeros pouco amortecidos. A fase é desdobrada e ancorada pelo número de integradores ou diferenciadores.
- **Margens**: interpolação dos cruzamentos de 0 dB e de −180° + k·360°.
- **Resposta ao degrau**: realização em forma canônica controlável e discretização **exata por ZOH**, com exponencial de matriz por Padé (6,6) e *scaling and squaring*. Funciona bem mesmo com sistemas rígidos (*stiff*), como conversores chaveados.
- **Sintonia PID**: impõe L(jωc) = 1∠(−180° + MF). O PID usa Ti = 4·Td (zero duplo); o ganho é recalculado depois de incluir o filtro derivativo.

## Validação

Planta `1/(s(s+1)(s+5))` com K = 1:

| Grandeza | SISO Designer | Valor analítico |
|---|---|---|
| Margem de ganho | 29,5 dB | 20·log₁₀(30) = 29,54 dB |
| Frequência de cruzamento de fase | 2,24 rad/s | √5 = 2,236 rad/s |

Para conferir qualquer design no MATLAB, use o botão **Exportar** e rode o script gerado.

## Testes

A pasta `tests/` tem testes automáticos que abrem o `index.html` num Chromium sem janela e conferem:
- números conhecidos (margens e resposta ao degrau da planta clássica, ganho crítico K = 30);
- o leitor de funções de transferência (`s`, `tf`, `zpk`);
- a conversão PID ⇄ polos e zeros nas formas paralela e padrão, a sintonia PI e a exportação para MATLAB;
- o modo discreto: `c2d` contra valores do `python-control`, margens e sobressinal discretos, todos os métodos de discretização, edição direta de C(z), arraste no plano z, sensor dinâmico, configuração 2 e o código C gerado (compilado com `gcc`, quando disponível);
- interações: arrastar um polo de malha fechada, menu de contexto, desfazer, zoom que não se perde, eixos manuais;
- o layout do gráfico de degrau em três larguras de tela;
- a exportação dos quatro gráficos em PDF (estrutura do arquivo e tamanho da página).

Para rodar:

```bash
pip install -r tests/requirements.txt
python -m playwright install chromium
pytest tests -v
```

O GitHub Actions (`.github/workflows/testes.yml`) roda os mesmos testes a cada push.

## Limitações

Em relação ao Control System Designer do MATLAB, ainda não há:
- importação de uma planta já discreta (a discretização parte sempre da planta contínua);
- atraso de transporte exato (use aproximação de Padé na própria expressão da planta);
- sintonia por LQG, IMC ou otimização;
- múltiplas malhas e sistemas MIMO;
- importação direta do workspace do MATLAB.

## Projetos relacionados

- [python-control](https://github.com/python-control/python-control): biblioteca Python com uma função `control.sisotool` inspirada no MATLAB.
- [Interactive Root Locus (Georgia Tech)](https://bonnie.ece.gatech.edu/book/OnlineDemos/InteractiveRootLocus/applet.html): applet de lugar das raízes com polos e zeros arrastáveis.

## Estrutura

```
index.html                  aplicação completa (HTML, CSS e JavaScript)
README.md                   este arquivo
docs/screenshot.png         captura de tela usada no README
docs/tutorial.md            tutorial: motor CC, do modelo ao código no microcontrolador
docs/tutorial.html          o mesmo tutorial como página, para fazer junto com a ferramenta
docs/build_tutorial.py      copia o tutorial.md para dentro do tutorial.html (rode após editar o .md)
docs/vendor/                marked e KaTeX (licença MIT), usados pela página do tutorial
docs/tutorial/              figuras, código C gerado, teste no PC e firmware de exemplo
tests/test_siso.py          testes automáticos (pytest + Playwright)
tests/requirements.txt      dependências dos testes
.github/workflows/testes.yml  roda os testes no GitHub Actions
```

## Licença

A definir.

---

MATLAB, Simulink e Control System Designer são marcas registradas da The MathWorks, Inc. Este projeto é independente e não tem vínculo com a MathWorks.
