'use strict';
const el = (id) => document.getElementById(id);
const topicos = ['Modulação', 'Largura de banda', 'Demodulação', 'Ruído e SNR'];
const slides = [
  [
    0,
    'Tom e raias de Bessel',
    '01_tom_bessel',
    'Compare a amplitude de cada raia da FFT com |Jₙ(β)|. A distância entre duas raias consecutivas é a frequência do tom.',
    'bessel.csv',
  ],
  [
    0,
    'O áudio de entrada',
    '05_audio_original',
    'A faixa destacada localiza os 100 ms de maior energia no áudio filtrado. O mesmo trecho aparece nas comparações seguintes.',
  ],
  [
    0,
    'Frequência instantânea do áudio',
    '03_audio_fm',
    'Compare o desvio em torno da portadora com a distribuição da potência no espectro.',
    'largura_banda.csv',
  ],
  [
    1,
    'Regra de Carson para o tom',
    '02_carson_tom',
    'Os degraus mostram quando um novo par de raias passa a fazer parte dos 99% da potência. A previsão de Carson cresce linearmente com β.',
    'largura_banda.csv',
  ],
  [
    1,
    'Banda nominal e efetiva do áudio',
    '04_carson_audio',
    'Compare a banda medida pela FFT com as duas previsões de Carson. O desvio de frequência usa a banda nominal em ambas.',
    'largura_banda.csv',
  ],
  [
    2,
    'Recuperação do tom',
    '06_demodulacao_tom',
    'O discriminador limita a amplitude, deriva o sinal e detecta a envoltória. Compare a mensagem recuperada com a original e observe a escala do erro.',
    'demodulacao.csv',
  ],
  [
    2,
    'Recuperação do áudio',
    '07_demodulacao_audio',
    'Ouça a referência e as recuperações com o mesmo ganho. O RMSE e o erro relativo usam os 90% centrais da mensagem.',
    'demodulacao.csv',
  ],
  [
    3,
    'Validação sem ruído',
    '06_fm_validacao',
    'Acompanhe as três linhas de cada coluna: mensagem, portadora modulada e mensagem recuperada.',
  ],
  [
    3,
    'Ruído na banda do receptor',
    '07_fm_awgn',
    'O receptor filtra o sinal e o ruído na banda de Carson. A SNR indicada no gráfico é a razão de potências medida após o filtro.',
  ],
  [
    3,
    'Erro de demodulação com AWGN',
    '08_fm_demodulacao_ruido',
    'Compare os dois índices de modulação para a mesma SNR de entrada. A linha inferior mostra o erro na mesma escala.',
  ],
  [
    3,
    'Ganho de FM e efeito limiar',
    '09_fm_curvas_snr',
    'A varredura percorre −10 a 35 dB. O limiar é o primeiro de três pontos consecutivos a até 1 dB da previsão ideal.',
  ],
  [
    3,
    'Distorção e teoria corrigida',
    '10_fm_teoria_corrigida',
    'Acima do limiar, a previsão corrigida inclui a distorção medida com o filtro de canal e o receptor sem ruído.',
  ],
];
const rotulos = {
  fs: 'Amostragem (Hz)',
  fc: 'Portadora (Hz)',
  fm: 'Frequência do tom (Hz)',
  banda: 'Banda nominal do áudio (Hz)',
  inicio: 'Início do áudio (s)',
  duracao: 'Duração máxima do áudio (s)',
  tons: 'Valores de β para o tom',
  audio: 'Valores de β para o áudio',
  betas: 'Dois valores de β',
  snr: 'SNR da demonstração (dB)',
  realizacoes: 'Realizações por ponto da curva',
};
const padroes = {};
const ensaios = {};
const limites = {
  fs: [1, 384000],
  fc: [1],
  fm: [1],
  banda: [0.01],
  inicio: [0],
  duracao: [0.1, 5],
  snr: [-10, 35],
  realizacoes: [1, 20],
};
let indice = 0,
  ocupado = false,
  grupoForm,
  wavAtual;
let cronometro;
const grupo = () => (slides[indice][0] === 3 ? 'ruido' : 'sinais');
const criar = (tag, texto) => Object.assign(document.createElement(tag), { textContent: texto });
function link(rotulo, url) {
  const a = criar('a', rotulo);
  a.href = url;
  a.download = url.split('/').pop();
  return a;
}
function mostrar(ind) {
  indice = ind;
  const [topico, titulo, figura, descricao, csv] = slides[ind];
  const g = grupo(),
    ensaio = ensaios[g];
  const base = ensaio?.base || (g === 'ruido' ? '/original/topico4/' : '/original/');
  const p = ensaio?.parametros || padroes[g];
  el('passo').textContent =
    'Tópico ' + (topico + 1) + ' / ' + topicos[topico] + '    ·    ' + (ind + 1) + ' de ' + slides.length;
  el('titulo').textContent = titulo;
  el('descricao').textContent = descricao;
  el('grafico').src = base + figura + '.png';
  el('grafico').alt = titulo + '. ' + descricao;
  el('origem').textContent = ensaio ? 'Ensaio recalculado' : 'Resultados do trabalho';
  el('vista').replaceChildren();
  slides.forEach(([t, nome], i) => {
    if (t === topico) el('vista').add(new Option(nome, i, false, i === ind));
  });
  [...el('topicos').children].forEach((b, i) =>
    b.setAttribute('aria-current', i === topico ? 'step' : 'false'),
  );
  el('anterior').disabled = ind === 0;
  el('proximo').disabled = ind === slides.length - 1;
  const medidas = ['Portadora ' + (p.fc / 1000).toLocaleString('pt-BR') + ' kHz'];
  if (g === 'ruido') {
    medidas.push('β = ' + p.betas.join(' / '));
    if ([8, 9].includes(ind)) medidas.push('SNR de entrada ' + p.snr + ' dB');
    if (ind >= 10) medidas.push(p.realizacoes + ' realizações por ponto');
  } else if ([1, 2, 4, 6].includes(ind)) {
    medidas.push(ensaio?.nome || 'audio.wav', 'Banda nominal ' + p.banda + ' Hz');
    if (ind !== 1) medidas.push('β = ' + p.audio.join(' / '));
  } else medidas.push('Tom ' + p.fm + ' Hz', 'β = ' + p.tons.join(' / '));
  el('medidas').textContent = medidas.join('   ·   ');
  explorar(ind, base, p, ensaio);
  const baixar = el('downloads');
  baixar.replaceChildren(link('Gráfico PNG', base + figura + '.png'));
  if (csv) baixar.append(link('Dados CSV', base + csv));
  if (ind >= 10) {
    const arquivos = ensaio?.arquivos || ['snr_beta_1.csv', 'snr_beta_5.csv'];
    arquivos
      .filter((n) => n.endsWith('.csv'))
      .forEach((n) => baixar.append(link('CSV · β ' + n.slice(9, -4), base + n)));
  }
  if (ensaio) baixar.append(link('Registro do ensaio', base + 'execucao.txt'));
  el('audios').replaceChildren();
  if (ind === 6) {
    const arquivos = ensaio?.arquivos || [
      'audio_referencia.wav',
      'audio_recuperado_beta_0_3.wav',
      'audio_recuperado_beta_5.wav',
    ];
    const nomes = ['audio_referencia.wav', ...arquivos.filter((n) => n.startsWith('audio_recuperado_'))];
    nomes.forEach((n) => {
      const nome = n === nomes[0] ? 'Referência' : 'β = ' + n.slice(22, -4).replace('_', ',');
      const label = criar('label', nome);
      const audio = document.createElement('audio');
      audio.controls = true;
      audio.preload = 'none';
      audio.src = base + n;
      audio.setAttribute('aria-label', nome);
      label.append(audio);
      el('audios').append(label);
    });
  }
}
// Os CSVs dos simuladores contêm apenas números e o tipo de sinal.
async function lerCSV(url, separador = ',') {
  const resp = await fetch(url);
  if (!resp.ok) throw Error('Tabela indisponível.');
  const [cab, ...linhas] = (await resp.text()).trim().split(/\r?\n/);
  const nomes = cab.split(separador);
  return linhas.map((linha) =>
    Object.fromEntries(
      linha.split(separador).map((v, i) => [nomes[i], nomes[i] === 'sinal' ? v : Number(v)]),
    ),
  );
}
const numero = (n) =>
  n !== 0 && Math.abs(n) < 0.001
    ? n.toExponential(2).replace('.', ',')
    : n.toLocaleString('pt-BR', { maximumFractionDigits: 3 });
function regua(area, nome, valores, inicial, atualizar) {
  const label = criar('label', nome),
    saida = criar('output', '');
  const input = document.createElement('input');
  input.type = 'range';
  input.min = 0;
  input.max = valores.length - 1;
  input.value = Math.max(0, valores.indexOf(inicial));
  input.setAttribute('aria-label', nome);
  label.append(saida, input);
  area.append(label);
  input.oninput = () => {
    const valor = valores[input.value];
    saida.textContent = numero(valor);
    input.setAttribute('aria-valuetext', numero(valor));
    atualizar(valor);
  };
  input.oninput();
}
async function explorar(ind, base, p, ensaio) {
  const painel = el('pontos');
  // Cada renderização tem seu próprio elemento: uma leitura atrasada não troca o slide atual.
  const area = document.createElement('div');
  painel.replaceChildren(area);
  painel.hidden = true;
  if (![0, 2, 3, 4, 5, 6, 10, 11].includes(ind)) return;
  const indicadores = document.createElement('dl');
  function medir(pares) {
    indicadores.replaceChildren();
    for (const [nome, valor] of pares) indicadores.append(criar('dt', nome), criar('dd', valor));
  }
  try {
    if (ind >= 10) {
      const nomes = ensaio?.arquivos.filter((n) => n.endsWith('.csv')) || [
        'snr_beta_1.csv',
        'snr_beta_5.csv',
      ];
      const curvas = await Promise.all(nomes.map((n) => lerCSV(base + n, ';')));
      area.append(criar('h2', 'Explore a curva de SNR'));
      const entradas = curvas[0].map((r) => r.SNR_entrada_dB);
      regua(area, 'Entrada (dB)', entradas, Math.round(p.snr), (v) => {
        const i = entradas.indexOf(v);
        medir(
          curvas.map((curva, j) => [
            'Saída para β = ' + nomes[j].slice(9, -4),
            numero(curva[i].SNR_experimental_dB) + ' dB',
          ]),
        );
      });
    } else {
      const dados = await lerCSV(base + slides[ind][4]);
      if (ind === 0) {
        area.append(criar('h2', 'Amplitude de cada raia'));
        const ordens = document.createElement('div');
        regua(area, 'Índice β', p.tons, 5, (b) => {
          ordens.replaceChildren();
          const linhas = dados.filter((r) => r.beta === b);
          regua(
            ordens,
            'Ordem da raia',
            linhas.map((r) => r.ordem),
            0,
            (n) => {
              const r = linhas.find((r) => r.ordem === n);
              medir([
                ['Frequência', numero(r.frequencia_Hz / 1000) + ' kHz'],
                ['Amplitude FFT', numero(r.amplitude_fft)],
                ['Bessel |Jₙ(β)|', numero(r.amplitude_teorica)],
              ]);
            },
          );
        });
        area.append(ordens);
      } else {
        const audio = [2, 4, 6].includes(ind);
        const linhas = dados.filter((r) => r.sinal === (audio ? 'audio' : 'tom'));
        const banda = ind < 5;
        area.append(criar('h2', banda ? 'Explore a largura de banda' : 'Erro de reconstrução'));
        regua(
          area,
          'Índice β',
          linhas.map((r) => r.beta),
          5,
          (b) => {
            const r = linhas.find((r) => r.beta === b);
            medir(
              banda
                ? [
                    ['Banda de 99%', numero(r.B99_Hz / 1000) + ' kHz'],
                    ['Carson nominal', numero(r.Carson_Hz / 1000) + ' kHz'],
                    ...(audio
                      ? [['Carson com banda efetiva', numero(r.Carson_efetiva_Hz / 1000) + ' kHz']]
                      : []),
                  ]
                : [
                    ['RMSE', r.rmse.toExponential(3)],
                    ['Erro relativo', r.erro_relativo_percentual.toPrecision(3) + '%'],
                  ],
            );
          },
        );
      }
    }
    area.append(indicadores);
    if (area.isConnected) painel.hidden = false;
  } catch {
    // A figura e os downloads continuam acessíveis se a leitura do CSV falhar.
  }
}
function abrirParametros() {
  grupoForm = grupo();
  const atual = ensaios[grupoForm],
    p = atual?.parametros || padroes[grupoForm];
  el('erro').textContent = '';
  el('escopo').textContent =
    grupoForm === 'ruido'
      ? 'Recalcula os cinco gráficos do tópico 4. A SNR escolhida vale para a demonstração temporal. A varredura mantém −10 a 35 dB.'
      : 'Recalcula os tópicos 1 a 3 com o mesmo tom e áudio. Nas listas de β, separe valores com espaço ou ponto e vírgula.';
  const area = el('campos');
  area.replaceChildren();
  for (const [chave, valor] of Object.entries(p)) {
    const label = criar('label', rotulos[chave]),
      input = document.createElement('input');
    input.name = chave;
    input.required = true;
    if (Array.isArray(valor)) input.value = valor.join('    ');
    else {
      input.type = 'number';
      input.step = ['fs', 'fc', 'fm', 'realizacoes'].includes(chave) ? '1' : 'any';
      input.min = limites[chave][0];
      if (limites[chave][1] !== undefined) input.max = limites[chave][1];
      input.value = valor;
    }
    label.append(input);
    area.append(label);
  }
  if (grupoForm === 'sinais') {
    const label = criar('label', 'Arquivo WAV · atual: ' + (atual?.nome || 'audio.wav'));
    label.className = 'largo';
    const file = document.createElement('input');
    file.type = 'file';
    file.name = 'arquivo';
    file.accept = '.wav,audio/wav';
    label.append(file);
    area.append(label);
  }
  el('parametros').showModal();
}
function aguardar(mensagem) {
  ocupado = true;
  for (const id of ['ajustar', 'rodar-testes', 'sair']) el(id).disabled = true;
  clearTimeout(cronometro);
  el('status').hidden = false;
  el('status').textContent = mensagem;
}
function terminar(mensagem) {
  ocupado = false;
  for (const id of ['ajustar', 'rodar-testes', 'sair']) el(id).disabled = false;
  el('status').textContent = mensagem;
  cronometro = setTimeout(() => {
    el('status').hidden = true;
  }, 5000);
}
async function enviar(rota, pedido) {
  const resp = await fetch(rota, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(pedido),
  });
  const dados = await resp.json();
  if (!resp.ok) throw Error(dados.erro || 'Falha ao executar o ensaio.');
  return dados;
}
function codificar(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(Error('Não foi possível ler o WAV.'));
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.readAsDataURL(file);
  });
}
el('formulario').onsubmit = async (e) => {
  e.preventDefault();
  if (ocupado) return;
  const g = grupoForm,
    form = e.target.elements,
    p = {};
  for (const [chave, valor] of Object.entries(padroes[g])) {
    p[chave] = Array.isArray(valor)
      ? form[chave].value
          .trim()
          .split(/[;\s]+/)
          .map((n) => Number(n.replace(',', '.')))
      : form[chave].valueAsNumber;
  }
  const arquivo = form.arquivo?.files[0] || wavAtual;
  if (g === 'sinais' && arquivo?.size > 16 * 1024 * 1024) {
    el('erro').textContent = 'Selecione um WAV de até 16 MiB.';
    return;
  }
  const pedido = { grupo: g, parametros: p };
  aguardar(
    'Simulando ' +
      (g === 'ruido' ? 'o tópico 4' : 'os tópicos 1 a 3') +
      '… Você pode continuar navegando.',
  );
  el('parametros').close();
  try {
    if (g === 'sinais' && arquivo) {
      pedido.nome = arquivo.name;
      pedido.wav = await codificar(arquivo);
    }
    const resultado = await enviar('/simular', pedido);
    ensaios[g] = resultado;
    if (g === 'sinais') {
      wavAtual = arquivo;
      resultado.nome = arquivo?.name || 'audio.wav';
    }
    mostrar(indice);
    terminar('Simulação concluída. Os gráficos e arquivos do ensaio estão disponíveis.');
  } catch (erro) {
    terminar('Falha na simulação.');
    // Reabra o formulário com os valores digitados para permitir a correção.
    el('erro').textContent = erro.message;
    document.querySelector('dialog[open]')?.close();
    el('parametros').showModal();
  }
};
el('restaurar').onclick = () => {
  delete ensaios[grupoForm];
  if (grupoForm === 'sinais') wavAtual = undefined;
  el('parametros').close();
  mostrar(indice);
};
el('rodar-testes').onclick = async () => {
  if (ocupado) return;
  aguardar('Executando verificações com os parâmetros do relatório…');
  el('registro').textContent = 'Executando testes e controles…';
  try {
    const dados = await enviar('/simular', { grupo: 'verificar' });
    el('registro').textContent = dados.registro;
    el('registro').append(
      document.createElement('br'),
      link('Baixar medições dos controles', dados.base + 'evidencias/hipoteses.json'),
    );
    terminar('Verificações concluídas.');
  } catch (erro) {
    el('registro').textContent = erro.message;
    terminar('Falha nas verificações.');
  }
};
el('anterior').onclick = () => mostrar(indice - 1);
el('proximo').onclick = () => mostrar(indice + 1);
el('vista').onchange = (e) => mostrar(Number(e.target.value));
el('ajustar').onclick = abrirParametros;
el('verificar').onclick = () => el('testes').showModal();
el('tela').onclick = () =>
  document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
document.onfullscreenchange = () => {
  el('tela').textContent = document.fullscreenElement ? 'Sair da tela cheia' : 'Tela cheia';
};
el('ampliar').onclick = () => {
  el('detalhe').src = el('grafico').src;
  el('detalhe').alt = el('grafico').alt;
  el('zoom-titulo').textContent = slides[indice][1];
  el('zoom').showModal();
};
document
  .querySelectorAll('[data-fechar]')
  .forEach((b) => (b.onclick = () => b.closest('dialog').close()));
document.onkeydown = (e) => {
  if (
    document.querySelector('dialog[open]') ||
    e.target.matches('input,select,textarea') ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey
  )
    return;
  if (e.key === 'ArrowRight' && indice < slides.length - 1) {
    e.preventDefault();
    mostrar(indice + 1);
  }
  if (e.key === 'ArrowLeft' && indice > 0) {
    e.preventDefault();
    mostrar(indice - 1);
  }
};
el('sair').onclick = async () => {
  await enviar('/encerrar', {});
  document.body.replaceChildren(criar('main', 'Apresentação encerrada. Você pode fechar esta aba.'));
};
async function iniciar() {
  Object.assign(padroes, await (await fetch('/padroes')).json());
  topicos.forEach((titulo, i) => {
    const b = criar('button', i + 1 + ' · ' + titulo);
    b.onclick = () => mostrar(slides.findIndex((s) => s[0] === i));
    el('topicos').append(b);
  });
  mostrar(0);
}
iniciar().catch(() => {
  el('titulo').textContent = 'Não foi possível carregar a apresentação. Recarregue esta página.';
});
