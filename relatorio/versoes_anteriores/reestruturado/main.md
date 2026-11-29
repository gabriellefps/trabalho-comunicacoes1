<!-- Fonte revisada do relatório. As tabelas e quebras de página usam LaTeX
para preservar a composição em seis páginas. main.tex é a versão do Overleaf. -->

\begin{center}
\begin{minipage}{0.12\textwidth}
\includegraphics[width=1.45cm]{figuras/ufrj-logo.png}
\end{minipage}\hfill
\begin{minipage}{0.84\textwidth}\centering
{\small Universidade Federal do Rio de Janeiro -- Comunicações I\\Professor André Noll}\par\medskip
{\Large\bfseries T3 -- FM: índice de modulação,\\largura de banda e ruído}\par\medskip
{\small Caio Marques de Assis -- 121158796\\
Gabrielle Fernandes Palhares de Sousa -- 122145186\\
Victor Cruz -- 123702648\\Rio de Janeiro, novembro de 2026}
\end{minipage}
\end{center}

## Abstract

Este trabalho avalia por simulação em Python a modulação FM de um tom e de voz, a banda que contém 99% da potência e a recuperação por discriminador. As amplitudes espectrais tonais concordaram com Bessel com erros inferiores a $10^{-12}$. A regra de Carson acompanhou o crescimento da banda tonal, mas superestimou a banda ocupada pela voz; testes com banda efetiva e recorte temporal investigaram essa diferença. A demodulação sem ruído apresentou erro relativo de cerca de 2% para a voz, explicado pelo corte do receptor. Com AWGN, as curvas para $\beta=1$ e $5$ revelaram limiares operacionais de 8 e 10 dB e saturação em alta SNR, compatível com a distorção da filtragem.

# Introdução

A FM representa a mensagem pela variação da frequência instantânea de uma portadora de amplitude constante. O aumento do desvio pode melhorar o desempenho com ruído, ao custo de banda. Conforme o tema T3 do enunciado [1], investigam-se quatro aspectos: espectro de Bessel, banda de 99% versus Carson, discriminador por derivada e envelope e curvas de SNR para dois índices de modulação.

# Fundamentação e previsões teóricas

Para uma mensagem normalizada, $|m(t)|\leq1$, adotam-se
\begin{equation}
 s(t)=A_c\cos\!\left[2\pi f_ct+2\pi\Delta f\int_0^t m(\tau)\,d\tau\right],
 \qquad f_i(t)=f_c+\Delta f\,m(t).
\end{equation}
Para $m(t)=\cos(2\pi f_mt)$, $\beta=\Delta f/f_m$ e a fase adicional é $\beta\sin(2\pi f_mt)$. A expansão tonal tem raias em $f_c+nf_m$, com coeficientes $A_cJ_n(\beta)$; as amplitudes comparadas são seus módulos. A potência se redistribui entre raias, mantendo potência total aproximadamente $A_c^2/2$ na faixa aqui simulada.

A estimativa de Carson é $B_C=2(\Delta f+B_m)$ [2]. Para o tom, a previsão independente da FFT é
\begin{equation}
 P_N=J_0^2(\beta)+2\sum_{n=1}^{N}J_n^2(\beta),
 \qquad B_{99}^{\mathrm{Bessel}}=2f_m\min\{N:P_N\geq0{,}99\}.
\end{equation}
\begin{center}
\captionof{table}{Previsões tonais para $f_m=1$ kHz; bandas e desvios em kHz.}
\begin{tabular}{ccccc}\toprule
$\beta$ & $\Delta f$ & $N_{99}$ & $B_{99}^{\mathrm{Bessel}}$ & $B_C$\\\midrule
0,3 & 0,3 & 1 & 2 & 2,6\\
1 & 1 & 2 & 4 & 4\\
5 & 5 & 6 & 12 & 12\\
10 & 10 & 12 & 24 & 22\\\bottomrule
\end{tabular}
\end{center}
Espera-se concentração na portadora e nas primeiras laterais para $\beta=0{,}3$ (regime estreito), e mais laterais para $\beta=5$ e $10$ (regime largo). Carson não é uma identidade para o critério exato de 99%. Para voz, define-se a razão nominal $\beta=\Delta f/3000$; logo, $B_C=7{,}8$ e $36$ kHz para $\beta=0{,}3$ e $5$. A previsão de ganho de SNR, com sua convenção de banda, é apresentada na Seção~\ref{sec:ruido} antes das respectivas medições.

\newpage

# Simulador e análise espectral

O simulador usa Python 3, NumPy, SciPy e Matplotlib. `fm-simulador.py` gera os sinais, as FFTs, as varreduras de banda e chama `topico3.py` para recuperar a mensagem; `topico4.py` executa o experimento com ruído usando o mesmo discriminador. Os resultados são exportados em PNG, CSV e WAV.

\begin{center}
\captionof{table}{Parâmetros usados nos experimentos.}
\begin{tabular}{ll}\toprule
Parâmetro & Valor\\\midrule
Amostragem; portadora; amplitude & $f_s=192$ kHz; $f_c=40$ kHz; $A_c=1$\\
Tom; duração na análise espectral & $f_m=1$ kHz; 1 s\\
Índices do tom; da voz & $0{,}3;1;5;10$; $0{,}3;5$\\
Voz de entrada; duração utilizada & WAV mono, 48 kHz; 4,7787 s\\
Banda nominal da voz & 3 kHz\\
Varredura tonal; de voz & $0\!:\!0{,}1\!:\!10$; $0\!:\!0{,}25\!:\!5$, incluindo $0{,}3$\\\bottomrule
\end{tabular}
\end{center}
O WAV é convertido para ponto flutuante e mono quando necessário, limitado aos primeiros 5 s, tem sua média removida, é reamostrado e filtrado por Butterworth de sexta ordem, corte em 3 kHz, nos dois sentidos (`sosfiltfilt`). Remove-se novamente a média e normaliza-se pelo pico. Essa filtragem tem transição gradual e não limita estritamente a banda. A fase FM usa integração por trapézios; o tom usa a fase analítica.

A maior borda de Carson é 58 kHz (voz, $\beta=5$), abaixo de $f_s/2=96$ kHz. Isso oferece margem para a banda significativa, sem supor que FM tenha suporte espectral finito. Para o tom de 1 s, o espaçamento da FFT é 1 Hz; portadora e laterais coincidem com a grade, dispensando janela adicional na comparação de amplitudes [3].

Com $X[k]=\operatorname{rFFT}\{s\}[k]/L$, usam-se amplitude $2|X[k]|$ e potência $2|X[k]|^2$ nos pontos internos; DC e Nyquist, quando presente, não são duplicados. A soma das potências coincide com a potência média temporal. Os quantis de 0,5% e 99,5% da potência acumulada unilateral definem $f_L,f_H$ e $B_{99}=f_H-f_L$; as raias dos limites são incluídas. Trata-se de um intervalo de caudas iguais, não de uma busca genérica pelo menor intervalo possível.

## Validação tonal com Bessel

![Amplitudes tonais medidas e previstas. O eixo horizontal coincide numericamente com a ordem lateral porque $f_m=1$ kHz.](figuras/bessel.png)

As quatro comparações satisfizeram a verificação automática de erro máximo menor que $10^{-8}$; os erros observados foram de ordem $10^{-13}$. O módulo de $J_0(\beta)$ não é monotônico: aumentar $\beta$ redistribui potência, sem aumentar a amplitude da portadora. Os CSVs preservam cada ordem, frequência e amplitude.

\newpage

# Banda ocupada e voz: resultados e discrepâncias

![Varreduras de banda: tom e voz. A curva com banda efetiva mantém os desvios originais, alterando apenas a banda da mensagem em Carson.](figuras/bandas.png)

Para o tom, a FFT confirmou $B_{99}=2;4;12;24$ kHz nos quatro índices previstos. Definindo $\varepsilon_C=100(B_{99}-B_C)/B_C$, obtiveram-se $-23{,}08\%;0\%;0\%;+9{,}09\%$. Os degraus da figura resultam da inclusão de pares de raias, separados por $2f_m$. Em $\beta=10$, $P_{11}=0{,}989958<0{,}99$; a ordem 12 é necessária. Assim, a diferença de 24 contra 22 kHz é compatível com o critério de potência, sem indicar erro da FFT. Em $\beta=0$, uma única raia pode ter banda medida nula, embora Carson forneça uma estimativa não nula.

![Voz modulada nos regimes estreito e largo. As curvas temporais mostram a frequência instantânea teórica nos mesmos 100 ms de maior energia (1,016 a 1,116 s); linhas pontilhadas delimitam a banda de 99%.](figuras/audio_fm.png)

Na voz completa, $B_{99}=0{,}982$ e $15{,}033$ kHz, inferiores a Carson em 87,41% e 58,24%. Para investigar, mediu-se a banda unilateral que acumula 99% da potência da mensagem: $B_{m,99}=1099{,}68$ Hz. Substituí-la em Carson, mantendo $\Delta f=0{,}9$ e 15 kHz, reduz as previsões a 3,999 e 32,199 kHz, mas não elimina a diferença. A banda efetiva da mensagem, isoladamente, é insuficiente.

Uma segunda hipótese associa a concentração de potência junto à portadora aos intervalos de baixa amplitude. Testou-se o recorte de 1 a 2 s após o pré-processamento, mantendo o ganho e os desvios. O pico desse recorte permanece 1; portanto, não houve renormalização.
\begin{center}
\captionof{table}{Teste do efeito do trecho escolhido, com ganho fixo.}
\begin{tabular}{lccc}\toprule
Trecho & RMS & $B_{99}$, $\beta=0{,}3$ (kHz) & $B_{99}$, $\beta=5$ (kHz)\\\midrule
Completo & 0,13015 & 0,982 & 15,033\\
1 a 2 s & 0,20857 & 1,472 & 22,410\\\bottomrule
\end{tabular}
\end{center}
O erro relativo a Carson para $\beta=5$ cai a 37,75%. O teste apoia a influência da distribuição temporal da amplitude; o recorte também muda o conteúdo espectral e a janela de observação, impedindo atribuição exclusiva às pausas. Carson usa desvios de pico e uma banda de referência, enquanto $B_{99}$ depende da distribuição de potência efetivamente observada.

\newpage

# Discriminador: implementação e validação

O receptor implementa **limitador, derivada, envelope, retirada da portadora e passa-baixas**. Para a entrada real $r(t)$, calcula-se o envelope analítico $a(t)=|r(t)+j\mathcal H\{r(t)\}|$ e aplica-se $u(t)=r(t)/\max[a(t),10^{-12}]$. O limitador reduz flutuações de amplitude; não remove o ruído de fase.

A derivada é espectral: $\mathcal F\{u'\}(f)=j2\pi f\,\mathcal F\{u\}(f)$. A obtenção de $|u'+j\mathcal H\{u'\}|$ realiza o detector de envelope, convertendo variação de frequência em amplitude. No regime ideal, com frequência instantânea positiva e separação espectral adequada, esse envelope aproxima $2\pi[f_c+\Delta f\,m(t)]$. Assim,
\begin{equation}
 \widehat m(t)=\operatorname{LPF}_{B_m}\!\left\{
 \frac{|u'(t)+j\mathcal H\{u'(t)\}|/(2\pi)-f_c}{\Delta f}
 \right\}.
\end{equation}
O passa-baixas zera pontos da FFT com $|f|>B_m$, preservando o tom no corte. O código exige $f_c>\Delta f>0$ e borda de Carson abaixo de Nyquist. Hilbert, derivada e filtros operam sobre todo o registro: o receptor é idealizado e offline. A periodicidade implícita da FFT pode afetar as bordas. Na validação sem ruído não se aplica passa-faixa de entrada.

![Recuperação sem ruído para $\beta=5$: tom e voz, com os respectivos erros. A escala do erro tonal é da ordem da precisão numérica; a do áudio é maior.](figuras/demodulacao.png)

O RMSE é $\sqrt{\langle(\widehat m-m)^2\rangle}$ e o erro relativo é $100\,\mathrm{RMSE}/\sqrt{\langle m^2\rangle}$, sem ajuste posterior de ganho. Nesta validação usam-se os 90% centrais, descartando 5% de cada borda.
\begin{center}
\captionof{table}{Validação do discriminador sem ruído, nos 90% centrais.}
\begin{tabular}{lccc}\toprule
Mensagem & $\beta$ & RMSE & Erro relativo (\%)\\\midrule
Tom & 0,3; 1; 5; 10 & $\leq1{,}30\times10^{-12}$ & $<2\times10^{-10}$\\
Voz & 0,3 & $2{,}76268\times10^{-3}$ & 2,01390\\
Voz & 5 & $2{,}76072\times10^{-3}$ & 2,01247\\\bottomrule
\end{tabular}
\end{center}
**Teste da discrepância do áudio.** A mensagem foi pré-filtrada por Butterworth, mas o receptor corta idealmente em 3 kHz. Aplicar esse mesmo corte diretamente à mensagem, sem modulador nem demodulador, produz RMSE $2{,}76077\times10^{-3}$ e erro relativo 2,01251%. A proximidade com os valores medidos indica que a remoção do conteúdo residual acima de 3 kHz explica quase todo o erro. Integração numérica e bordas podem contribuir para a diferença restante.

Os quatro testes de `test_topico3.py` passaram: derivada de senoide, recuperação tonal para quatro índices e três amplitudes, mensagem de duas frequências e rejeição de parâmetros incompatíveis. Os WAVs original e recuperados usam o mesmo ganho e o mesmo trecho central para permitir comparação auditiva, sem substituir as métricas objetivas.

\newpage

# FM com AWGN: previsão, experimento e limiar
\label{sec:ruido}

## Convenção e previsão de ganho

Define-se a entrada como a razão sinal/ruído **após o passa-faixa**, de largura positiva $B_R=B_C=2B_m(\beta+1)$, centrado em $f_c$, com faixa espelhada em frequências negativas. Para densidade bilateral $N_0/2$, a potência de ruído é $N_0B_R$. Com tom unitário e operação acima do limiar, a aproximação de pequeno ruído de fase [2] dá
\begin{equation}
 \gamma_{\mathrm{out}}\simeq
 \frac{3\Delta f^2B_R}{2B_m^3}\,\gamma_{\mathrm{in}}
 =3\beta^2(\beta+1)\gamma_{\mathrm{in}}.
\end{equation}
Portanto, os ganhos previstos são 7,78 dB ($\beta=1$, banda de 4 kHz) e 26,53 dB ($\beta=5$, banda de 12 kHz). Se a entrada fosse referida a $A_c^2/(2N_0B_m)$, o fator seria $(3/2)\beta^2$: as duas convenções não devem ser misturadas. Manter a SNR após filtros de bandas distintas também não equivale a manter o mesmo $N_0$.

## Procedimento e medição

Geram-se amostras gaussianas brancas; sinal e ruído passam pelo mesmo passa-faixa ideal por FFT. O ruído filtrado é escalado para $P_n=P_s/10^{\mathrm{SNR}_{in}/10}$, em que $P_s$ é a potência do sinal filtrado. Soma-se então o ruído ao sinal. A recepção usa o discriminador anterior, passa-baixas em 1 kHz e remoção da média da saída. O canal de origem é AWGN; após o filtro, o ruído é limitado à banda de recepção.

A varredura usa registros de **0,2 s**, entrada de $-10$ a 35 dB, passo de 1 dB e cinco realizações independentes por ponto. O gerador `default_rng(42)` é inicializado uma única vez, após a validação limpa; as demonstrações anteriores consomem a mesma sequência. Calcula-se
\begin{equation}
 \mathrm{SNR}_{out}=10\log_{10}
 \frac{\langle m^2\rangle}
 {\frac{1}{5}\sum_{q=1}^{5}\langle(\widehat m_q-m)^2\rangle}.
\end{equation}
A média é feita nas potências, antes da conversão em dB. Nesta etapa tonal e periódica, usa-se o registro inteiro; a métrica inclui ruído e distorção em relação à mensagem original, sem ajuste de ganho. As demonstrações de 1 s e uma realização são distintas da varredura. As curvas não fornecem intervalos de confiança.

![SNR de saída versus entrada, dois índices, previsões ideal e com distorção. A teoria abaixo do limiar aparece apenas como extrapolação; linhas verticais marcam o critério operacional.](figuras/snr.png)

## Resultados

O limiar operacional é o primeiro ponto cuja diferença absoluta para a teoria ideal é $\leq1$ dB em três entradas consecutivas: 8 dB para $\beta=1$ e 10 dB para $\beta=5$. É uma estimativa com passo de 1 dB, dependente do receptor e do critério, não uma constante universal. Abaixo dele há degradação acentuada; acima, a aproximação linear descreve a região intermediária, até a distorção limitar a saída. Os valores numéricos e o teste dessa limitação estão na página seguinte.

\newpage

# Distorção do receptor, conclusões e reprodução

A hipótese para a saturação em alta SNR é que o passa-faixa em Carson remove laterais do sinal FM. Testou-se a cadeia com esse filtro e sem ruído, obtendo SNRs limite de 46,13 e 50,44 dB. Sem o passa-faixa, a validação tonal apresenta apenas erro numérico. Somar aproximadamente as potências de erro de ruído e de distorção prevê, em escala linear,
\begin{equation}
 \frac{1}{\gamma_{\mathrm{corr}}}=\frac{1}{\gamma_{\mathrm{ideal}}}
 +\frac{1}{\gamma_{\mathrm{lim}}}.
\end{equation}
O limite é medido em um ensaio separado, sem ajuste aos pontos ruidosos. A aproximação ignora correlações e mudanças da resposta ao ruído causadas pela filtragem; aplica-se somente acima do limiar.

\begin{center}
\captionof{table}{Resultados das curvas (média de cinco potências de erro). SNRs e ganhos em dB.}
\begin{tabular}{lrr}\toprule
Grandeza & $\beta=1$ & $\beta=5$\\\midrule
SNR de saída, entrada de 15 dB & 22,79 & 41,31\\
Ganho experimental a 15 dB & 7,79 & 26,31\\
Ganho ideal previsto & 7,78 & 26,53\\
Limiar operacional de entrada & 8 & 10\\
SNR limite sem AWGN, com passa-faixa & 46,13 & 50,44\\\midrule
SNR ideal, entrada de 35 dB & 42,78 & 61,53\\
SNR experimental, entrada de 35 dB & 40,93 & 50,22\\
SNR corrigida, entrada de 35 dB & 41,13 & 50,11\\
Discrepância absoluta ideal & 1,85 & 11,31\\
Discrepância absoluta corrigida & 0,20 & 0,11\\\bottomrule
\end{tabular}
\end{center}
A correção aproxima a curva observada, sustentando a hipótese de distorção por limitação espectral. A 15 dB, os ganhos medidos diferem da previsão em 0,01 e 0,22 dB; aumentar $\beta$ melhora a saída em 18,52 dB nessa convenção, triplicando a banda de recepção. A diferença residual decorre também das cinco realizações finitas e das aproximações do receptor ideal.

## Conclusões

As quatro tarefas do tema T3 foram verificadas. A expansão de Bessel descreveu as amplitudes tonais e o critério de 99% explicou os degraus de banda. Na voz, banda efetiva e seleção temporal alteraram a ocupação espectral; Carson permaneceu uma estimativa, não uma igualdade. O discriminador recuperou o tom com erro numérico e a voz com erro de cerca de 2%, explicado pelo corte em 3 kHz. Com AWGN, observou-se ganho de FM acima do limiar e forte degradação abaixo dele. O ensaio sem ruído com passa-faixa explicou a saturação em alta SNR. Esses resultados dependem dos filtros e das bandas declaradas.

## Código e reprodutibilidade

Repositório: \url{https://github.com/gabriellefps/trabalho-comunicacoes1}. Revisão local analisada: `036a5c1`. Ambiente de verificação: Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3 e Matplotlib 3.10.9. Na raiz, executar `python3 fm-simulador.py --audio audio.wav --sem-janelas`, depois `python3 topico4.py --sem-janelas` e `python3 -m unittest test_topico3.py`. Os CSVs e WAVs ficam em `resultados/`; as figuras compactas e os testes adicionais são reproduzidos por `python3 relatorio/reproduzir_analises.py`.

Alterações ao vivo devem respeitar Nyquist, $f_c>\Delta f$ e a coerência da FFT ($f_cT,f_mT$ inteiros). Em $f_m=1000{,}5$ Hz, $T=1$ s e $\beta=3$, o vazamento causa erro de Bessel de 0,123 e interrompe a execução; a duração deve ser compatibilizada. Os scripts têm parâmetros independentes.

## Declaração de uso de IA

ChatGPT e Codex auxiliaram na implementação, nos cálculos espectrais, no estudo de AWGN e na revisão do relatório. Conforme o registro do grupo, foram testados sinais e corrigidas a organização dos gráficos, a frequência instantânea exibida e a seleção dos trechos. Nesta revisão, o Codex reexecutou as simulações e os testes, acrescentou a validação do discriminador e explicitou as médias das curvas. Cabe ao grupo conferir o texto final e compreender o código para a arguição.

## Referências

{\footnotesize
[1] NOLL, André. *Comunicações I -- Trabalhos de simulação em Python*. Enunciado fornecido à turma, regras gerais e tema T3.\par
[2] WARD, Darren. *Communications II: Part I -- Communications Principles*. 2004, seção 3.4. \url{https://courses.physics.illinois.edu/ece458/comms2.pdf}.\par
[3] SciPy. *Signal Processing: Spectral Analysis*. \url{https://docs.scipy.org/doc/scipy/tutorial/signal.html#spectral-analysis}. Acesso em 28 nov. 2026.
}
