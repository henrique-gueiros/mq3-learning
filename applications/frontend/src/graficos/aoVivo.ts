/**
 * Opções do ECharts para o gráfico ao vivo: PPM, MQ-135 e umidade em três
 * gráficos empilhados (escalas diferentes não dividem eixo), com o mesmo tempo.
 *
 * Em cada um: a linha da leitura, a linha tracejada da base do ambiente, os trechos
 * em que a estimativa da tela viu sopro (rosa) ou recuperação (âmbar), que não
 * dizem nada sobre álcool, os sopros marcados (contorno tracejado) e, quando o modelo
 * responde, a classe dele sobre o sopro (vermelho sob efeito, verde sem efeito).
 */

import type { Base, EstadoSopro } from '../aovivo/detector'
import type { ClasseNoGrafico } from '../aovivo/destaque'
import type { Trecho } from '../aovivo/estado'
import type { Janela } from '../aovivo/janelas'
import type { Leitura } from '../aovivo/mensagens'
import { formatarNumero } from '../dominio/formato'

/** O gráfico mostra os últimos 3 min; a tela guarda 30 min, que se veem arrastando. */
export const JANELA_GRAFICO_S = 180

/** Fim da janela a até 3 s da última leitura: o gráfico volta a seguir o ao vivo. */
const FOLGA_AO_VIVO_S = 3

/** O usuário deixou o fim da janela (em s) junto da última leitura? */
export function segueAoVivo(fim_s: number, ultimo_s: number): boolean {
  return fim_s >= ultimo_s - FOLGA_AO_VIVO_S
}

export interface CoresGrafico {
  tinta: string
  corpo: string
  mudo: string
  linha: string
  cartao: string
  /** Cor da rodada atual (a cor do caso). */
  linhaSerie: string
  sopro: string
  recuperando: string
  /** Classe do modelo sobre o sopro. */
  sobEfeito?: string
  semEfeito?: string
  fonte: string
  fonteMono: string
  /** Meio neutro das escalas divergentes (heatmap). */
  neutro?: string
  /** Uma cor por gráfico ao vivo; sem ela, todos usam `linhaSerie`. */
  medidas?: { ppm: string; mq135: string; umid: string }
}

type Marca = Record<string, unknown>

export interface Serie {
  id?: string
  name?: string
  type: string
  data: unknown[]
  markLine?: { data: { yAxis: number }[]; [k: string]: unknown }
  markArea?: { data: [Marca, Marca][]; [k: string]: unknown }
  [k: string]: unknown
}

export interface OpcoesGrafico {
  grid: Marca[]
  xAxis: (Marca & { min: number; max: number })[]
  yAxis: Marca[]
  series: Serie[]
  dataZoom: (Marca & { startValue: number; endValue: number })[]
  [k: string]: unknown
}

interface Medida {
  nome: string
  chave: 'ppm' | 'mq135' | 'umid'
  casas: number
  unidade: string
  valor: (l: Leitura) => number | null
  base: (b: Base) => number | null
}

const MEDIDAS: Medida[] = [
  { nome: 'PPM', chave: 'ppm', casas: 2, unidade: '', valor: (l) => l.ppm, base: (b) => b.ppm },
  { nome: 'MQ-135', chave: 'mq135', casas: 0, unidade: '', valor: (l) => l.mq135_raw, base: (b) => b.mq135 },
  { nome: 'Umidade', chave: 'umid', casas: 1, unidade: '%', valor: (l) => l.humidity_pct, base: (b) => b.umid },
]

const segundos = (ms: number) => Math.round(ms / 100) / 10

/** mm:ss do tempo da sessão. */
export function rotuloTempo(s: number): string {
  const total = Math.max(0, Math.round(s))
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`
}

function comAlfa(hex: string, alfa: number): string {
  const n = parseInt(hex.slice(1), 16)
  return `rgba(${n >> 16}, ${(n >> 8) & 255}, ${n & 255}, ${alfa})`
}

const ALFA_ESTADO: Partial<Record<EstadoSopro, number>> = { sopro: 0.16, recuperando: 0.12 }
const ALFA_CLASSE = 0.22

/** Monta as opções do ECharts do gráfico ao vivo a partir do estado da tela. */
export function opcoesAoVivo({
  leituras,
  base,
  trechos,
  marcadas,
  classes = [],
  cores,
  animar = true,
  visivel = null,
  larguraAoVivo = JANELA_GRAFICO_S,
}: {
  leituras: Leitura[]
  base: Base | null
  trechos: Trecho[]
  marcadas: Janela[]
  /** Classe do modelo por sopro (`classesNoGrafico`). */
  classes?: ClasseNoGrafico[]
  cores: CoresGrafico
  animar?: boolean
  /** Janela [início, fim] em s escolhida arrastando; `null` segue o ao vivo. */
  visivel?: [number, number] | null
  /** Largura em s da janela que segue o ao vivo (o zoom que a pessoa deixou). */
  larguraAoVivo?: number
}): OpcoesGrafico {
  const ultimo = leituras.length ? segundos(leituras[leituras.length - 1].t_ms) : 0
  const primeiro = leituras.length ? segundos(leituras[0].t_ms) : 0
  // o eixo cobre todo o histórico guardado; o zoom escolhe o trecho visível
  const max = Math.max(ultimo, JANELA_GRAFICO_S)
  const min = Math.min(primeiro, max - JANELA_GRAFICO_S)
  // janela escolhida, limitada ao histórico que ainda existe; se saiu toda dele, volta ao ao vivo
  const escolhida = visivel && visivel[1] > min ? ([Math.max(visivel[0], min), visivel[1]] as const) : null
  const [inicioVisivel, fimVisivel] = escolhida ?? [Math.max(min, max - larguraAoVivo), max]
  const zoom = { xAxisIndex: MEDIDAS.map((_, i) => i), startValue: inicioVisivel, endValue: fimVisivel, filterMode: 'none' }

  // três faixas verticais iguais, com espaço para o título de cada uma
  const topo = (i: number) => `${4 + i * 30}%`
  // margem esquerda fixa para os rótulos do eixo y (o containLabel virou opcional no ECharts 6)
  const grid = MEDIDAS.map((_, i) => ({ left: 56, right: 20, top: topo(i), height: '22%' }))

  const xAxis = MEDIDAS.map((_, i) => ({
    type: 'value' as const,
    gridIndex: i,
    min,
    max,
    axisLine: { lineStyle: { color: cores.linha } },
    axisTick: { show: false },
    splitLine: { show: false },
    axisLabel: {
      show: i === MEDIDAS.length - 1,
      hideOverlap: true,
      color: cores.mudo,
      fontFamily: cores.fonteMono,
      fontSize: 11,
      formatter: rotuloTempo,
    },
  }))

  const yAxis = MEDIDAS.map((m, i) => ({
    type: 'value' as const,
    gridIndex: i,
    scale: true,
    name: m.nome + (m.unidade ? ` (${m.unidade})` : ''),
    nameLocation: 'end',
    nameGap: 8,
    nameTextStyle: { color: cores.corpo, fontFamily: cores.fonte, fontSize: 12, align: 'left', padding: [0, 0, 0, -8] },
    splitNumber: 3,
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: {
      color: cores.mudo,
      fontFamily: cores.fonteMono,
      fontSize: 11,
      formatter: (v: number) => formatarNumero(v, m.casas),
    },
    splitLine: { lineStyle: { color: cores.linha } },
  }))

  const faixa = (inicio_ms: number, fim_ms: number, estilo: Marca, rotulo?: Marca): [Marca, Marca] => [
    { xAxis: segundos(inicio_ms), itemStyle: estilo, ...(rotulo ? { label: rotulo } : {}) },
    { xAxis: segundos(fim_ms) },
  ]

  const series: Serie[] = MEDIDAS.flatMap((m, i) => {
    const valorBase = base ? m.base(base) : null
    const linha: Serie = {
      name: m.nome,
      type: 'line',
      xAxisIndex: i,
      yAxisIndex: i,
      showSymbol: false,
      connectNulls: false,
      lineStyle: { width: 2, color: cores.medidas?.[m.chave] ?? cores.linhaSerie },
      itemStyle: { color: cores.medidas?.[m.chave] ?? cores.linhaSerie },
      emphasis: { disabled: true },
      data: leituras.map((l) => [segundos(l.t_ms), m.valor(l)]),
    }
    // sempre presente, mesmo vazio: o ECharts mescla opções e manteria a base antiga
    linha.markLine = {
      silent: true,
      symbol: 'none',
      lineStyle: { color: cores.mudo, type: [4, 4], width: 1 },
      label: { show: false },
      data: valorBase === null ? [] : [{ yAxis: valorBase }],
    }
    const estados: Serie = {
      id: `estados-${i}`,
      type: 'line',
      xAxisIndex: i,
      yAxisIndex: i,
      data: [],
      silent: true,
      markArea: {
        silent: true,
        data: trechos
          .filter((t) => ALFA_ESTADO[t.estado])
          .map((t) => faixa(t.inicio_ms, t.fim_ms, { color: comAlfa(t.estado === 'sopro' ? cores.sopro : cores.recuperando, ALFA_ESTADO[t.estado]!) })),
      },
    }
    const marcadasSerie: Serie = {
      id: `marcadas-${i}`,
      type: 'line',
      xAxisIndex: i,
      yAxisIndex: i,
      data: [],
      silent: true,
      markArea: {
        silent: true,
        data: marcadas.map((j) =>
          faixa(j.inicio_ms, j.fim_ms, { color: 'transparent', borderColor: cores.corpo, borderWidth: 1, borderType: [3, 3] }),
        ),
      },
    }
    const classesSerie: Serie = {
      id: `classes-${i}`,
      type: 'line',
      xAxisIndex: i,
      yAxisIndex: i,
      data: [],
      silent: true,
      markArea: {
        silent: true,
        data: classes.map((c) => {
          const cor = (c.classe === 'sob_efeito' ? cores.sobEfeito : cores.semEfeito) ?? cores.corpo
          return faixa(c.inicio_ms, c.fim_ms, {
            color: comAlfa(cor, ALFA_CLASSE),
            borderColor: cor,
            borderWidth: 1,
          }, i === 0 ? {
            show: true,
            position: 'insideTop',
            color: cores.tinta,
            fontFamily: cores.fonte,
            fontSize: 11,
            formatter: c.classe === 'sob_efeito' ? 'sob efeito' : 'sem efeito',
          } : undefined)
        }),
      },
    }
    return [linha, estados, marcadasSerie, classesSerie]
  })

  return {
    animation: animar,
    animationDurationUpdate: animar ? 300 : 0,
    animationEasingUpdate: 'linear',
    textStyle: { fontFamily: cores.fonte },
    grid,
    xAxis,
    yAxis,
    dataZoom: [
      // arrastar e a roda do mouse (ou pinça no celular) movem e aproximam o tempo
      { type: 'inside', ...zoom },
      {
        type: 'slider',
        ...zoom,
        bottom: 4,
        height: 20,
        borderColor: cores.linha,
        fillerColor: comAlfa(cores.tinta, 0.14),
        handleStyle: { color: cores.tinta, borderColor: cores.tinta },
        moveHandleStyle: { color: cores.mudo },
        dataBackground: { lineStyle: { color: cores.mudo, opacity: 0.6 }, areaStyle: { color: 'transparent' } },
        textStyle: { color: cores.mudo, fontFamily: cores.fonteMono, fontSize: 11 },
        labelFormatter: rotuloTempo,
      },
    ],
    axisPointer: { link: [{ xAxisIndex: 'all' }], lineStyle: { color: cores.corpo, width: 1 } },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'line', snap: true },
      backgroundColor: cores.cartao,
      borderColor: cores.linha,
      textStyle: { color: cores.tinta, fontSize: 12, fontFamily: cores.fonte },
      formatter: (itens: { seriesName?: string; value: [number, number | null] }[]) => {
        const linhas = itens.filter((p) => p.seriesName)
        if (!linhas.length) return ''
        const corpo = linhas
          .map((p) => {
            const m = MEDIDAS.find((x) => x.nome === p.seriesName)!
            return `${p.seriesName}: <b style="font-family:${cores.fonteMono}">${formatarNumero(p.value[1], m.casas)}${m.unidade}</b>`
          })
          .join('<br/>')
        return `<span style="color:${cores.mudo}">${rotuloTempo(linhas[0].value[0])}</span><br/>${corpo}`
      },
    },
    series,
  }
}
