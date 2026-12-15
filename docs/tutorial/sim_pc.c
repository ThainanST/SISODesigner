/*
 * Teste no PC do controlador de velocidade (tutorial do SISO Designer).
 *
 * Simula, nos instantes de amostragem, a malha fechada formada por:
 *   - a planta discretizada por ZOH com Ts = 1 ms (motor CC, entrada em V, saída em rad/s):
 *       Gd(z) = (0.5627969773 z + 0.1688449793) / (z^2 -0.9958694634 z +0.01830648336)
 *   - 1 amostra de atraso de cálculo (u calculado em k é aplicado em k+1);
 *   - o controlador gerado pelo SISO Designer (controlador_velocidade.h).
 *
 * Compilar e rodar:
 *   gcc -std=c99 -O2 -Wall sim_pc.c -o sim_pc && ./sim_pc > resposta.csv
 *
 * Colunas: t [s], referência, y sem saturação, y com saturação e anti-windup,
 *          y com saturação sem anti-windup, u aplicado (com anti-windup) [V]
 */
#include <stdio.h>

#define U_LIM 12.0                 /* tensão do barramento da ponte H [V] */
#define CTRL_U_MAX ( U_LIM)
#define CTRL_U_MIN (-U_LIM)
#include "controlador_velocidade.h"

/* Planta discreta: y[k] = -a1 y[k-1] - a2 y[k-2] + b1 u[k-1] + b2 u[k-2] */
static const double gb1 = 0.5627969772827905, gb2 = 0.1688449792580332;
static const double ga1 = -0.9958694633577778, ga2 = 0.018306483358363147;

typedef struct { double y1, y2, u1, u2; } planta_t;
static double planta_passo(planta_t *p, double u_aplicado)
{
    double y = -ga1 * p->y1 - ga2 * p->y2 + gb1 * p->u1 + gb2 * p->u2;
    p->y2 = p->y1; p->y1 = y; p->u2 = p->u1; p->u1 = u_aplicado;
    return y;
}

/* PI com saturação só na saída (sem anti-windup), para comparar */
static double pi_sem_aw_u1, pi_sem_aw_e1;
static double pi_sem_antiwindup(double e)
{
    double u = pi_sem_aw_u1 + ctrl_b[0] * e + ctrl_b[1] * pi_sem_aw_e1;  /* integra sem limite */
    pi_sem_aw_u1 = u; pi_sem_aw_e1 = e;
    return u > U_LIM ? U_LIM : (u < -U_LIM ? -U_LIM : u);
}

int main(void)
{
    const double Ts = 0.001, r = 300.0;      /* degrau de 300 rad/s (~2860 rpm) */
    planta_t lin = {0}, sat = {0}, naw = {0};
    double u_lin = 0, u_sat = 0, u_naw = 0;  /* valores a aplicar na próxima amostra */
    double e1_lin = 0, u1_lin = 0;           /* PI linear (sem limite), mesmos coeficientes */
    int k;
    controlador_reset();
    printf("t,r,y_linear,y_antiwindup,y_sem_antiwindup,u_antiwindup\n");
    for (k = 0; k <= 300; k++) {
        /* 1) aplica o u calculado na amostra anterior (atraso de cálculo) e mede y[k] */
        double y_lin = planta_passo(&lin, u_lin);
        double y_sat = planta_passo(&sat, u_sat);
        double y_naw = planta_passo(&naw, u_naw);
        double u_aplicado = u_sat;
        /* 2) calcula o novo u */
        double el = r - y_lin;
        double ul = u1_lin + ctrl_b[0] * el + ctrl_b[1] * e1_lin;
        u1_lin = ul; e1_lin = el; u_lin = ul;
        u_sat = controlador_passo(r - y_sat);          /* código gerado: satura e não acumula */
        u_naw = pi_sem_antiwindup(r - y_naw);
        printf("%.4f,%.1f,%.6f,%.6f,%.6f,%.4f\n", k * Ts, r, y_lin, y_sat, y_naw, u_aplicado);
    }
    return 0;
}
