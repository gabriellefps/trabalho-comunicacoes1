"""Recria as figuras do relatório e testa as hipóteses usando o WAV do projeto.
Execute na raiz: python3 relatorio/reproduzir_analises.py
Os CSVs em evidencias/ foram produzidos pelos simuladores sem alterações.
"""
import argparse
import csv
import json
import runpy
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate, special

BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--saida', type=Path, default=BASE, help='destino das figuras e verificações')
saida = parser.parse_args().saida
(saida / 'figuras').mkdir(parents=True, exist_ok=True)
(saida / 'evidencias').mkdir(parents=True, exist_ok=True)
RAIZ = BASE.parent
sys.path.insert(0, str(RAIZ))
from topico3 import demodular_discriminador, medir_erro
sim = runpy.run_path(str(RAIZ / 'fm-simulador.py'))
fs, fc, fm = sim['FS'], sim['FC'], sim['FM']
m = sim['carregar_audio'](RAIZ / 'audio.wav')
t = np.arange(len(m)) / fs
integral = integrate.cumulative_trapezoid(m, t, initial=0)
i, j = sim['trecho_energetico'](m)
plt.rcParams.update({'font.size': 8.5, 'axes.titlesize': 9, 'axes.labelsize': 8.5,
                     'legend.fontsize': 7, 'lines.linewidth': 1.2,
                     'savefig.dpi': 180, 'pdf.fonttype': 42})

def salvar(fig, nome):
    for ax in fig.axes:
        ax.grid(alpha=.24)
    for ext in ['pdf', 'png']:
        fig.savefig(saida / 'figuras' / f'{nome}.{ext}', bbox_inches='tight')
    plt.close(fig)

# Comparação direta de raias, sem alterar os dados exportados pelo simulador.
with (BASE / 'evidencias/bessel.csv').open() as f:
    bessel = list(csv.DictReader(f))
fig, axes = plt.subplots(2, 2, figsize=(6.65, 3.45), layout='constrained')
for ax, b in zip(axes.flat, [.3, 1, 5, 10]):
    dados = [r for r in bessel if float(r['beta']) == b]
    n = np.array([float(r['ordem']) for r in dados])
    teoria = np.array([float(r['amplitude_teorica']) for r in dados])
    medida = np.array([float(r['amplitude_fft']) for r in dados])
    ax.vlines(n, 0, medida, color='#1570a6', lw=1.1)
    ax.plot(n, medida, '.', color='#1570a6', ms=4, label='FFT')
    ax.plot(n, teoria, 'o', mfc='none', mec='#d66517', ms=4, label='Bessel')
    ax.set(xlabel=r'$(f-f_c)$ (kHz)', ylabel='Amplitude', title=rf'$\beta={b:g}$; erro máx. $\approx{max(abs(teoria-medida)):.1e}$')
    ax.legend(loc='upper right')
salvar(fig, 'bessel')

with (BASE / 'evidencias/largura_banda.csv').open() as f:
    bandas = list(csv.DictReader(f))
fig, axes = plt.subplots(1, 2, figsize=(6.65, 2.2), layout='constrained')
for ax, tipo in zip(axes, ['tom', 'audio']):
    dados = [r for r in bandas if r['sinal'] == tipo]
    x = [float(r['beta']) for r in dados]
    for chave, legenda, estilo in [('B99_Hz', 'FFT: 99%', '-'), ('Carson_Hz', 'Carson nominal', '--')]:
        ax.plot(x, np.array([float(r[chave]) for r in dados])/1000, estilo, label=legenda)
    if tipo == 'audio':
        ax.plot(x, np.array([float(r['Carson_efetiva_Hz']) for r in dados])/1000, ':', label='Carson com banda efetiva')
    ax.set(xlabel=r'$\beta$ (referência nominal no áudio)', ylabel='Largura de banda (kHz)', title='Tom de 1 kHz' if tipo == 'tom' else 'Voz: arquivo completo')
    ax.legend(loc='upper left')
salvar(fig, 'bandas')

fig, axes = plt.subplots(2, 2, figsize=(6.65, 2.9), layout='constrained')
for row, b in enumerate([.3, 5]):
    s = sim['modular_audio'](t, integral, b)
    f, _, p = sim['espectro'](s)
    bw, lo, hi = sim['banda99'](f, p)
    ax = axes[row, 0]
    ax.plot((t[i:j]-t[i])*1000, (fc+b*3000*m[i:j])/1000)
    ax.axhline(fc/1000, c='gray', ls='--', lw=.8)
    ax.set(xlabel='Tempo relativo (ms)', ylabel=r'$f_i$ (kHz)', title=rf'Voz: $\beta={b:g}$', ylim=(24,56))
    ax = axes[row, 1]
    lim = 1.5*3000*(b+1)
    mask = abs(f-fc) <= lim
    # Envelope de máximo por coluna para evitar milhões de vértices no PDF.
    xx=(f[mask]-fc)/1000; yy=10*np.log10(np.maximum(p[mask]/max(p),1e-15))
    blocos=np.array_split(np.arange(len(xx)), 1300)
    indices=np.array([v[np.argmax(yy[v])] for v in blocos if len(v)])
    ax.plot(xx[indices], yy[indices], lw=.65)
    for v in [(lo-fc)/1000,(hi-fc)/1000]: ax.axvline(v,c='#d66517',ls=':',lw=1)
    ax.set(xlabel=r'$(f-f_c)$ (kHz)', ylabel='Potência relativa (dB)', title=rf'$B_{{99}}={bw/1000:.2f}$ kHz', ylim=(-75,3))
salvar(fig, 'audio_fm')

fig, axes = plt.subplots(2, 2, figsize=(6.65, 3.55), layout='constrained')
tt=np.arange(fs)/fs; mt=np.cos(2*np.pi*fm*tt)
for row, (tipo, x, tx, sl, df, bm) in enumerate([
    ('Tom',mt,tt,slice(19200,19200+384),5000,1000),
    ('Voz',m,t,slice(i,j),15000,3000)]):
    if tipo == 'Tom': s=sim['modular_tom'](tt,5)
    else: s=sim['modular_audio'](t,integral,5)
    rec=demodular_discriminador(s,fs,fc,df,bm)
    xx=(tx[sl]-tx[sl.start])*1000
    axes[row,0].plot(xx,x[sl],c='black',label='Original')
    axes[row,0].plot(xx,rec[sl],ls='--',c='#d66517',label='Recuperada')
    axes[row,0].set(title=tipo+r': $\beta=5$',ylabel='Amplitude',xlabel='Tempo relativo (ms)')
    axes[row,0].legend(loc='upper right')
    axes[row,1].plot(xx,rec[sl]-x[sl],c='#1570a6',lw=.8)
    axes[row,1].set(title='Erro de reconstrução',ylabel='Erro',xlabel='Tempo relativo (ms)')
salvar(fig,'demodulacao')

fig, axes=plt.subplots(1,2,figsize=(6.65,3.15),layout='constrained',sharey=True)
for ax,b,limiar in zip(axes,[1,5],[8,10]):
    d=np.loadtxt(BASE/'evidencias'/f'snr_beta_{b}.csv',delimiter=';',skiprows=1)
    ax.plot(d[:,0],d[:,1],'.-',c='#1570a6',ms=3,label='Experimental (5 realizações)')
    below=d[:,0]<=limiar; above=d[:,0]>=limiar
    ax.plot(d[below,0],d[below,2],':',c='gray',label='Extrapolação abaixo do limiar')
    ax.plot(d[above,0],d[above,2],'--',c='gray',label='Teoria ideal acima do limiar')
    ax.plot(d[above,0],d[above,3],'-.',c='#d66517',label='Previsão com distorção')
    ax.axvline(limiar,c='gray',ls='-.',lw=.9)
    ax.set(xlabel='SNR de entrada (dB)',ylabel='SNR de saída (dB)',title=rf'$\beta={b}$; limiar: {limiar} dB')
    ax.legend(loc='upper left',fontsize=6)
salvar(fig,'snr')

# Testes de hipóteses: recorte feito APÓS todo o pré-processamento.
f,_,p=sim['espectro'](m)
bef=f[np.searchsorted(np.cumsum(p)/sum(p),.99)]
recorte=m[fs:2*fs]
resultados={'banda_efetiva_Hz':float(bef),'duracao_s':len(m)/fs,
 'rms_completo':float(np.sqrt(np.mean(m*m))),
 'rms_recorte':float(np.sqrt(np.mean(recorte*recorte))),
 'pico_recorte':float(max(abs(recorte))), 'recortes':[]}
for nome,x in [('completo',m),('recorte_1a2s_ganho_fixo',recorte)]:
    tx=np.arange(len(x))/fs
    it=integrate.cumulative_trapezoid(x,tx,initial=0)
    for b in [.3,5]:
        s=sim['modular_audio'](tx,it,b); f,_,p=sim['espectro'](s)
        bw,_,_=sim['banda99'](f,p)
        resultados['recortes'].append({'trecho':nome,'beta':b,'B99_Hz':float(bw)})
M=np.fft.rfft(m); M[np.fft.rfftfreq(len(m),1/fs)>3000]=0
cortada=np.fft.irfft(M,n=len(m))
rmse,erro=medir_erro(m,cortada)
resultados['corte_ideal_direto']={'rmse':float(rmse),'erro_relativo_percentual':float(erro)}
assert abs(bef-1099.6791294642858)<.01
assert abs(resultados['recortes'][-1]['B99_Hz']-22410)<1
assert .00275<rmse<.00277
assert resultados['pico_recorte']==1
for b,esperado in zip([.3,1,5,10],[1,2,6,12]):
    n=np.arange(100); pp=special.jv(n,b)**2
    acumulada=pp[0]+2*np.cumsum(pp[1:])
    assert np.searchsorted(acumulada,.99)+1==esperado
(saida/'evidencias/hipoteses.json').write_text(json.dumps(resultados,ensure_ascii=False,indent=2)+'\n')
print('Figuras recriadas; hipóteses e previsões conferidas.')
