# trabalho-comunicacoes1

Simulação do trabalho T3 de Comunicações I: modulação FM, espectro de Bessel,
largura de banda e demodulação por discriminador.

## Como executar

Dependências: Python 3, NumPy, SciPy e Matplotlib.

```bash
python3 -m pip install numpy scipy matplotlib
python3 apresentacao.py
```

## Apresentação interativa

Execute somente `apresentacao.py`. Ele importa os arquivos do projeto e abre
um menu no terminal, sem precisar editar o código:

1. Mensagem, portadora, sinal FM, frequência instantânea e FFT comparada com Bessel.
2. Banda de 99% da potência e regra de Carson em função de β.
3. Etapas do discriminador, envelope, mensagem recuperada e erro.
4. AWGN, curvas de SNR para dois β, previsão teórica e região de limiar.
5. Configuração das frequências, bandas, β, durações, áudio e SNR inicial.
0. Encerrar a apresentação.

Nos tópicos 1, 2 e 3, escolha tom ou áudio. No tópico 4, a comparação teórica
usa o tom puro. Pressione Enter nos campos para manter o valor atual;
os números aceitam ponto ou vírgula decimal. Os dois β do ruído são configurados
separadamente. A duração padrão é 1 s para o tom e até 5 s para o áudio.

Cada janela possui um controle deslizante: β nos primeiros três tópicos e
SNR de entrada no quarto. Feche a janela para retornar ao menu. O Matplotlib
também permite ampliar os gráficos, mover a visualização e salvar a figura
pela barra de ferramentas. As frequências e a duração efetiva aparecem na janela.

O tom recebe uma janela com números inteiros de ciclos para preservar a
comparação com Bessel. Por exemplo, 1000,5 Hz usa 2 s, mesmo que a duração
mínima solicitada seja 1 s. Combinações que exigem mais de dois milhões de
amostras são rejeitadas com uma mensagem; os parâmetros podem ser corrigidos
no menu. A validação também reserva as bandas de Carson e as raias usadas
na comparação, evitando aliasing relevante e acesso fora da FFT. Esse ajuste
pertence à apresentação; a execução em lote original conserva sua janela de 1 s.

Ao fechar cada janela, a imagem e a tabela correspondente são salvas em
`resultados/apresentacao/`, com o estado final do controle. Os CSVs incluem
as frequências, banda, duração e mensagem utilizadas. No tópico 2, a tabela
contém a varredura de β; no tópico 4, contém as duas curvas de SNR. O tópico 3
também exporta referência e recuperação em WAV, com o mesmo ganho e os mesmos
90% centrais. Uma nova execução do mesmo tópico e mensagem substitui esses arquivos.

Para gerar os mesmos resultados pelo menu sem abrir janelas:

```bash
python3 apresentacao.py --sem-janelas
```

A interface gráfica requer um backend do Matplotlib, como Tk, Qt ou GTK,
e uma sessão gráfica ativa. A apresentação tenta usar os backends disponíveis.
Ela não instala pacotes automaticamente.

## Experimento do tópico 4

O experimento completo está acessível pela opção 4 da apresentação. As funções
de canal e medição ficam em `topico4.py`; importar esse módulo não abre figuras.
Executar `python3 topico4.py` continua exibindo a validação preliminar sem ruído.

O canal recebe AWGN real com PSD bilateral N0/2 e aplica um passa-faixa ideal
por FFT de largura `BT = 2 * fm * (beta + 1)`. O eixo de entrada é a razão
`C / (N0 * BT)`, medida após esse filtro. A variância do ruído antes do filtro
é `C * fs / (2 * BT * SNR_linear)`, incluindo a conversão entre a banda
digital inteira e a banda do receptor.

O receptor reutiliza o discriminador do tópico 3 e seu passa-baixas ideal em
`fm`. A saída é medida comparando a recuperação ruidosa com a referência
recuperada sem ruído pela mesma cadeia. São descartados 5% de cada borda;
nenhuma saída recebe normalização individual. A referência sem ruído pode
conter pequena distorção do filtro de canal; essa medida quantifica o ruído
adicional em relação a ela.

Acima do limiar, para o tom unitário, a previsão é
`SNR_saida = 3 * beta**2 * (beta + 1) * SNR_entrada`, em escala linear.
Para β = 1 e β = 5, os ganhos são 7,78 e 26,53 dB, respectivamente.
Essa convenção difere de usar a razão `gamma = C / (N0 * fm)`: nesse caso,
o ganho seria `1.5 * beta**2`. As bandas e fórmulas não devem ser misturadas.
Veja a [análise de ruído em FM de Darren Ward](https://courses.physics.illinois.edu/ece458/comms2.pdf#page=29).

A curva usa entradas nominais de 0 a 30 dB, espaçadas de 2 dB, e a média das
potências de três realizações, com semente 2026. O eixo mostra a entrada
efetivamente medida. As faixas coloridas delimitam a última divergência de
mais de 3 dB em relação à teoria e o próximo ponto: é um critério operacional
para estimar a transição, não um limiar exato universal. Se a faixa simulada
não permitir essa identificação, o programa não desenha um limiar artificial.
As linhas tracejadas prolongam a teoria de sinal forte inclusive na região
onde ela deixa de valer.

O controle de SNR mostra uma realização reproduzível em cada posição. Essa
amostra temporal pode diferir da média de três realizações da curva. O CSV
registra também a semente, repetições e intervalo de limiar estimado.

## Execução em lote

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
O experimento com AWGN da apresentação aplica essa filtragem antes do
limitador e define explicitamente a banda usada na SNR.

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

Para conferir também a apresentação, os controles e o experimento com ruído:

```bash
python3 -m unittest -v test_topico3.py test_apresentacao.py
```
