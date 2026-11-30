<p align="center">
  <img src="assets/readme/capa.svg" width="100%" alt="FM: índice de modulação, largura de banda e ruído — UFRJ · Comunicações I · Trabalho T3">
</p>

<p align="center">
  <img src="relatorio/figuras/ufrj-logo.png" width="90" alt="Minerva, símbolo da Universidade Federal do Rio de Janeiro">
</p>

<h1 align="center">Laboratório FM · Comunicações I</h1>

<p align="center">
  <strong>Universidade Federal do Rio de Janeiro · Trabalho acadêmico T3</strong><br>
  Professor André Noll · Novembro de 2026
</p>

<p align="center">
  <a href="#comece-por-aqui">Executar o programa</a> ·
  <a href="#como-usar-a-interface">Explorar os experimentos</a> ·
  <a href="relatorio/main.pdf">Ler o relatório</a> ·
  <a href="#execução-pelo-terminal">Reproduzir pelo terminal</a>
</p>

---

Como o índice de modulação muda o espectro de um sinal FM? Quanto de banda ele ocupa? Como recuperar a mensagem e o que acontece quando há ruído?

Este repositório reúne o código, os resultados e o relatório do **trabalho T3 da disciplina de Comunicações I da UFRJ**. A interface local permite percorrer os gráficos, ouvir o áudio recuperado e repetir os experimentos com outros parâmetros.

| Tópico | O que explorar |
| :--- | :--- |
| **01 · Modulação** | Comparação entre FFT e funções de Bessel; frequência instantânea do áudio. |
| **02 · Largura de banda** | Banda com 99% da potência e estimativas pela regra de Carson. |
| **03 · Demodulação** | Recuperação do tom e da voz por um discriminador; erro e comparação auditiva. |
| **04 · Ruído e SNR** | FM com ruído branco gaussiano (AWGN), ganho de SNR, efeito limiar e distorção do receptor. |

## Comece por aqui

**Você precisa de:** Python **3.10 ou superior**, um navegador e as bibliotecas **NumPy, SciPy e Matplotlib**. O áudio de exemplo e os resultados do trabalho já estão incluídos.

### 1. Baixe o projeto

No GitHub, use **Code → Download ZIP** e extraia a pasta, ou clone o repositório:

```bash
git clone https://github.com/gabriellefps/trabalho-comunicacoes1.git
cd trabalho-comunicacoes1
```

Abra o terminal na pasta que contém `apresentacao.py`. Os comandos a seguir são para Linux/macOS; a versão para Windows está logo abaixo.

### 2. Prepare o ambiente e instale as bibliotecas

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy scipy matplotlib
```

### 3. Abra o laboratório

```bash
python3 apresentacao.py
```

O navegador padrão abre automaticamente a interface com **12 gráficos distribuídos nos quatro tópicos**. Os resultados incluídos são carregados de imediato; você pode começar a explorar sem executar uma nova simulação.

Mantenha o terminal aberto enquanto usa o programa. Se a aba não abrir, copie o endereço `http://127.0.0.1:...` exibido no terminal e abra-o no navegador.

<details>
<summary><strong>No Windows (PowerShell)</strong></summary>

Depois de baixar o projeto e abrir o terminal na pasta dele, use o Python do ambiente diretamente:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy scipy matplotlib
.\.venv\Scripts\python.exe apresentacao.py
```

Se o comando `py` não estiver disponível, use `python` no primeiro comando.

</details>

## Como usar a interface

1. **Escolha um tópico.** Use a barra superior para entrar em Modulação, Largura de banda, Demodulação ou Ruído e SNR. Dentro dele, escolha uma figura no seletor **Experimento**.
2. **Percorra e amplie.** Os botões **Anterior / Próximo** e as setas **← / →** percorrem os gráficos. Clique na figura para ampliá-la ou use **Tela cheia** para apresentar.
3. **Consulte as medidas.** Quando disponíveis, os controles ao lado do gráfico mostram amplitudes de raias, bandas, erros ou SNR de saída. Eles consultam os dados já calculados e respondem imediatamente.
4. **Ouça a recuperação.** Em **Demodulação → Recuperação do áudio**, compare a referência com os áudios recuperados para cada β usando os reprodutores abaixo da figura.
5. **Faça um novo ensaio.** Clique em **Ajustar parâmetros**, altere os valores e selecione **Simular**. Nos tópicos 1–3, também é possível escolher outro arquivo WAV de até **16 MiB**. Nas listas de β, separe os valores com espaços ou ponto e vírgula, por exemplo: `0,3; 1; 5; 10`.
6. **Guarde ou restaure.** Use os links abaixo da figura para baixar os gráficos e dados. Em **Ajustar parâmetros → Usar resultados do trabalho**, volte à referência original do grupo.
7. **Confira e encerre.** Em **Verificações → Executar verificações**, rode os testes e controles do relatório com o áudio original. Ao terminar, clique em **Encerrar** ou pressione **Ctrl+C** no terminal.

> **Primeiro experimento sugerido:** abra **Modulação → Tom e raias de Bessel** e varie β no painel lateral. Observe como as amplitudes das raias mudam. Depois, em **Ajustar parâmetros**, altere os índices e clique em **Simular** para gerar um novo conjunto de gráficos.

**O que é recalculado?** Uma alteração nos tópicos 1–3 atualiza esse conjunto inteiro, mantendo o mesmo tom e áudio nas comparações. No tópico 4, a simulação atualiza os cinco gráficos de ruído. A SNR escolhida vale para a demonstração temporal; as curvas mantêm a varredura de **−10 a 35 dB**, com **cinco realizações por ponto** no padrão e semente **42**.

**Onde os ensaios ficam?** A interface lê inicialmente `resultados/` e guarda os novos ensaios em uma pasta temporária, sem substituir os resultados do trabalho. Baixe os arquivos desejados **antes de encerrar**, pois a pasta temporária é removida no encerramento.

<details>
<summary><strong>Abrir sem iniciar uma aba automaticamente ou escolher uma porta</strong></summary>

```bash
python3 apresentacao.py --sem-janelas --porta 8000
```

Depois, acesse `http://127.0.0.1:8000`. Se a porta estiver ocupada, escolha outra ou omita `--porta` para usar uma porta livre automaticamente.

</details>

## Execução pelo terminal

Para gerar os arquivos diretamente, execute os scripts na pasta do projeto, com as mesmas bibliotecas instaladas:

| Objetivo | Comando | Destino |
| :--- | :--- | :--- |
| Recalcular modulação, banda e demodulação (tópicos 1–3) | `python3 fm-simulador.py --audio audio.wav --sem-janelas` | `resultados/` |
| Recalcular o estudo de ruído (tópico 4) | `python3 topico4.py --sem-janelas` | `resultados/topico4/` |
| Executar os testes do discriminador e da apresentação | `python3 -m unittest -v test_topico3 test_apresentacao` | Resultado no terminal |

No Windows, substitua `python3` por `.\.venv\Scripts\python.exe` se estiver usando o ambiente acima.

O simulador usa `audio.wav` por padrão. Para experimentar outro áudio, troque o caminho depois de `--audio`, por exemplo `--audio "minha voz.wav"`. Com os parâmetros padrão, o WAV precisa ter pelo menos **0,1 s** de sinal útil e taxa de amostragem **acima de 6 kHz**. O código converte estéreo em mono, reamostra e normaliza a mensagem.

A opção `--sem-janelas` salva os resultados sem abrir as janelas de gráficos. Sem ela, os scripts também exibem as figuras. **A execução direta grava nas pastas de resultados e substitui arquivos de mesmo nome**; para comparar ensaios sem alterar a referência, use a interface.

## Organização do repositório

| Arquivo ou pasta | Função |
| :--- | :--- |
| [`apresentacao.py`](apresentacao.py) e [`apresentacao/`](apresentacao/) | Servidor local e interface no navegador. |
| [`experimentos.py`](experimentos.py) | Executa os ensaios solicitados pela interface usando os simuladores do trabalho. |
| [`fm-simulador.py`](fm-simulador.py) | Simulação dos tópicos 1–3: tom, voz, espectros, bandas e recuperação. |
| [`topico3.py`](topico3.py) | Demodulador discriminador e métricas de erro. |
| [`topico4.py`](topico4.py) | Estudo de ruído, curvas de SNR e efeito limiar. |
| [`audio.wav`](audio.wav) | Mensagem de voz usada como referência pelo grupo. |
| [`resultados/`](resultados/) | Gráficos PNG, tabelas CSV e áudios WAV dos experimentos. |
| [`relatorio/main.pdf`](relatorio/main.pdf) | Relatório atual do trabalho. |

## Detalhes técnicos e relatório

<details>
<summary><strong>Como funciona o discriminador e como ele foi validado</strong></summary>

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

</details>

<details>
<summary><strong>Editar o relatório e reproduzir as análises complementares</strong></summary>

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

</details>

## Equipe

| Integrante | Tópicos da apresentação |
| :--- | :--- |
| Caio Marques de Assis | Ruído e SNR. |
| Gabrielle Fernandes Palhares de Sousa | Espectro e largura de banda. |
| Victor Cruz | Demodulador discriminador. |

<p align="center">
  <strong>UFRJ · Comunicações I · T3</strong><br>
  FM: índice de modulação, largura de banda e ruído
</p>
