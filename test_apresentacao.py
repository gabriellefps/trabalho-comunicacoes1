import contextlib
import io
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import special

import apresentacao
from apresentacao import Parametros, preparar_mensagem, modular, espectro
from topico3 import demodular_discriminador, medir_erro
from topico4 import adicionar_awgn, curvas_snr, estimar_limiar, filtrar_canal


# ==========================================
# PARAMETROS, RECONSTRUCAO E RUIDO
# ==========================================

class TesteApresentacao(unittest.TestCase):

    def setUp(self):
        self.parametros = Parametros(duracao=0.1)
        self.mensagem = preparar_mensagem(self.parametros, "tom")

    def tearDown(self):
        plt.close("all")

    def test_frequencia_fracionaria_preserva_as_raias_de_bessel(self):
        parametros = replace(self.parametros, tom=1000.5, amostragem=192000.0)
        mensagem = preparar_mensagem(parametros, "tom")
        self.assertEqual(len(mensagem.tempo), 384000)
        frequencias, amplitudes, potencia = espectro(modular(mensagem, parametros, 3), parametros.amostragem)
        ordens = np.arange(-11, 12)
        indices = np.rint((parametros.portadora + ordens * parametros.tom) / (frequencias[1] - frequencias[0])).astype(int)
        np.testing.assert_allclose(amplitudes[indices], np.abs(special.jv(ordens, 3)), atol=1e-8)
        self.assertAlmostEqual(potencia.sum(), 0.5, places=10)

    def test_parametros_invalidos_sao_rejeitados_antes_da_simulacao(self):
        for campos in [dict(tom=np.nan), dict(beta=0), dict(amostragem=80000),
                       dict(beta_maximo=0.1), dict(beta_ruido_2=1), dict(snr=40)]:
            with self.subTest(campos=campos), self.assertRaises(ValueError):
                preparar_mensagem(replace(self.parametros, **campos), "tom")
        with self.assertRaises(ValueError):
            preparar_mensagem(replace(self.parametros, tom=1000.1234567), "tom")

    def test_etapas_do_receptor_mantem_a_recuperacao_original(self):
        sinal = modular(self.mensagem, self.parametros, 5)
        argumentos = (sinal, 192000, 40000, 5000, 1000)
        etapas = demodular_discriminador(*argumentos, retornar_etapas=True)
        np.testing.assert_array_equal(etapas["mensagem_recuperada"], demodular_discriminador(*argumentos))
        rmse, _ = medir_erro(self.mensagem.original, etapas["mensagem_recuperada"])
        self.assertLess(rmse, 1e-8)

    def test_passa_faixa_remove_interferencia_fora_do_canal(self):
        tempo = self.mensagem.tempo
        portadora = np.cos(2 * np.pi * 40000 * tempo)
        interferencia = 3 * np.cos(2 * np.pi * 20000 * tempo)
        filtrado = filtrar_canal(portadora + interferencia, 192000, 40000, 4000)
        np.testing.assert_allclose(filtrado, portadora, atol=1e-10)

    def test_awgn_reproduzivel_tem_snr_na_banda_declarada(self):
        limpo = filtrar_canal(modular(self.mensagem, self.parametros, 5), 192000, 40000, 12000)
        recebido, ruido = adicionar_awgn(limpo, 192000, 40000, 12000, 20, np.random.default_rng(2026))
        repetido, _ = adicionar_awgn(limpo, 192000, 40000, 12000, 20, np.random.default_rng(2026))
        np.testing.assert_array_equal(recebido, repetido)
        entrada = 10 * np.log10(np.mean(limpo**2) / np.mean(ruido**2))
        self.assertLess(abs(entrada - 20), 0.5)

    def test_curvas_concordam_com_teoria_e_mostram_limiar(self):
        mensagem = preparar_mensagem(replace(self.parametros, duracao=0.5), "tom")
        curvas = curvas_snr(mensagem.tempo, 192000, 40000, 1000, [1, 5], [0, 5, 10, 20, 30], repeticoes=2)
        for curva in curvas:
            with self.subTest(beta=curva["beta"]):
                np.testing.assert_allclose(curva["saida_db"][-2:], curva["teoria_db"][-2:], atol=1)
                self.assertGreater(curva["teoria_db"][0] - curva["saida_db"][0], 5)
                self.assertIsNotNone(estimar_limiar(curva))

    def test_quatro_paineis_reagem_aos_controles(self):
        for funcao in [apresentacao.painel_modulacao, apresentacao.painel_banda,
                       apresentacao.painel_demodulacao, apresentacao.painel_ruido]:
            with self.subTest(painel=funcao.__name__):
                extras = dict(repeticoes=1, entradas=[0, 10, 20, 30]) if funcao == apresentacao.painel_ruido else {}
                figura = funcao(self.parametros, self.mensagem, **extras)
                for valor in [3, figura.controles[0].valmin, figura.controles[0].valmax]:
                    figura.controles[0].set_val(valor)
                    figura.canvas.draw()
                self.assertTrue(figura.tabela)
                plt.close(figura)

    def test_menu_gera_resultados_e_aceita_nova_opcao(self):
        with tempfile.TemporaryDirectory() as pasta:
            with patch.object(apresentacao, "RESULTADOS", Path(pasta)), \
                 patch("sys.argv", ["apresentacao.py", "--sem-janelas"]), \
                 patch("builtins.input", side_effect=["9", "1", "", "0"]), \
                 contextlib.redirect_stdout(io.StringIO()):
                apresentacao.main()
            self.assertTrue((Path(pasta) / "topico1_tom.png").is_file())
            self.assertTrue((Path(pasta) / "topico1_tom.csv").is_file())


if __name__ == "__main__":
    unittest.main()
