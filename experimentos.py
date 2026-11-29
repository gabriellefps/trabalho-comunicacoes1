"""Executa um ensaio da apresentação em um processo próprio, usando os simuladores do trabalho."""
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PADROES = {
    "sinais": dict(fs=192000, fc=40000, fm=1000, banda=3000, inicio=0,
                   duracao=5, tons=[0.3, 1, 5, 10], audio=[0.3, 5]),
    "ruido": dict(fs=192000, fc=40000, fm=1000, betas=[1, 5], snr=15, realizacoes=5),
}


def parametros(grupo, campos):
    if grupo not in PADROES or not isinstance(campos, dict) or campos.keys() != PADROES[grupo].keys():
        raise ValueError("Parâmetros desconhecidos.")
    p = {}
    for chave, padrao in PADROES[grupo].items():
        valor = campos[chave]
        if isinstance(padrao, list):
            if not isinstance(valor, list) or not 1 <= len(valor) <= 6:
                raise ValueError("Informe de um a seis índices de modulação.")
            if any(type(b) not in (int, float) or not math.isfinite(b) or b <= 0 for b in valor):
                raise ValueError("Cada β deve ser positivo e finito.")
            if len(set(valor)) != len(valor):
                raise ValueError("Use índices de modulação distintos.")
            p[chave] = valor
        else:
            if type(valor) not in (int, float) or not math.isfinite(valor):
                raise ValueError("Preencha todos os campos numéricos.")
            p[chave] = valor
    for chave in ('fs', 'fc', 'fm'):
        if p[chave] <= 0 or int(p[chave]) != p[chave]:
            raise ValueError("Informe frequências positivas em Hz inteiros.")
        p[chave] = int(p[chave])
    if p['fs'] > 384000:
        raise ValueError("Use uma amostragem de até 384 kHz para a demonstração.")
    if grupo == 'sinais':
        if p['banda'] <= 0 or not 0.1 <= p['duracao'] <= 5 or p['inicio'] < 0:
            raise ValueError("Confira a banda e o início do áudio. Use um trecho entre 0,1 e 5 s.")
        # Inclui as varreduras fixas de Carson e as raias lidas no teste FFT × Bessel.
        margem = max(math.ceil(max(p['tons']) + 8) * p['fm'], 11 * p['fm'],
                     (max(5, *p['audio']) + 1) * p['banda'])
    else:
        if len(p['betas']) != 2:
            raise ValueError("O estudo de ruído compara dois valores de β.")
        if not -10 <= p['snr'] <= 35:
            raise ValueError("Use SNR entre −10 e 35 dB.")
        n = p['realizacoes']
        if n != int(n) or not 1 <= n <= 20:
            raise ValueError("Use entre 1 e 20 realizações por ponto.")
        p['realizacoes'] = int(n)
        margem = (max(p['betas']) + 1) * p['fm']
    if not margem < p['fc'] < p['fs'] / 2 - margem:
        raise ValueError(f"A simulação precisa de {margem:g} Hz livres em cada lado da portadora, entre 0 e Nyquist. Ajuste as frequências ou β.")
    return p


def executar(grupo, p, pasta, wav):
    import matplotlib
    matplotlib.use("Agg")
    if grupo == "sinais":
        spec = importlib.util.spec_from_file_location("simulador", RAIZ / "fm-simulador.py")
        sim = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sim)
        sim.FS, sim.FC, sim.FM = p['fs'], p['fc'], p['fm']
        sim.B_AUDIO, sim.INICIO_AUDIO, sim.DURACAO_AUDIO = p['banda'], p['inicio'], p['duracao']
        sim.BETAS, sim.BETAS_AUDIO = p['tons'], p['audio']
        sim.simular(wav, pasta)
    elif grupo == "ruido":
        import matplotlib.pyplot as plt
        import topico4
        topico4.fs, topico4.fc, topico4.fm = p['fs'], p['fc'], p['fm']
        topico4.betas, topico4.snr_desejada = p['betas'], p['snr']
        topico4.simular(plt, pasta, realizacoes=p['realizacoes'])
    elif grupo == "verificar":
        for comando in [
            ["-m", "unittest", "-v", "test_topico3", "test_apresentacao"],
            ["relatorio/reproduzir_analises.py", "--saida", str(pasta)],
        ]:
            subprocess.run([sys.executable, *comando], cwd=RAIZ, check=True)
    else:
        raise ValueError("Ensaio desconhecido.")


if __name__ == "__main__":
    executar(sys.argv[1], json.load(sys.stdin), Path(sys.argv[2]), Path(sys.argv[3]))
