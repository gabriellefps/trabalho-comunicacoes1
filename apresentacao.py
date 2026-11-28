import argparse
import csv
import importlib.util
from dataclasses import dataclass, replace
from fractions import Fraction
from math import ceil, lcm
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Slider
from scipy import integrate, special
from scipy.io import wavfile

from topico3 import demodular_discriminador, medir_erro
from topico4 import adicionar_awgn, curvas_snr, estimar_limiar, filtrar_canal


# ==========================================
# ARQUIVOS E PARAMETROS DA APRESENTACAO
# ==========================================

PASTA = Path(__file__).resolve().parent
RESULTADOS = PASTA / "resultados" / "apresentacao"
AZUL = "#17354a"
VERDE = "#008f91"
LARANJA = "#dc7924"
VERMELHO = "#c54653"

# O arquivo original possui hifen; carrega suas funcoes sem executar main.
especificacao = importlib.util.spec_from_file_location("simulador_fm", PASTA / "fm-simulador.py")
simulador = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(simulador)


@dataclass
class Parametros:
    amostragem: int = 192000
    portadora: float = 40000
    tom: float = 1000
    banda_audio: float = 3000
    beta: float = 5
    beta_maximo: float = 10
    duracao: float = 1
    duracao_audio: float = 5
    audio: Path = PASTA / "audio.wav"
    beta_ruido_1: float = 1
    beta_ruido_2: float = 5
    snr: float = 20


@dataclass
class Mensagem:
    tempo: np.ndarray
    original: np.ndarray
    integral: np.ndarray
    banda: float
    tipo: str
    janela: slice


# ==========================================
# VALIDACAO E PREPARACAO DOS SINAIS
# ==========================================

def validar_parametros(parametros):

    valores = [
        parametros.amostragem, parametros.portadora, parametros.tom,
        parametros.banda_audio, parametros.beta, parametros.beta_maximo,
        parametros.duracao, parametros.duracao_audio,
        parametros.beta_ruido_1, parametros.beta_ruido_2
    ]

    if not np.all(np.isfinite(valores)) or min(valores) <= 0:
        raise ValueError("As frequencias, duracao e betas devem ser positivos e finitos.")
    if parametros.amostragem != int(parametros.amostragem):
        raise ValueError("A amostragem deve ser um numero inteiro de Hz.")
    if not 0.1 <= parametros.duracao <= 5 or not 0.1 <= parametros.duracao_audio <= 5:
        raise ValueError("Use duracoes entre 0,1 e 5 segundos.")
    if parametros.amostragem * parametros.duracao_audio > 2_000_000:
        raise ValueError("Reduza a amostragem ou o audio para ate 2 milhoes de amostras.")
    if parametros.beta_maximo <= 0.1 or parametros.beta_maximo < parametros.beta:
        raise ValueError("O beta maximo deve superar 0,1 e ser maior ou igual ao beta inicial.")
    if parametros.beta_ruido_1 == parametros.beta_ruido_2:
        raise ValueError("Escolha dois betas distintos para o ruido.")
    if not np.isfinite(parametros.snr) or not 0 <= parametros.snr <= 30:
        raise ValueError("A SNR inicial deve ficar entre 0 e 30 dB.")

    maior_beta = max(parametros.beta_maximo, parametros.beta_ruido_1, parametros.beta_ruido_2)
    margem = max((ceil(maior_beta + 8)) * parametros.tom,
                 (parametros.beta_maximo + 1) * parametros.banda_audio)

    if not margem < parametros.portadora < parametros.amostragem / 2 - margem:
        raise ValueError(
            f"Reserve margem de {margem:g} Hz dos dois lados da portadora. "
            "Aumente a amostragem/portadora ou reduza as bandas/betas."
        )


def amostras_coerentes(parametros):

    # Inteiros de ciclos evitam a leitura de uma raia entre dois pontos da FFT.
    periodos = [
        (Fraction(str(frequencia)) / int(parametros.amostragem)).denominator
        for frequencia in [parametros.portadora, parametros.tom]
    ]
    bloco = lcm(*periodos)
    quantidade = ceil(parametros.duracao * parametros.amostragem / bloco) * bloco

    if quantidade > 2_000_000:
        raise ValueError(
            "Essas frequencias exigem mais de 2 milhoes de amostras para uma FFT coerente. "
            "Use frequencias com menos casas decimais ou outra combinacao de parametros."
        )

    return quantidade


def preparar_mensagem(parametros, tipo):

    validar_parametros(parametros)
    if tipo not in ("tom", "audio"):
        raise ValueError("Escolha tom ou audio.")

    simulador.FS = parametros.amostragem
    simulador.B_AUDIO = parametros.banda_audio
    simulador.DURACAO_AUDIO = parametros.duracao_audio

    if tipo == "tom":
        quantidade = amostras_coerentes(parametros)
        tempo = np.arange(quantidade) / parametros.amostragem
        original = np.cos(2 * np.pi * parametros.tom * tempo)
        integral = np.sin(2 * np.pi * parametros.tom * tempo) / (2 * np.pi * parametros.tom)
        banda = parametros.tom
        tamanho = min(quantidade // 2, max(16, int(2 * parametros.amostragem / banda)))
        inicio = quantidade // 3
    else:
        original = simulador.carregar_audio(parametros.audio)
        tempo = np.arange(len(original)) / parametros.amostragem
        integral = integrate.cumulative_trapezoid(original, tempo, initial=0)
        banda = parametros.banda_audio
        inicio, fim = simulador.trecho_energetico(original, duracao=0.03)
        tamanho = fim - inicio

    return Mensagem(tempo, original, integral, banda, tipo, slice(inicio, inicio + tamanho))


def modular(mensagem, parametros, beta):

    return np.cos(
        2 * np.pi * parametros.portadora * mensagem.tempo
        + 2 * np.pi * beta * mensagem.banda * mensagem.integral
    )


def espectro(sinal, amostragem):

    transformada = np.fft.rfft(sinal) / len(sinal)
    frequencias = np.fft.rfftfreq(len(sinal), 1 / amostragem)
    amplitude = 2 * np.abs(transformada)
    potencia = 2 * np.abs(transformada)**2
    amplitude[0] /= 2
    potencia[0] /= 2
    if len(sinal) % 2 == 0:
        amplitude[-1] /= 2
        potencia[-1] /= 2
    return frequencias, amplitude, potencia


# ==========================================
# ORGANIZACAO DAS JANELAS E CONTROLES
# ==========================================

def criar_painel(titulo, explicacao, parametros, mensagem, colunas=2):

    figura, eixos = plt.subplots(2, colunas, figsize=(15, 8.7))
    figura.set_facecolor("#f3f6f8")
    figura.subplots_adjust(left=0.07, right=0.97, top=0.80, bottom=0.20,
                           wspace=0.32, hspace=0.58)
    figura.suptitle(titulo, fontsize=21, fontweight="bold", color=AZUL, y=0.98)
    figura.text(0.07, 0.915, explicacao, color=AZUL, fontsize=11)
    duracao = len(mensagem.tempo) / parametros.amostragem
    figura.text(0.07, 0.885,
                f"Mensagem: {mensagem.tipo}   |   Portadora: {parametros.portadora:g} Hz   |   "
                f"Amostragem: {parametros.amostragem:g} Hz   |   Banda da mensagem: {mensagem.banda:g} Hz   |   Duracao: {duracao:g} s",
                color=AZUL, fontsize=9)
    figura.resumo = figura.text(0.07, 0.855, "", color=VERDE, fontsize=11, fontweight="bold")
    figura.text(0.07, 0.025, "Arraste o controle para experimentar. Feche a janela para voltar ao menu.",
                color=AZUL, fontsize=10)
    figura.controles = []
    figura.tabela = []
    figura.amostragem = parametros.amostragem
    figura.metadados = {"amostragem_Hz": parametros.amostragem,
                        "portadora_Hz": parametros.portadora,
                        "banda_mensagem_Hz": mensagem.banda,
                        "duracao_s": duracao, "mensagem": mensagem.tipo}
    return figura, eixos.ravel()


def configurar_eixo(eixo, titulo, horizontal, vertical):

    eixo.clear()
    eixo.set(title=titulo, xlabel=horizontal, ylabel=vertical)
    eixo.set_title(titulo, color=AZUL, fontweight="bold", fontsize=11)
    eixo.grid(alpha=0.2)
    eixo.spines[["top", "right"]].set_visible(False)
    eixo.tick_params(labelsize=9)


def adicionar_controle(figura, nome, minimo, maximo, valor, atualizar, passo=None):

    eixo = figura.add_axes([0.19, 0.085, 0.63, 0.035], facecolor="#dde6eb")
    controle = Slider(eixo, nome, minimo, maximo, valinit=valor, valstep=passo, color=VERDE)
    controle.on_changed(atualizar)
    figura.controles.append(controle)
    return controle


def tempo_visual(mensagem):

    trecho = mensagem.tempo[mensagem.janela]
    return (trecho - trecho[0]) * 1000


def detalhe_portadora(mensagem, parametros):

    inicio = mensagem.janela.start
    fim = min(mensagem.janela.stop, inicio + max(16, int(0.002 * parametros.amostragem)))
    janela = slice(inicio, fim)
    tempo_ms = (mensagem.tempo[janela] - mensagem.tempo[inicio]) * 1000
    return janela, tempo_ms


def mostrar_espectro(eixo, sinal, parametros, mensagem, beta):

    frequencias, amplitude, potencia = espectro(sinal, parametros.amostragem)
    largura, inferior, superior = simulador.banda99(frequencias, potencia)
    carson = 2 * mensagem.banda * (beta + 1)
    limite = min(parametros.portadora, parametros.amostragem / 2 - parametros.portadora,
                 max(carson, 6 * mensagem.banda))
    selecao = np.abs(frequencias - parametros.portadora) < limite
    unidade = "Amplitude" if mensagem.tipo == "tom" else "Potencia relativa (dB)"
    configurar_eixo(eixo, "Espectro da FM e faixa de Carson", "f - fc (kHz)", unidade)
    valores = amplitude
    if mensagem.tipo == "audio":
        valores = 10 * np.log10(np.maximum(potencia / potencia.max(), 1e-12))
        selecao = np.abs(frequencias - parametros.portadora) < min(limite, 0.75 * carson)
        eixo.set_ylim(-90, 3)
    eixo.plot((frequencias[selecao] - parametros.portadora) / 1000,
              valores[selecao], color=VERDE, linewidth=0.8, label="FFT")
    eixo.axvspan(-carson / 2000, carson / 2000, alpha=0.10, color=LARANJA, label="Carson")
    for frequencia in [inferior, superior]:
        eixo.axvline((frequencia - parametros.portadora) / 1000, color=VERMELHO, ls=":")

    if mensagem.tipo == "tom":
        ordem = ceil(beta + 8)
        ordens = np.arange(-ordem, ordem + 1)
        eixo.scatter(ordens * mensagem.banda / 1000, np.abs(special.jv(ordens, beta)),
                     s=25, facecolors="none", edgecolors=VERMELHO, label="Bessel")
    eixo.legend(fontsize=8, loc="upper right")
    return largura, carson


# ==========================================
# TOPICO 1: DA MENSAGEM AO ESPECTRO FM
# ==========================================

def painel_modulacao(parametros, mensagem):

    figura, eixos = criar_painel(
        "1  |  A mensagem controla a frequencia",
        "A amplitude da portadora permanece constante. Aumentar beta amplia o desvio e redistribui a energia.",
        parametros, mensagem
    )
    janela = mensagem.janela
    tempo_ms = tempo_visual(mensagem)
    detalhe, tempo_detalhe = detalhe_portadora(mensagem, parametros)

    def atualizar(beta):

        sinal = modular(mensagem, parametros, beta)
        configurar_eixo(eixos[0], "Mensagem e portadora antes da modulacao", "Tempo (ms)", "Amplitude")
        eixos[0].plot(tempo_ms, np.cos(2 * np.pi * parametros.portadora * mensagem.tempo[janela]),
                      color="#b7c6cf", lw=0.8, label="Portadora")
        eixos[0].plot(tempo_ms, mensagem.original[janela], color=AZUL, lw=2, label="Mensagem")
        eixos[0].legend(fontsize=8)
        configurar_eixo(eixos[1], "Sinal FM: detalhe de ate 2 ms", "Tempo (ms)", "Amplitude")
        eixos[1].plot(tempo_detalhe, sinal[detalhe], color=VERDE, lw=0.9)
        eixos[1].set_ylim(-1.15, 1.15)
        configurar_eixo(eixos[2], "Frequencia instantanea", "Tempo (ms)", "Frequencia (kHz)")
        eixos[2].plot(tempo_ms, (parametros.portadora + beta * mensagem.banda * mensagem.original[janela]) / 1000,
                      color=LARANJA)
        eixos[2].axhline(parametros.portadora / 1000, color=AZUL, ls="--", lw=1)
        largura, carson = mostrar_espectro(eixos[3], sinal, parametros, mensagem, beta)
        figura.resumo.set_text(
            f"beta = {beta:.3f}   |   Desvio = {beta * mensagem.banda / 1000:.3f} kHz   |   "
            f"B99 = {largura / 1000:.3f} kHz   |   Carson = {carson / 1000:.3f} kHz"
        )
        figura.tabela = [["beta", "desvio_Hz", "B99_Hz", "Carson_Hz"],
                         [beta, beta * mensagem.banda, largura, carson]]
        figura.canvas.draw_idle()

    adicionar_controle(figura, "Beta", 0, parametros.beta_maximo, parametros.beta, atualizar)
    atualizar(parametros.beta)
    return figura


# ==========================================
# TOPICO 2: BANDA MEDIDA E REGRA DE CARSON
# ==========================================

def painel_banda(parametros, mensagem):

    figura, eixos = criar_painel(
        "2  |  Mais desvio exige mais largura de banda",
        "B99 acumula 99% da potencia. Carson e uma aproximacao; as duas medidas nao precisam coincidir.",
        parametros, mensagem
    )
    grade = np.linspace(0, parametros.beta_maximo, 41)
    bandas = []
    for beta in grade:
        frequencias, _, potencia = espectro(modular(mensagem, parametros, beta), parametros.amostragem)
        bandas.append(simulador.banda99(frequencias, potencia)[0])
    previsoes = 2 * mensagem.banda * (grade + 1)
    figura.tabela = [["beta", "B99_Hz", "Carson_Hz"], *zip(grade, bandas, previsoes)]

    def atualizar(beta):

        sinal = modular(mensagem, parametros, beta)
        frequencias, _, potencia = espectro(sinal, parametros.amostragem)
        largura, inferior, superior = simulador.banda99(frequencias, potencia)
        carson = 2 * mensagem.banda * (beta + 1)
        configurar_eixo(eixos[0], "Banda em funcao de beta", "Beta", "Largura (kHz)")
        eixos[0].plot(grade, np.array(bandas) / 1000, color=VERDE, label="B99")
        eixos[0].plot(grade, previsoes / 1000, "--", color=LARANJA, label="Carson")
        eixos[0].scatter([beta], [largura / 1000], color=VERMELHO, zorder=5)
        eixos[0].legend(fontsize=8)
        mostrar_espectro(eixos[1], sinal, parametros, mensagem, beta)
        configurar_eixo(eixos[2], "Como os 99% sao selecionados", "f - fc (kHz)", "Potencia acumulada (%)")
        selecao = np.abs(frequencias - parametros.portadora) <= max(carson, 6 * mensagem.banda)
        acumulada = 100 * np.cumsum(potencia) / potencia.sum()
        eixos[2].plot((frequencias[selecao] - parametros.portadora) / 1000, acumulada[selecao], color=VERDE)
        for nivel in [0.5, 99.5]:
            eixos[2].axhline(nivel, color=VERMELHO, ls=":")
        configurar_eixo(eixos[3], "Medida e previsao no ponto escolhido", "", "Largura (kHz)")
        eixos[3].bar(["B99 medida", "Carson"], [largura / 1000, carson / 1000], color=[VERDE, LARANJA])
        figura.resumo.set_text(
            f"beta = {beta:.3f}   |   B99 = {largura / 1000:.3f} kHz   |   "
            f"Carson = {carson / 1000:.3f} kHz   |   Intervalo B99 = {inferior / 1000:.3f} a {superior / 1000:.3f} kHz"
        )
        figura.canvas.draw_idle()

    adicionar_controle(figura, "Beta", 0, parametros.beta_maximo, parametros.beta, atualizar)
    atualizar(parametros.beta)
    return figura


# ==========================================
# TOPICO 3: ETAPAS DO DISCRIMINADOR
# ==========================================

def painel_demodulacao(parametros, mensagem):

    figura, eixos = criar_painel(
        "3  |  Recuperando a mensagem passo a passo",
        "FM  >  Limitador  >  Derivada  >  Envelope  >  Retirada da portadora  >  Passa-baixas",
        parametros, mensagem,
        colunas=3
    )
    janela = mensagem.janela
    tempo_ms = tempo_visual(mensagem)
    detalhe, tempo_detalhe = detalhe_portadora(mensagem, parametros)

    def atualizar(beta):

        sinal = modular(mensagem, parametros, beta)
        etapas = demodular_discriminador(
            sinal, parametros.amostragem, parametros.portadora,
            beta * mensagem.banda, mensagem.banda, retornar_etapas=True
        )
        recuperada = etapas["mensagem_recuperada"]
        rmse, relativo = medir_erro(mensagem.original, recuperada)
        titulos = ["1. Mensagem original", "2. FM limitada: detalhe de 2 ms", "3. Derivada e envelope: 2 ms",
                   "4. Frequencia extraida do envelope", "5. Mensagem recuperada", "6. Erro de reconstrucao"]
        unidades = ["Amplitude", "Amplitude", "Amplitude / s", "Frequencia (kHz)", "Amplitude", "Erro"]
        for eixo, titulo, unidade in zip(eixos, titulos, unidades):
            configurar_eixo(eixo, titulo, "Tempo (ms)", unidade)
        eixos[0].plot(tempo_ms, mensagem.original[janela], color=AZUL)
        eixos[1].plot(tempo_detalhe, etapas["sinal_limitado"][detalhe], color=VERDE, lw=0.8)
        eixos[2].plot(tempo_detalhe, etapas["derivada"][detalhe], color="#b7c6cf", lw=0.7)
        eixos[2].plot(tempo_detalhe, etapas["envelope"][detalhe], color=LARANJA, label="Envelope")
        eixos[2].legend(fontsize=8)
        eixos[3].plot(tempo_ms, etapas["envelope"][janela] / (2 * np.pi * 1000), color=LARANJA)
        eixos[3].axhline(parametros.portadora / 1000, color=AZUL, ls="--")
        eixos[4].plot(tempo_ms, mensagem.original[janela], color=AZUL, label="Original")
        eixos[4].plot(tempo_ms, recuperada[janela], "--", color=LARANJA, label="Recuperada")
        eixos[4].legend(fontsize=8)
        eixos[5].plot(tempo_ms, recuperada[janela] - mensagem.original[janela], color=VERMELHO)
        figura.resumo.set_text(f"beta = {beta:.3f}   |   RMSE = {rmse:.3e}   |   Erro relativo = {relativo:.4f}%   |   Medicao nos 90% centrais")
        figura.tabela = [["beta", "rmse", "erro_relativo_percentual"], [beta, rmse, relativo]]
        margem = max(1, int(0.05 * len(recuperada)))
        figura.audios = {"referencia": mensagem.original[margem:-margem],
                         "recuperada": recuperada[margem:-margem]}
        figura.canvas.draw_idle()

    adicionar_controle(figura, "Beta", min(0.1, parametros.beta), parametros.beta_maximo,
                       parametros.beta, atualizar)
    atualizar(parametros.beta)
    return figura


# ==========================================
# TOPICO 4: RUIDO, GANHO DE FM E LIMIAR
# ==========================================

def painel_ruido(parametros, mensagem, repeticoes=3, entradas=None):

    if mensagem.tipo != "tom":
        raise ValueError("A curva teorica de ruido usa o tom puro.")
    if entradas is None:
        entradas = np.arange(0, 31, 2)
    indices = [parametros.beta_ruido_1, parametros.beta_ruido_2]
    print("Calculando as duas curvas de SNR; aguarde...", flush=True)
    curvas = curvas_snr(mensagem.tempo, parametros.amostragem, parametros.portadora,
                        parametros.tom, indices, entradas, repeticoes)
    figura, eixos = criar_painel(
        "4  |  A FM resiste ao ruido ate o limiar",
        "Entrada = C/(N0 BT). Pontos: simulacao; tracejados: teoria de sinal forte. Limiar: divergencia de 3 dB.",
        parametros, mensagem
    )
    figura.tabela = [["beta", "entrada_medida_db", "saida_db", "teoria_alta_snr_db", "repeticoes", "semente",
                      "limiar_inferior_db", "limiar_superior_db", "criterio_limiar_db"]]
    for curva in curvas:
        intervalo = estimar_limiar(curva) or (None, None)
        figura.tabela.extend([curva["beta"], x, y, teoria, repeticoes, 2026, *intervalo, 3]
                             for x, y, teoria in zip(curva["entrada_db"], curva["saida_db"], curva["teoria_db"]))

    def atualizar(entrada):

        configurar_eixo(eixos[0], "SNR de saida x SNR de entrada", "Entrada na banda BT (dB)", "Saida (dB)")
        for curva, cor in zip(curvas, [VERDE, LARANJA]):
            eixos[0].plot(curva["entrada_db"], curva["saida_db"], "o-", ms=3, color=cor, label=f"Medida: beta {curva['beta']:g}")
            eixos[0].plot(curva["entrada_db"], curva["teoria_db"], "--", color=cor, alpha=0.6)
            intervalo = estimar_limiar(curva)
            if intervalo is not None:
                eixos[0].axvspan(*intervalo, color=cor, alpha=0.12,
                                label=f"Limiar beta {curva['beta']:g}: {intervalo[0]:.1f} a {intervalo[1]:.1f} dB")
        eixos[0].axvline(entrada, color=AZUL, ls=":")
        eixos[0].legend(fontsize=7, loc="lower right")
        configurar_eixo(eixos[1], "Sinal recebido para o segundo beta", "Tempo (ms)", "Amplitude")
        configurar_eixo(eixos[2], "Mensagem recuperada com ruido", "Tempo (ms)", "Amplitude")
        configurar_eixo(eixos[3], "Erro adicional causado pelo canal", "Tempo (ms)", "Erro")
        tempo_ms = tempo_visual(mensagem)
        janela = mensagem.janela
        resumo = []
        for beta, cor in zip(indices, [VERDE, LARANJA]):
            largura = 2 * mensagem.banda * (beta + 1)
            limpo = filtrar_canal(modular(mensagem, parametros, beta), parametros.amostragem,
                                   parametros.portadora, largura)
            recebido, ruido = adicionar_awgn(limpo, parametros.amostragem, parametros.portadora,
                                             largura, entrada, np.random.default_rng(2026))
            referencia = demodular_discriminador(limpo, parametros.amostragem, parametros.portadora,
                                                  beta * mensagem.banda, mensagem.banda)
            recuperada = demodular_discriminador(recebido, parametros.amostragem, parametros.portadora,
                                                  beta * mensagem.banda, mensagem.banda)
            if beta == indices[-1]:
                eixos[1].plot(tempo_ms, recebido[janela], color="#b7c6cf", lw=0.8, label="Com ruido")
                eixos[1].plot(tempo_ms, limpo[janela], color=AZUL, lw=0.6, label="Sem ruido")
                eixos[1].legend(fontsize=8)
            eixos[2].plot(tempo_ms, recuperada[janela], color=cor, label=f"beta {beta:g}")
            eixos[3].plot(tempo_ms, (recuperada - referencia)[janela], color=cor, label=f"beta {beta:g}")
            margem = max(1, int(0.05 * len(referencia)))
            miolo = slice(margem, -margem)
            saida = 10 * np.log10(np.var(referencia[miolo]) / max(np.mean((recuperada[miolo] - referencia[miolo])**2), 1e-30))
            medida = 10 * np.log10(np.mean(limpo[miolo]**2) / np.mean(ruido[miolo]**2))
            resumo.append(f"beta {beta:g}: entrada {medida:.1f} / saida {saida:.1f} dB")
        eixos[2].plot(tempo_ms, mensagem.original[janela], "--", color=AZUL, lw=1, label="Original")
        eixos[2].legend(fontsize=8)
        eixos[3].legend(fontsize=8)
        figura.resumo.set_text("Amostra de ruido reproduzivel   |   " + "   |   ".join(resumo))
        figura.canvas.draw_idle()

    adicionar_controle(figura, "Entrada (dB)", 0, 30, parametros.snr, atualizar, passo=0.5)
    atualizar(parametros.snr)
    return figura


# ==========================================
# MENU DO TERMINAL E EXPORTACAO
# ==========================================

def ler_numero(titulo, atual):

    while True:
        resposta = input(f"{titulo} [{atual:g}]: ").strip()
        if not resposta:
            return atual
        try:
            valor = float(resposta.replace(",", "."))
            if np.isfinite(valor):
                return valor
        except ValueError:
            pass
        print("Digite um numero finito ou pressione Enter para manter.")


def configurar_parametros(atuais):

    print("\nPARAMETROS — Enter mantem o valor atual; frequencias em Hz.\n")
    valores = {}
    for chave, titulo in [
        ("amostragem", "Taxa de amostragem"), ("portadora", "Portadora"),
        ("tom", "Frequencia do tom"), ("banda_audio", "Banda do audio"),
        ("beta", "Beta inicial"), ("beta_maximo", "Beta maximo do controle"),
        ("duracao", "Duracao minima do tom (s)"),
        ("duracao_audio", "Duracao maxima do audio (s)"),
        ("beta_ruido_1", "Primeiro beta do ruido"), ("beta_ruido_2", "Segundo beta do ruido"),
        ("snr", "SNR inicial na banda do canal (dB)")
    ]:
        valores[chave] = ler_numero(titulo, getattr(atuais, chave))
    caminho = input(f"Arquivo WAV [{atuais.audio}]: ").strip()
    valores["audio"] = Path(caminho).expanduser().resolve() if caminho else atuais.audio
    novos = replace(atuais, **valores)
    validar_parametros(novos)
    amostras_coerentes(novos)
    novos.amostragem = int(novos.amostragem)
    return novos


def preparar_interface(sem_janelas):

    if sem_janelas:
        plt.switch_backend("Agg")
        return
    if str(plt.get_backend()).lower() in ("agg", "pdf", "svg", "ps", "pgf", "template"):
        for alternativa in ["TkAgg", "QtAgg", "GTK3Agg"]:
            try:
                plt.switch_backend(alternativa)
                return
            except (ImportError, RuntimeError, ValueError):
                continue
        raise RuntimeError("Instale um backend grafico do Matplotlib (Tk, Qt ou GTK), ou use --sem-janelas.")


def salvar_resultados(figura, nome):

    RESULTADOS.mkdir(parents=True, exist_ok=True)
    figura.savefig(RESULTADOS / f"{nome}.png", dpi=160)
    metadados = {**figura.metadados, "controle": figura.controles[0].label.get_text(),
                 "valor_controle": figura.controles[0].val}
    with (RESULTADOS / f"{nome}.csv").open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow([*figura.tabela[0], *metadados])
        escritor.writerows([*linha, *metadados.values()] for linha in figura.tabela[1:])
    for tipo, amostras in getattr(figura, "audios", {}).items():
        wavfile.write(RESULTADOS / f"{nome}_{tipo}.wav", figura.amostragem,
                      (np.clip(amostras, -1, 1) * 32767).astype(np.int16))
    print("Resultados salvos em:", RESULTADOS)


def main():

    parser = argparse.ArgumentParser(description="Apresentacao visual dos quatro topicos de FM")
    parser.add_argument("--sem-janelas", action="store_true", help="Gera PNG/CSV sem interface grafica")
    argumentos = parser.parse_args()
    preparar_interface(argumentos.sem_janelas)
    parametros = Parametros()
    paineis = {"1": painel_modulacao, "2": painel_banda,
               "3": painel_demodulacao, "4": painel_ruido}

    while True:
        print("\n" + "=" * 66)
        print("LABORATORIO FM — APRESENTACAO INTERATIVA")
        print(f"fs={parametros.amostragem:g} Hz | fc={parametros.portadora:g} Hz | fm={parametros.tom:g} Hz | beta={parametros.beta:g}")
        print("1  Mensagem, portadora, modulacao FM e Bessel")
        print("2  Largura de banda e regra de Carson")
        print("3  Demodulador por derivada e envelope")
        print("4  Ruido AWGN, SNR e efeito limiar")
        print("5  Alterar parametros")
        print("0  Sair")
        opcao = input("Escolha: ").strip()
        if opcao == "0":
            break
        try:
            if opcao == "5":
                parametros = configurar_parametros(parametros)
                print("Parametros atualizados.")
                continue
            if opcao not in paineis:
                print("Escolha uma opcao de 0 a 5.")
                continue
            tipo = "tom"
            if opcao != "4":
                escolha = input("Mensagem: 1 = tom; 2 = audio [1]: ").strip()
                if escolha not in ("", "1", "2"):
                    print("Escolha 1 ou 2 para a mensagem.")
                    continue
                tipo = "audio" if escolha == "2" else "tom"
            mensagem = preparar_mensagem(parametros, tipo)
            print(f"Preparando {tipo}: {len(mensagem.tempo) / parametros.amostragem:.3f} s; banda {mensagem.banda:g} Hz.")
            figura = paineis[opcao](parametros, mensagem)
            nome = f"topico{opcao}_{tipo}"
            if not argumentos.sem_janelas:
                plt.show()
            salvar_resultados(figura, nome)
            plt.close(figura)
        except (ValueError, OSError) as erro:
            print(f"\nNao foi possivel executar: {erro}\nConfira os parametros e tente novamente.")
            plt.close("all")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nApresentacao encerrada.")
    except RuntimeError as erro:
        print(erro)
