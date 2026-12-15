/*
 * Controle de velocidade de motor CC: exemplo de firmware (tutorial do SISO Designer)
 *
 * Estrutura válida para Arduino, ESP32, STM32 ou qualquer microcontrolador
 * com um timer periódico, um encoder e um PWM com ponte H.
 * As três funções de hardware (marcadas com HARDWARE) são as únicas que mudam
 * de uma placa para outra.
 *
 * Fluxo a cada Ts = 1 ms (interrupção de timer):
 *   1. aplica no PWM o u calculado na interrupção anterior
 *      (é exatamente o "atraso de cálculo de 1 amostra" usado no projeto);
 *   2. mede a velocidade pelo encoder;
 *   3. calcula o novo u com o controlador gerado pelo SISO Designer.
 */
#include <stdint.h>
#include <math.h>

/* ---- configuração do controlador gerado ------------------------------- */
#define V_BARRAMENTO 12.0f            /* tensão da ponte H [V] */
#define CTRL_REAL  float              /* MCU com FPU de precisão simples */
#define CTRL_U_MAX ( V_BARRAMENTO)    /* saturação = anti-windup do código gerado */
#define CTRL_U_MIN (-V_BARRAMENTO)
#include "controlador_velocidade.h"   /* incluir em um único arquivo .c/.cpp */

/* ---- parâmetros do hardware ------------------------------------------- */
#define TS_S            0.001f        /* período de amostragem: 1 kHz */
#define ENCODER_CPR     4000          /* contagens por volta (1000 linhas × 4) */
#define PWM_MAX         1000          /* resolução do PWM (contagem máxima) */
#define DOIS_PI         6.2831853f

/* ---- HARDWARE: adapte estas três funções à sua placa ------------------- */
int32_t encoder_ler_contagem(void);          /* contador de quadratura (32 bits) */
void    pwm_escrever(uint16_t duty, int sentido);  /* duty 0..PWM_MAX, sentido ±1 */
void    timer_1khz_iniciar(void (*isr)(void));     /* chama isr() a cada 1 ms */

/* ---- variáveis compartilhadas ------------------------------------------ */
static volatile float referencia_rad_s = 0.0f;   /* escrita pelo programa principal */
static volatile float velocidade_rad_s = 0.0f;   /* leitura para monitoramento */
static float u_proximo = 0.0f;                   /* u a aplicar na próxima interrupção */
static int32_t contagem_anterior = 0;

/* Converte tensão média desejada [V] em duty e sentido da ponte H. */
static void aplicar_tensao(float u)
{
    int sentido = (u >= 0.0f) ? 1 : -1;
    float duty = fabsf(u) / V_BARRAMENTO * (float)PWM_MAX;
    if (duty > (float)PWM_MAX) duty = (float)PWM_MAX;
    pwm_escrever((uint16_t)(duty + 0.5f), sentido);
}

/* Velocidade pela diferença de contagens em um período (resolução de
 * 2π/(CPR·Ts) ≈ 1,57 rad/s com os valores acima). */
static float medir_velocidade(void)
{
    int32_t c = encoder_ler_contagem();
    int32_t dc = c - contagem_anterior;   /* aritmética de 32 bits trata o estouro */
    contagem_anterior = c;
    return (float)dc * (DOIS_PI / ((float)ENCODER_CPR * TS_S));
}

/* Interrupção de 1 kHz: mantenha-a curta e sem printf. */
static void controle_isr(void)
{
    aplicar_tensao(u_proximo);                    /* 1. u[k-1] → PWM */
    float w = medir_velocidade();                 /* 2. mede ω[k] */
    velocidade_rad_s = w;
    float e = referencia_rad_s - w;               /* configuração 1: e = r − y */
    u_proximo = controlador_passo(e);             /* 3. u[k], já saturado em ±12 V */
}

void controle_iniciar(void)
{
    contagem_anterior = encoder_ler_contagem();
    controlador_reset();
    u_proximo = 0.0f;
    timer_1khz_iniciar(controle_isr);
}

void controle_referencia(float rad_s) { referencia_rad_s = rad_s; }
float controle_velocidade(void)       { return velocidade_rad_s; }

/*
 * Exemplo de ligação (Arduino):
 *
 *   void setup() { hardware_iniciar(); controle_iniciar(); controle_referencia(100.0f); }
 *   void loop()  { Serial.println(controle_velocidade()); delay(50); }
 *
 * Em STM32 (HAL), timer_1khz_iniciar() configura um TIM com período de 1 ms e
 * HAL_TIM_PeriodElapsedCallback() chama controle_isr(); o encoder pode usar
 * um TIM em modo encoder e o PWM um canal de outro TIM.
 */
