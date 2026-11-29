# trabalho-comunicacoes1

Simulação do trabalho T3 de Comunicações I: modulação FM, espectro de Bessel,
largura de banda e demodulação por discriminador.

## Como executar

Dependências: Python 3, NumPy, SciPy e Matplotlib.

```bash
python3 -m pip install numpy scipy matplotlib
python3 fm-simulador.py
```

O simulador usa `audio.wav` por padrão. Para outro arquivo ou execução sem
abrir janelas:

```bash
python3 fm-simulador.py --audio audio.wav --sem-janelas
```

## Tópico 3 — Demodulador discriminador

O receptor está em `topico3.py` e é chamado pelo `fm-simulador.py` com os
mesmos sinais do tópico 1: tom de 1 kHz com β = 0,3; 1; 5; 10 e áudio
com β = 0,3 e 5. A validação desta etapa é feita **sem ruído**.

O código segue estas etapas:

1. **Limitador:** divide o sinal pelo envelope obtido com Hilbert, deixando
   a amplitude da portadora igual a 1.
2. **Derivada espectral:** multiplica a FFT por `j * 2 * pi * frequencia`.
   Isso transforma a variação de frequência em variação de envelope e evita
   a atenuação de ganho da diferença central (`np.gradient`).
3. **Detector de envelope:** calcula o módulo do sinal analítico da derivada.
4. **Remoção da portadora e escala:** usa
   `mensagem = (envelope / (2 * pi) - frequencia_portadora) / desvio_frequencia`.
   Aqui a subtração da portadora conhecida é adequada porque a derivada é
   espectral. A fórmula pressupõe mensagem normalizada e frequência
   instantânea positiva: `frequencia_portadora > desvio_frequencia`.
5. **Passa-baixas ideal:** zera as componentes da FFT acima da banda da
   mensagem, sem atenuar o tom na frequência de corte nem introduzir atraso.

A derivada, Hilbert e o filtro ideal operam sobre o sinal inteiro; este é um
receptor de simulação offline. A FFT pressupõe repetição periódica do trecho,
o que pode causar erros nas bordas do áudio. Por isso, o RMSE (raiz do erro
quadrático médio) e o erro relativo usam os 90% centrais. O erro relativo é
`100 * RMSE / RMS da mensagem original`, sem ajustar o ganho da recuperação.

No áudio, a integração por trapézios e o corte ideal do receptor também
introduzem pequenas diferenças: o pré-filtro Butterworth da mensagem não
elimina completamente as frequências acima de 3 kHz.

Com o `audio.wav` do repositório, o RMSE do tom ficou abaixo de `1,3e-12`.
O áudio apresentou RMSE de aproximadamente `2,76e-3` e erro relativo de
`2,01%` para ambos os valores de β. A diferença vem principalmente das
componentes acima de 3 kHz que o passa-baixas ideal remove: aplicar esse
mesmo corte diretamente à mensagem original já produz RMSE de `2,76e-3`.

O filtro passa-faixa de entrada não é necessário nesta validação sem ruído.
Para medir desempenho com AWGN no tópico 4, a filtragem do canal deve ocorrer
antes do limitador, e a banda usada na SNR deve ser definida explicitamente.

Os resultados novos ficam em `resultados/`:

- `06_demodulacao_tom.png`: mensagem original, recuperada e erro para cada β.
- `07_demodulacao_audio.png`: comparação no mesmo trecho de maior energia
  selecionado no tópico 1.
- `demodulacao.csv`: RMSE e erro relativo para tom e áudio.
- `audio_referencia.wav` e `audio_recuperado_beta_*.wav`: mesmos 90% centrais,
  em PCM de 16 bits, para comparação auditiva com o mesmo ganho. A limitação
  para o intervalo [-1, 1] ocorre apenas ao exportar os áudios recuperados;
  as métricas são calculadas antes dela.

Para verificar o discriminador:

```bash
python3 -m unittest test_topico3.py
```

## Tópico 4 — FM com AWGN

```bash
python3 topico4.py --sem-janelas
```

O estudo usa β = 1 e 5, SNR de entrada após o passa-faixa e cinco
realizações por ponto. As curvas e os CSVs ficam em `resultados/topico4/`.

## Relatório atualizado

O relatório atual está em [`relatorio/main.pdf`](relatorio/main.pdf).
Mantém a capa e o texto em duas colunas, com a descrição e a validação
do discriminador, o estudo de ruído e as instruções de reprodução.

Edite [`relatorio/main.md`](relatorio/main.md) para alterar o conteúdo e
[`relatorio/preambulo.tex`](relatorio/preambulo.tex) para alterar a formatação.
O Markdown usa LaTeX nas equações, tabelas, figuras e capa. Depois execute:

```bash
python3 relatorio/gerar_latex.py
tectonic relatorio/main.tex
```

O primeiro comando gera `relatorio/main.tex` e `relatorio/relatorio-overleaf.zip`.
O segundo compila o PDF e exige Tectonic instalado. No Overleaf, importe o
ZIP, selecione `main.tex` como documento principal e use XeLaTeX. Alterações
diretas em `main.tex` são substituídas quando o gerador é executado novamente.
Confira se o PDF continua com até seis páginas após alterações de conteúdo.

Para reproduzir os controles do recorte de 1 a 2 s e do corte ideal em 3 kHz:

```bash
python3 relatorio/reproduzir_analises.py
```

Esse script usa `audio.wav` e os CSVs em `relatorio/evidencias/`, gera
`relatorio/evidencias/hipoteses.json` e recria figuras auxiliares. Após
mudar a simulação, atualize os CSVs de evidências antes de executar os
controles; suas verificações correspondem aos parâmetros e ao WAV do relatório.

As pastas `relatorio/complementado/` e `relatorio/versoes_anteriores/`
preservam versões anteriores; não são usadas pelo gerador atual.
Os resultados de música e áudio sintético foram mantidos conforme o
relatório original e dependem dos respectivos arquivos usados pelo grupo,
que não estão incluídos nesta cópia do projeto.
