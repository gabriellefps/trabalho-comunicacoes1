::::: titlepage
![image](./ufrj logo.png){width="8cm"}\
[Comunicações I]{.smallcaps}\
[Professor André Noll]{.smallcaps}\

------------------------------------------------------------------------

\

**T3 -- FM: Índice de Modulação,\
Largura de Banda e Ruído**

------------------------------------------------------------------------

\

:::: minipage
::: flushleft
**Alunos -- DRE:**\
Caio Marques de Assis -- 121158796\
Gabrielle Fernandes Palhares de Sousa -- 122145186\
Victor Cruz -- \[DRE\]
:::
::::

Rio de Janeiro\
Novembro de 2026
:::::

# Introdução

A modulação em frequência (FM) transmite informação por meio da variação
da frequência instantânea de uma portadora, mantendo sua amplitude
constante. Embora apresente maior imunidade a determinadas perturbações
de amplitude, pode exigir uma largura de banda superior à da mensagem
original.

Este trabalho investiga a influência do índice de modulação sobre a
distribuição espectral e a largura de banda ocupada, comparando
resultados computacionais com as funções de Bessel e a regra de Carson.
Também são considerados sinais reais de áudio, permitindo analisar as
limitações das aproximações teóricas.

Também se investiga o desempenho da FM na presença de ruído AWGN,
considerando o ganho de SNR, o efeito limiar e a influência da filtragem
no receptor.

# Fundamentação teórica e previsão

## Modulação FM

Para uma mensagem normalizada $m(t)$, com $|m(t)|\leq1$, o sinal FM é
dado por [@noll]

$$\begin{equation}
s(t)=A_c\cos\left[
2\pi f_ct+2\pi\Delta f
\int_0^t m(\tau)d\tau
\right],
\end{equation}$$

em que $A_c$ é a amplitude da portadora, $f_c$ sua frequência e
$\Delta f$ o desvio máximo de frequência.

A frequência instantânea e o índice de modulação são definidos por

$$\begin{equation}
f_i(t)=f_c+\Delta f\,m(t),
\qquad
\beta=\frac{\Delta f}{B_m},
\end{equation}$$

sendo $B_m$ a banda da mensagem. Para um tom puro, $B_m=f_m$.

Valores de $\beta\ll1$ caracterizam a FM de banda estreita (NBFM),
enquanto $\beta\gg1$ caracterizam a FM de banda larga (WBFM).

## Modulação tonal e funções de Bessel

Para $m(t)=\cos(2\pi f_mt)$, obtém-se

$$\begin{equation}
s(t)=A_c\cos[
2\pi f_ct+\beta\sin(2\pi f_mt)].
\end{equation}$$

A expansão em funções de Bessel de primeira espécie resulta em

$$\begin{equation}
s(t)=A_c\sum_{n=-\infty}^{\infty}
J_n(\beta)\cos[2\pi(f_c+nf_m)t].
\end{equation}$$

Assim, as componentes espectrais estão localizadas em $f_c+nf_m$, com
amplitudes $A_c|J_n(\beta)|$.

Espera-se que o aumento de $\beta$ redistribua a potência entre um
número maior de bandas laterais significativas. A amplitude da
portadora, determinada por $J_0(\beta)$, apresenta comportamento não
monotônico.

## Regra de Carson

A largura de banda de um sinal FM pode ser estimada pela regra de Carson
[@noll]:

$$\begin{equation}
B_C\approx2(\Delta f+B_m)
=2B_m(\beta+1).
\end{equation}$$

Essa aproximação é usualmente associada a 98% da potência, enquanto a
simulação utiliza o critério de 99%.

Para o tom puro, a fração de potência contida entre as ordens $-N$ e $N$
é dada por

$$\begin{equation}
P_N=J_0^2(\beta)+
2\sum_{n=1}^{N}J_n^2(\beta).
\end{equation}$$

A menor ordem $N$ que satisfaz $P_N\geq0,99$ determina a largura de
banda teórica $B_{99}=2Nf_m$.

::: {#tab:previsao}
  --------- ------------ ---------- -------
   $\beta$   $\Delta f$   $B_{99}$   $B_C$
               (kHz)       (kHz)     (kHz)
     0,3        0,3          2        2,6
      1          1           4        4,0
      5          5           12      12,0
     10          10          24      22,0
  --------- ------------ ---------- -------

  : Previsões teóricas para $f_m=1$ kHz.
:::

[]{#tab:previsao label="tab:previsao"}

Para o áudio, considerando banda nominal de 3 kHz, Carson prevê larguras
de banda de 7,8 kHz e 36 kHz para $\beta=0,3$ e $\beta=5$,
respectivamente.

# Metodologia e simulador

O simulador foi desenvolvido em Python utilizando NumPy, SciPy e
Matplotlib para operações numéricas, processamento de sinais e geração
de gráficos.

  Parâmetro                       Valor
  -------------------------- ---------------
  Frequência de amostragem       192 kHz
  Frequência da portadora        40 kHz
  Frequência do tom               1 kHz
  Amplitude da portadora            1
  Banda nominal do áudio          3 kHz
  $\beta$ do tom              0,3; 1; 5; 10
  $\beta$ do áudio               0,3; 5
  Duração do tom                   1 s
  Duração máxima do áudio          5 s

  : Parâmetros da simulação.

Para o áudio com $\beta=5$, a maior frequência significativa estimada
por Carson é de 58 kHz. A frequência de amostragem adotada supera o
dobro desse valor, proporcionando margem em relação ao critério de
Nyquist.

## Geração dos sinais

Os sinais tonais foram gerados diretamente pela equação da FM. Para os
arquivos WAV, realizou-se conversão para mono, remoção da componente
contínua, reamostragem e filtragem passa-baixas Butterworth de sexta
ordem, com frequência de corte de 3 kHz.

A filtragem foi aplicada nos dois sentidos por meio da função
`sosfiltfilt`. O áudio foi normalizado pelo máximo absoluto e integrado
numericamente pelo método dos trapézios.

Para o áudio, utilizou-se a razão de desvio referenciada à banda
nominal:

$$\begin{equation}
\Delta f=\beta\cdot3000~\mathrm{Hz}.
\end{equation}$$

## Análise espectral

A FFT unilateral foi normalizada pelo número de amostras, com correção
dos fatores de amplitude e potência. As amplitudes tonais foram
comparadas com os valores obtidos pela função `scipy.special.jv`.

Para determinar a banda ocupada, calculou-se a potência espectral
acumulada:

$$\begin{equation}
C[k]=
\frac{\sum_{i=0}^{k}P[i]}
{\sum_{i=0}^{K}P[i]}.
\end{equation}$$

As frequências $f_L$ e $f_H$ correspondem aos limites de 0,5% e 99,5% da
potência acumulada. A largura de banda contendo pelo menos 99% da
potência é dada por

$$\begin{equation}
B_{99}=f_H-f_L.
\end{equation}$$

Realizou-se uma varredura de $\beta$ entre 0 e 10 para o tom, com passo
de 0,1, e entre 0 e 5 para o áudio, com passo de 0,25, incluindo os
índices específicos do experimento.

# Resultados e discussão

## Comparação com Bessel

A Figura [1](#fig:bessel){reference-type="ref" reference="fig:bessel"}
apresenta os sinais tonais e a comparação entre as amplitudes espectrais
teóricas e experimentais.

<figure id="fig:bessel" data-latex-placement="H">
<img src="./01_tom_bessel.png" />
<figcaption>Comparação entre FFT e funções de Bessel para quatro índices
de modulação.</figcaption>
</figure>

Para $\beta=0,3$, observou-se concentração da potência na portadora e
nas primeiras bandas laterais. Para $\beta=5$ e $\beta=10$, verificou-se
a distribuição da potência entre um número maior de componentes.

Os erros máximos entre as amplitudes teóricas e experimentais foram da
ordem de $10^{-13}$, demonstrando excelente concordância numérica para
os parâmetros adotados.

## Regra de Carson para o tom puro

<figure id="fig:carson_tom" data-latex-placement="H">
<img src="./02_carson_tom.png" />
<figcaption>Largura de banda tonal em função de <span
class="math inline"><em>β</em></span>.</figcaption>
</figure>

  --------- -------- ------- -------- ----------
   $\beta$   Bessel    FFT    Carson     Erro
             (kHz)    (kHz)   (kHz)      (%)
     0,3       2        2      2,6     $-23,08$
      1        4        4       4       $0,00$
      5        12      12       12      $0,00$
     10        24      24       22     $+9,09$
  --------- -------- ------- -------- ----------

  : Comparação entre teoria e simulação.

Os valores de $B_{99}$ obtidos pela FFT coincidiram com os calculados
pelas funções de Bessel.

O comportamento em degraus decorre da natureza discreta do espectro
tonal. Cada novo par de bandas laterais incluído aumenta a largura de
banda em $2f_m$.

Para $\beta=0,3$, a concentração de potência nas primeiras componentes
resulta em uma banda inferior à estimativa de Carson. Para $\beta=10$, o
critério de 98% exige componentes até a ordem 11, enquanto o de 99%
exige a ordem 12, explicando a diferença entre 22 e 24 kHz.

## Modulação de áudio

Foram utilizados um áudio sintético, um trecho musical e uma gravação de
voz humana. A gravação possui duração de 4,78 s e frequência de
amostragem original de 48 kHz.

<figure id="fig:audio" data-latex-placement="H">
<img src="./03_audio_fm.png" />
<figcaption>Frequência instantânea teórica e espectros da voz modulada
em NBFM e WBFM.</figcaption>
</figure>

O aumento de $\beta$ provocou maior variação da frequência instantânea e
expansão do espectro, conforme previsto teoricamente.

  ----------------- ------------- -----------
  Mensagem           $\beta=0,3$   $\beta=5$
                        (kHz)        (kHz)
  Áudio sintético       2,64         30,24
  Música                2,16         17,03
  Voz humana            0,98         15,03
  Carson nominal        7,80         36,00
  ----------------- ------------- -----------

  : Larguras de banda de 99% dos áudios.

Para todas as mensagens, as larguras de banda medidas ficaram abaixo da
estimativa de Carson.

## Investigação das discrepâncias

Após a filtragem, verificou-se que 99% da potência da mensagem de voz
estava concentrada abaixo de 1.099,7 Hz, valor inferior à banda nominal
de 3 kHz.

Como primeiro teste, utilizou-se essa banda efetiva no cálculo de
Carson, mantendo os desvios máximos originais.

<figure id="fig:carson_audio" data-latex-placement="H">
<img src="./04_carson_audio.png" />
<figcaption>Comparação entre FFT e Carson para a voz.</figcaption>
</figure>

As estimativas foram reduzidas de 7,80 para 4,00 kHz e de 36,00 para
32,20 kHz. Entretanto, permaneceram superiores aos valores
experimentais, indicando que a banda efetiva não explica integralmente
as diferenças.

Uma segunda hipótese considera a influência das pausas e da distribuição
temporal da amplitude da mensagem. Durante as pausas, $m(t)\approx0$ e,
consequentemente, $f_i(t)\approx f_c$, favorecendo a concentração de
potência nas proximidades da portadora.

Para investigar essa hipótese, foi selecionado o intervalo entre 1 e 2
segundos da gravação, com maior atividade vocal.

  Parâmetro                 Completo    Trecho de 1 s
  ------------------------ ----------- ---------------
  Amplitude RMS              0,1302        0,2085
  $B_{99}$ ($\beta=0,3$)    0,98 kHz      1,47 kHz
  $B_{99}$ ($\beta=5$)      15,03 kHz     22,41 kHz

  : Influência da seleção do trecho de voz.

Para $\beta=5$, a diferença relativa em relação a Carson diminuiu de
58,2% para 37,8%. O resultado apoia a hipótese de que a distribuição
temporal da amplitude influencia a banda ocupada.

Entretanto, o recorte também modifica o conteúdo espectral e pode
alterar a normalização pelo pico, não sendo possível atribuir a
diferença exclusivamente às pausas.

# Desempenho da FM na presença de ruído

## Fundamentação teórica

Considerando um canal com ruído branco gaussiano aditivo (AWGN), o sinal
recebido é dado por

$$\begin{equation}
r(t)=s(t)+n(t).
\end{equation}$$

O limitador de amplitude do discriminador reduz as flutuações de
amplitude, mas não elimina as perturbações de fase introduzidas pelo
ruído.

Para uma mensagem tonal e operação acima do limiar, a relação entre as
SNRs de entrada e saída, em escala linear, é dada por

$$\begin{equation}
\frac{\gamma_{out}}{\gamma_{in}}
\approx\frac{3\Delta f^2 B_C}{2B_m^3},
\end{equation}$$

considerando a potência do ruído na banda de recepção $B_C$.
Substituindo $\Delta f=\beta B_m$ e a regra de Carson, obtém-se

$$\begin{equation}
\gamma_{out}\approx
3\beta^2(\beta+1)\gamma_{in}.
\end{equation}$$

Em decibéis, o ganho teórico de FM é

$$\begin{equation}
G_{\mathrm{FM}}=
10\log_{10}[3\beta^2(\beta+1)].
\end{equation}$$

Assim, são previstos ganhos de 7,78 dB e 26,53 dB para $\beta=1$ e
$\beta=5$, respectivamente.

## Metodologia

Utilizaram-se os mesmos parâmetros tonais das etapas anteriores, com
$\beta=1$ e $\beta=5$, e o discriminador desenvolvido no tópico 3.

O sinal modulado e o ruído foram submetidos a um filtro passa-faixa
ideal, implementado por FFT e dimensionado pela regra de Carson. A
potência do ruído filtrado foi ajustada conforme a SNR desejada:

$$\begin{equation}
P_n=\frac{P_s}{10^{\mathrm{SNR}_{in}/10}}.
\end{equation}$$

Após a demodulação, calculou-se a SNR de saída pela potência da mensagem
original em relação à potência do erro:

$$\begin{equation}
\mathrm{SNR}_{out}=
10\log_{10}\left(
\frac{\sum_k m^2[k]}
{\sum_k(\hat{m}[k]-m[k])^2}
\right).
\end{equation}$$

Realizou-se uma varredura da SNR de entrada entre $-10$ e 35 dB, com
passo de 1 dB e cinco realizações de ruído por ponto, utilizando uma
semente fixa para garantir a reprodutibilidade.

## Resultados e efeito limiar

A validação sem ruído e sem o filtro passa-faixa apresentou RMSE da
ordem de $10^{-12}$, confirmando o funcionamento do demodulador.

::: {#tab:resultados_fm_ruido}
+-------------------------+---------------------+---------------------+
| Parâmetro               | $\beta=1$           | $\beta=5$           |
+:========================+:===================:+:===================:+
| Banda de Carson (kHz)   | 4                   | 12                  |
+-------------------------+---------------------+---------------------+
| RMSE sem ruído          | $1,01\cdot10^{-12}$ | $3,53\cdot10^{-13}$ |
+-------------------------+---------------------+---------------------+
| SNR de entrada (dB)     | 15,00               | 15,00               |
+-------------------------+---------------------+---------------------+
| SNR de saída (dB)       | 22,72               | 40,88               |
+-------------------------+---------------------+---------------------+
| Ganho experimental (dB) | 7,72                | 25,88               |
+-------------------------+---------------------+---------------------+
| Ganho teórico (dB)      | 7,78                | 26,53               |
+-------------------------+---------------------+---------------------+
| Limiar estimado (dB)    | 8                   | 10                  |
+-------------------------+---------------------+---------------------+
| SNR limite (dB)         | 46,13               | 50,44               |
+-------------------------+---------------------+---------------------+
| SNR de entrada de 35 dB                                             |
+-------------------------+---------------------+---------------------+
| SNR ideal (dB)          | 42,78               | 61,53               |
+-------------------------+---------------------+---------------------+
| SNR experimental (dB)   | 40,93               | 50,22               |
+-------------------------+---------------------+---------------------+
| SNR corrigida (dB)      | 41,13               | 50,11               |
+-------------------------+---------------------+---------------------+

: Resultados da simulação FM com AWGN.
:::

[]{#tab:resultados_fm_ruido label="tab:resultados_fm_ruido"}

Para SNR de entrada de 15 dB, os ganhos experimentais apresentaram
diferenças de 0,06 dB e 0,65 dB em relação à teoria. O aumento de
$\beta$ proporcionou uma melhoria de 18,16 dB na SNR de saída, ao custo
de triplicar a banda de Carson.

O efeito limiar foi identificado pelo primeiro ponto em que a diferença
absoluta entre teoria ideal e simulação permaneceu inferior ou igual a 1
dB durante três pontos consecutivos. Obtiveram-se limiares de 8 dB e 10
dB, respectivamente.

Abaixo do limiar, as perturbações de fase invalidam a aproximação
linear, provocando degradação acentuada da demodulação.

## Investigação das discrepâncias

Para SNRs elevadas, observou-se uma tendência de saturação das curvas
experimentais, especialmente para $\beta=5$.

Investigou-se a influência do filtro passa-faixa, que elimina
componentes espectrais do sinal FM. Mesmo sem AWGN, foram obtidos
limites de SNR de 46,13 dB e 50,44 dB.

Considerando aproximadamente independentes as contribuições de ruído e
distorção, suas potências de erro podem ser somadas. Em escala linear,
obtém-se a previsão corrigida:

$$\begin{equation}
\frac{1}{\gamma_{\mathrm{corr}}}
=
\frac{1}{\gamma_{\mathrm{ideal}}}
+
\frac{1}{\gamma_{\mathrm{lim}}}.
\end{equation}$$

<figure id="fig:fm_teoria_corrigida" data-latex-placement="H">
<img src="./10_fm_teoria_corrigida.png" />
<figcaption>Comparação entre as SNRs experimental, ideal e corrigida
pela distorção do receptor.</figcaption>
</figure>

Para SNR de entrada de 35 dB, a correção reduziu as discrepâncias de
1,85 para 0,20 dB, no caso de $\beta=1$, e de 11,31 para 0,11 dB, no
caso de $\beta=5$.

Os resultados sustentam a hipótese de que a limitação espectral do
receptor é responsável pela saturação observada. A previsão corrigida
permanece restrita ao regime acima do limiar e depende das
características do receptor implementado.

# Conclusões

Os experimentos confirmaram a influência do índice de modulação sobre a
distribuição espectral e a largura de banda dos sinais FM.

A comparação entre FFT e Bessel apresentou erros da ordem de $10^{-13}$,
demonstrando concordância entre a implementação e o modelo teórico.

A regra de Carson descreveu adequadamente a tendência de crescimento da
banda ocupada, mas apresentou discrepâncias para mensagens reais de
áudio.

Os testes complementares indicaram que o conteúdo espectral e a
distribuição temporal da amplitude contribuem para essas diferenças.
Portanto, Carson deve ser interpretada como uma estimativa, considerando
as características da mensagem e o critério de potência adotado.

Na presença de AWGN, o aumento do índice de modulação proporcionou maior
ganho de SNR acima do limiar, ao custo de maior ocupação espectral. A
investigação da distorção introduzida pela filtragem permitiu corrigir a
previsão teórica, reduzindo significativamente as discrepâncias em
condições de SNR elevada.

# Declaração de uso de IA {#declaração-de-uso-de-ia .unnumbered}

Utilizou-se o ChatGPT como auxílio na implementação do simulador, na
elaboração dos cálculos espectrais, na investigação de hipóteses e na
organização do relatório. O grupo realizou testes locais com sinais
sintéticos e reais, identificando problemas na visualização temporal.
Foram corrigidas a organização dos gráficos, a representação da
frequência instantânea e a seleção dos trechos visualizados.

O ChatGPT e o Codex também auxiliaram na implementação e integração do
estudo de ruído em FM, cujos resultados foram verificados por simulações
locais e comparações teóricas.

::: thebibliography
9

NOLL, André. *Modulação em Ângulo (FM/PM)*. Material didático de
Comunicações I, UFRJ.
:::
