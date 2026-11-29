import math
import unittest
from unittest.mock import patch

from experimentos import PADROES, parametros, executar


class TesteApresentacao(unittest.TestCase):
    def test_parametros_do_trabalho_sao_aceitos(self):
        for grupo, padrao in PADROES.items():
            self.assertEqual(parametros(grupo, padrao), padrao)

    def test_rejeita_entradas_incompativeis_antes_do_calculo(self):
        for grupo, alterados in [
            ("ruido", {"betas": [1]}), ("ruido", {"betas": [5, 5]}),
            ("ruido", {"realizacoes": 0.5}), ("ruido", {"snr": math.inf}),
            ("sinais", {"fs": 80000}), ("sinais", {"tons": [0]}),
            ("sinais", {"audio": []}), ("sinais", {"duracao": -1}),
        ]:
            with self.subTest(grupo=grupo, alterados=alterados), self.assertRaises(ValueError):
                parametros(grupo, {**PADROES[grupo], **alterados})

    def test_ruido_encaminha_controles_ao_simulador_oficial(self):
        import topico4
        from pathlib import Path
        with patch.multiple(topico4, fs=0, fc=0, fm=0, betas=[], snr_desejada=0), \
             patch.object(topico4, "simular") as simular:
            p = parametros("ruido", {**PADROES["ruido"], "betas": [2, 4], "snr": 3, "realizacoes": 2})
            executar("ruido", p, Path("."), None)
            self.assertEqual((topico4.betas, topico4.snr_desejada), ([2, 4], 3))
            self.assertEqual((topico4.fs, topico4.fc, topico4.fm), (192000, 40000, 1000))
            self.assertEqual(simular.call_args.kwargs["realizacoes"], 2)
