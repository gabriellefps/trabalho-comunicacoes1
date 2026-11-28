import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert

from topico3 import demodular_discriminador


# ==========================================================
# T3 - FM: índice de modulação, largura de banda e ruído
# Tópico 4 - Validação sem ruído e experimento com AWGN
# ==========================================================


# 1. PARÂMETROS DA SIMULAÇÃO

fs = 500_000       # Frequência de amostragem (Hz)
fc = 30_000        # Frequência da portadora (Hz)
fm = 1_000         # Frequência da mensagem (Hz)

T = 1.0            # Duração do sinal (s)
Ac = 1.0           # Amplitude da portadora

betas = [1, 5]     # Índices de modulação

# 3. MODULADOR FM

def modular_fm(t, fc, fm, beta, Ac):

    fase = 2 * np.pi * fc * t
    fase += beta * np.sin(2 * np.pi * fm * t)

    return Ac * np.cos(fase)


# 4. DERIVADA ESPECTRAL

def derivar(sinal, fs):

    frequencias = np.fft.fftfreq(len(sinal), d=1/fs)
    espectro = np.fft.fft(sinal)

    derivada = np.fft.ifft(
        1j * 2 * np.pi * frequencias * espectro
    )

    return np.real(derivada)


# 5. DEMODULADOR FM

def demodular_fm(sinal, fs, fc, fm, beta, Ac):

    # Limitador de amplitude
    sinal_analitico = hilbert(sinal)

    amplitude = np.maximum(
        np.abs(sinal_analitico), 1e-12
    )

    sinal_limitado = Ac * np.real(
        sinal_analitico / amplitude
    )

    # Derivada do sinal
    derivada = derivar(sinal_limitado, fs)

    # Detector de envelope
    envelope = np.abs(hilbert(derivada))

    # Remoção da componente DC e correção do ganho
    mensagem_recuperada = (
        envelope / (2 * np.pi * Ac) - fc
    ) / (beta * fm)

    return mensagem_recuperada


# 6. CANAL PASSA-FAIXA E RUIDO AWGN

def filtrar_canal(sinal, amostragem, portadora, largura):

    if not 0 < portadora - largura / 2 < portadora + largura / 2 < amostragem / 2:
        raise ValueError("O canal deve ficar entre zero e Nyquist.")

    frequencias = np.fft.rfftfreq(len(sinal), 1 / amostragem)
    espectro = np.fft.rfft(sinal)

    espectro[np.abs(frequencias - portadora) > largura / 2] = 0

    return np.fft.irfft(espectro, n=len(sinal))


def adicionar_awgn(sinal_filtrado, amostragem, portadora, largura, snr_db, gerador):

    if not np.isfinite(snr_db) or not -30 <= snr_db <= 100:
        raise ValueError("Use uma SNR entre -30 e 100 dB.")

    # PSD bilateral N0/2: variancia antes do passa-faixa = N0 * fs / 2
    potencia_sinal = np.mean(sinal_filtrado**2)
    variancia = potencia_sinal * amostragem / (
        2 * largura * 10**(snr_db / 10)
    )

    ruido = gerador.normal(0, np.sqrt(variancia), len(sinal_filtrado))
    ruido = filtrar_canal(ruido, amostragem, portadora, largura)

    return sinal_filtrado + ruido, ruido


def ganho_teorico(beta):

    if not np.isfinite(beta) or beta <= 0:
        raise ValueError("O beta deve ser positivo e finito.")

    # SNR de entrada = C / (N0 * BT), BT = 2 * fm * (beta + 1)
    return 10 * np.log10(3 * beta**2 * (beta + 1))


def curvas_snr(
    tempo, amostragem, portadora, mensagem_hz, indices,
    entradas_db, repeticoes=3, semente=2026
):

    if repeticoes < 1 or len(set(indices)) != 2 or min(indices) <= 0:
        raise ValueError("Use dois betas positivos distintos e ao menos uma repeticao.")

    gerador = np.random.default_rng(semente)
    margem = max(1, int(0.05 * len(tempo)))
    miolo = slice(margem, -margem)
    resultados = []

    for beta in indices:

        largura = 2 * mensagem_hz * (beta + 1)
        sinal_fm = modular_fm(tempo, portadora, mensagem_hz, beta, 1)
        sinal_filtrado = filtrar_canal(sinal_fm, amostragem, portadora, largura)

        referencia = demodular_discriminador(
            sinal_filtrado, amostragem, portadora,
            beta * mensagem_hz, mensagem_hz
        )

        potencia_referencia = np.var(referencia[miolo])
        potencia_portadora = np.mean(sinal_filtrado[miolo]**2)
        entradas_medidas = []
        saidas_medidas = []

        for entrada_db in entradas_db:

            potencias_erro = []
            potencias_ruido = []

            for _ in range(repeticoes):

                recebido, ruido = adicionar_awgn(
                    sinal_filtrado, amostragem, portadora,
                    largura, entrada_db, gerador
                )

                recuperada = demodular_discriminador(
                    recebido, amostragem, portadora,
                    beta * mensagem_hz, mensagem_hz
                )

                potencias_erro.append(np.mean(
                    (recuperada[miolo] - referencia[miolo])**2
                ))
                potencias_ruido.append(np.mean(ruido[miolo]**2))

            entradas_medidas.append(10 * np.log10(
                potencia_portadora / np.mean(potencias_ruido)
            ))
            saidas_medidas.append(10 * np.log10(
                potencia_referencia / max(np.mean(potencias_erro), 1e-30)
            ))

        entradas_medidas = np.array(entradas_medidas)

        resultados.append({
            "beta": beta,
            "entrada_db": entradas_medidas,
            "saida_db": np.array(saidas_medidas),
            "teoria_db": entradas_medidas + ganho_teorico(beta)
        })

    return resultados


def estimar_limiar(curva, tolerancia_db=3):

    # Criterio operacional: ultima divergencia de mais de 3 dB da reta de sinal forte.
    divergencias = np.abs(curva["teoria_db"] - curva["saida_db"]) > tolerancia_db
    indices = np.flatnonzero(divergencias)

    if not len(indices) or indices[-1] == len(divergencias) - 1:
        return None

    ultimo = indices[-1]
    return curva["entrada_db"][ultimo], curva["entrada_db"][ultimo + 1]


# 7. SIMULAÇÃO E VISUALIZAÇÃO SEM RUIDO


def validar_sem_ruido():

    t = np.arange(int(fs * T)) / fs
    m = np.cos(2 * np.pi * fm * t)

    fig, axs = plt.subplots(
        3, 2, figsize=(13, 8), sharex=True
    )

    # Mostrar apenas os primeiros 2 ms
    janela = t < 0.002

    for i, beta in enumerate(betas):

        # Modulação
        s_fm = modular_fm(t, fc, fm, beta, Ac)

        # Demodulação
        m_rec = demodular_fm(
            s_fm, fs, fc, fm, beta, Ac
        )

        # Erro de reconstrução
        erro = m_rec - m

        rmse = np.sqrt(np.mean(erro**2))

        # Previsões teóricas
        delta_f = beta * fm
        B_fm = 2 * (delta_f + fm)

        print(f"\nBeta = {beta}")
        print(f"Desvio de frequência: {delta_f:.0f} Hz")
        print(f"Banda de Carson: {B_fm:.0f} Hz")
        print(f"RMSE: {rmse:.6e}")

        # Mensagem original
        axs[0, i].plot(
            t[janela] * 1000,
            m[janela],
            color="black"
        )

        axs[0, i].set_title(
            f"Mensagem original - Beta = {beta}"
        )

        # Sinal FM
        axs[1, i].plot(
            t[janela] * 1000,
            s_fm[janela],
            color="darkcyan"
        )

        axs[1, i].set_title("Sinal modulado em FM")

        # Comparação entre mensagem original e recuperada
        axs[2, i].plot(
            t[janela] * 1000,
            m[janela],
            color="black",
            linewidth=2,
            label="Original"
        )

        axs[2, i].plot(
            t[janela] * 1000,
            m_rec[janela],
            color="darkorange",
            linestyle="--",
            label="Recuperada"
        )

        axs[2, i].set_title("Mensagem demodulada")
        axs[2, i].set_xlabel("Tempo (ms)")
        axs[2, i].legend()


    for ax in axs.flat:
        ax.set_ylabel("Amplitude")
        ax.grid(True, alpha=0.3)


    fig.suptitle(
        "Validação da modulação e demodulação FM sem ruído",
        fontsize=14
    )

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    validar_sem_ruido()
