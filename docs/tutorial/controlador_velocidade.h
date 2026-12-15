/* Controlador discreto gerado pelo SISO Designer v1.4
 *   Ts = 0.001 s (fs = 1000 Hz), C(z) por Tustin
 *   C(z) = (b0 + b1 z^-1 + ...) / (1 + a1 z^-1 + ...)
 *   Equação de diferenças:
 *     u[k] = 0.129081·e[k] - 0.124074·e[k-1] + 1·u[k-1]
 *   Uso: chame controlador_passo(e) uma vez por período de amostragem,
 *   com e = r - y_medido (configuração 1).
 *   O projeto supõe 1 amostra de atraso de cálculo: aplique u na próxima interrupção.
 *   Saturação (anti-windup simples): defina CTRL_U_MIN e CTRL_U_MAX antes de
 *   incluir este arquivo; o u já limitado é o que entra no histórico.
 *   Para usar float (FPU de precisão simples), defina CTRL_REAL como float.
 */
#ifndef CTRL_REAL
#define CTRL_REAL double
#endif
#ifndef CTRL_U_MAX
#define CTRL_U_MAX (1e30)
#endif
#ifndef CTRL_U_MIN
#define CTRL_U_MIN (-1e30)
#endif
#define CTRL_NB 2
#define CTRL_NA 2
static const CTRL_REAL ctrl_b[CTRL_NB] = { 0.12908143349499279, -0.12407402718757089 };
static const CTRL_REAL ctrl_a[CTRL_NA] = { 1.0000000000000000, -1.0000000000000000 };
static CTRL_REAL ctrl_e[CTRL_NB];   /* e[k], e[k-1], ... */
static CTRL_REAL ctrl_u[CTRL_NA];   /* u[k], u[k-1], ... */

/* Zera a memória do controlador (chame ao ligar a malha). */
void controlador_reset(void)
{
    int i;
    for (i = 0; i < CTRL_NB; i++) ctrl_e[i] = 0;
    for (i = 0; i < CTRL_NA; i++) ctrl_u[i] = 0;
}

/* Um passo do controlador: recebe e[k] e devolve u[k] (já saturado). */
CTRL_REAL controlador_passo(CTRL_REAL e)
{
    int i;
    CTRL_REAL u = 0;
    for (i = CTRL_NB - 1; i > 0; i--) ctrl_e[i] = ctrl_e[i - 1];
    for (i = CTRL_NA - 1; i > 0; i--) ctrl_u[i] = ctrl_u[i - 1];
    ctrl_e[0] = e;
    for (i = 0; i < CTRL_NB; i++) u += ctrl_b[i] * ctrl_e[i];
    for (i = 1; i < CTRL_NA; i++) u -= ctrl_a[i] * ctrl_u[i];
    if (u > CTRL_U_MAX) u = CTRL_U_MAX;
    if (u < CTRL_U_MIN) u = CTRL_U_MIN;
    ctrl_u[0] = u;
    return u;
}
