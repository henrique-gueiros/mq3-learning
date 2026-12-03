/**
 * Todas as rodadas juntas: uma linha por rodada, colorida pelo caso, em três grades
 * empilhadas (Umidade, MQ-135, PPM). O tempo é contado desde a primeira leitura de
 * cada rodada. O PPM é só exibido (regra do AGENTS.md: não decide nada).
 * Portado do antigo painel do Grafana (removido em 24/11/2026).
 */

import type { SerieSobreposta } from '../api/consultas'
import { corDoCaso, nomeDoCaso, ordenarCasos } from '../dominio/casos'
import { formatarNumero } from '../dominio/formato'
import type { Serie } from './aoVivo'
import { animacao, comAlfa, dica, gradesEmpilhadas, legenda, rotuloSegundos, type EntradaGrafico, type Marca } from './comum'

/** Posição de cada medida em `PontoSobreposto` e casas decimais na dica. */
const MEDIDAS = [
  { rotulo: 'Umidade (%)', indice: 1, casas: 1 },
  { rotulo: 'MQ-135', indice: 2, casas: 0 },
  { rotulo: 'PPM', indice: 3, casas: 2 },
] as const

/** Mínimo da janela inicial: os sopros cabem nos primeiros 5 min. */
export const ZOOM_MINIMO_S = 300

/**
 * Fim do zoom inicial, em segundos: o fim da rodada mais longa que não é ambiente,
 * arredondado para cima ao minuto, nunca abaixo de 5 min. Uma rodada de ambiente de
 * horas não manda na janela (continua no gráfico; a barra mostra o resto). Sem
 * rodada fora do ambiente, usa todas.
 */
export function fimDoZoom(dados: SerieSobreposta[]): number {
  const fora = dados.filter((r) => r.caso !== 'clean')
  const base = fora.length ? fora : dados
  const fim = base.reduce((maior, r) => Math.max(maior, ...r.pontos.map((p) => p[0])), 0)
  return Math.max(ZOOM_MINIMO_S, Math.ceil(fim / 60) * 60)
}

const LINHAS_NA_DICA = 8

/** Largura do balde de tempo do resumo: com 5 s a mediana não fica serrilhada pelo ruído do sensor. */
export const BALDE_S = 5

export interface PontoResumo {
  t: number
  mediana: number
  q1: number
  q3: number
  /** Quantas rodadas têm leitura neste balde. */
  n: number
}

export interface ResumoCaso {
  caso: string
  rodadas: number
  /** Um vetor por medida, na ordem de MEDIDAS. */
  medidas: PontoResumo[][]
}

/** Quantil com interpolação linear (o mesmo método do pandas). */
function quantil(ordenados: number[], q: number): number {
  const pos = (ordenados.length - 1) * q
  const i = Math.floor(pos)
  const resto = pos - i
  return i + 1 < ordenados.length ? ordenados[i] + resto * (ordenados[i + 1] - ordenados[i]) : ordenados[i]
}

/**
 * Resume as rodadas de cada caso: em cada balde de `BALDE_S` s, cada rodada entra
 * com a média das suas leituras no balde; o resumo é a mediana e os quartis entre
 * as rodadas. Assim uma rodada longa ou com muitas leituras não pesa mais.
 */
export function resumoPorCaso(dados: SerieSobreposta[]): ResumoCaso[] {
  return ordenarCasos(dados.map((r) => r.caso)).map((caso) => {
    const rodadas = dados.filter((r) => r.caso === caso)
    const medidas = MEDIDAS.map((m) => {
      const porBalde = new Map<number, number[]>()
      for (const r of rodadas) {
        const somas = new Map<number, { soma: number; n: number }>()
        for (const p of r.pontos) {
          const v = p[m.indice]
          if (v == null) continue
          const b = Math.floor(p[0] / BALDE_S) * BALDE_S
          const s = somas.get(b) ?? { soma: 0, n: 0 }
          somas.set(b, { soma: s.soma + v, n: s.n + 1 })
        }
        for (const [b, s] of somas) porBalde.set(b, [...(porBalde.get(b) ?? []), s.soma / s.n])
      }
      return [...porBalde.entries()]
        .sort((a, b) => a[0] - b[0])
        .map(([t, valores]) => {
          const o = [...valores].sort((a, b) => a - b)
          return { t, mediana: quantil(o, 0.5), q1: quantil(o, 0.25), q3: quantil(o, 0.75), n: o.length }
        })
    })
    return { caso, rodadas: rodadas.length, medidas }
  })
}

export interface OpcoesSobrepostas {
  title: Marca[]
  grid: Marca[]
  legend: Marca & { data: string[] }
  dataZoom: (Marca & { startValue: number; endValue: number; xAxisIndex: number[] })[]
  series: Serie[]
  [k: string]: unknown
}

/** Séries do resumo: faixa entre os quartis (área empilhada) e a mediana por cima. */
function seriesDoResumo(resumo: ResumoCaso[], tema: EntradaGrafico<SerieSobreposta[]>['tema']) {
  const series: Serie[] = []
  const meta: ({ medida: (typeof MEDIDAS)[number]; caso: ResumoCaso; pontos: Map<number, PontoResumo> } | null)[] = []
  MEDIDAS.forEach((m, i) => {
    for (const c of resumo) {
      const cor = corDoCaso(c.caso, tema)
      const pontos = c.medidas[i]
      // a faixa só existe onde há pelo menos duas rodadas
      const base = pontos.map((p) => [p.t, p.n > 1 ? p.q1 : null])
      const altura = pontos.map((p) => [p.t, p.n > 1 ? p.q3 - p.q1 : null])
      const comum = { type: 'line', xAxisIndex: i, yAxisIndex: i, showSymbol: false, silent: true, connectNulls: false, stack: `faixa-${c.caso}-${i}`, lineStyle: { opacity: 0 }, tooltip: { show: false } }
      series.push({ ...comum, id: `faixa-${c.caso}-${i}-base`, data: base } as Serie)
      meta.push(null)
      series.push({ ...comum, id: `faixa-${c.caso}-${i}`, data: altura, areaStyle: { color: comAlfa(cor, 0.16) } } as Serie)
      meta.push(null)
    }
    for (const c of resumo) {
      const cor = corDoCaso(c.caso, tema)
      series.push({
        id: `mediana-${c.caso}-${i}`,
        name: nomeDoCaso(c.caso),
        type: 'line',
        xAxisIndex: i,
        yAxisIndex: i,
        showSymbol: false,
        connectNulls: false,
        lineStyle: { color: cor, width: 2.4 },
        itemStyle: { color: cor },
        // com uma rodada só no ponto, a "mediana" seria aquela rodada: não desenha
        data: c.medidas[i].map((p) => [p.t, p.n >= Math.min(2, c.rodadas) ? p.mediana : null]),
      })
      meta.push({ medida: m, caso: c, pontos: new Map(c.medidas[i].map((p) => [p.t, p])) })
    }
  })
  return { series, meta }
}

/**
 * Opções da seção "Todas as rodadas juntas". Com `resumo`, uma linha por caso
 * (mediana entre as rodadas) e a faixa do 1º ao 3º quartil; sem, uma linha por rodada.
 */
export function opcoesSobrepostas({
  dados, cores, tema, animar = true, resumo = false,
}: EntradaGrafico<SerieSobreposta[]> & { resumo?: boolean }): OpcoesSobrepostas {
  const grades = gradesEmpilhadas(cores, MEDIDAS.map((m) => m.rotulo), { topo: 8, fundo: 6 })
  const todas = MEDIDAS.map((_, i) => i)
  const doResumo = resumo ? seriesDoResumo(resumoPorCaso(dados), tema) : null

  const series: Serie[] = doResumo ? doResumo.series : MEDIDAS.flatMap((m, i) =>
    dados.map((r) => ({
      id: `${r.rodada}-${i}`,
      name: nomeDoCaso(r.caso),
      type: 'line',
      xAxisIndex: i,
      yAxisIndex: i,
      showSymbol: false,
      sampling: 'lttb',
      connectNulls: false,
      lineStyle: { color: corDoCaso(r.caso, tema), width: 1.4, opacity: 0.75 },
      itemStyle: { color: corDoCaso(r.caso, tema) },
      emphasis: { focus: 'series', lineStyle: { width: 2.4, opacity: 1 } },
      data: r.pontos.map((p) => [p[0], p[m.indice]]),
    })),
  )

  // o resumo compara os casos no começo da rodada, onde todos têm leitura
  const zoom = { xAxisIndex: todas, startValue: 0, endValue: resumo ? ZOOM_MINIMO_S : fimDoZoom(dados), filterMode: 'none' }

  return {
    ...animacao(animar),
    textStyle: { fontFamily: cores.fonte },
    ...grades,
    legend: legenda(cores, { left: 'auto', right: 0, data: ordenarCasos(dados.map((r) => r.caso)).map(nomeDoCaso) }),
    dataZoom: [
      { type: 'inside', ...zoom },
      {
        type: 'slider',
        ...zoom,
        bottom: 4,
        height: 22,
        borderColor: cores.linha,
        fillerColor: comAlfa(cores.tinta, 0.14),
        handleStyle: { color: cores.tinta, borderColor: cores.tinta },
        moveHandleStyle: { color: cores.mudo },
        dataBackground: { lineStyle: { color: cores.mudo, opacity: 0.6 }, areaStyle: { color: 'transparent' } },
        textStyle: { color: cores.mudo, fontFamily: cores.fonteMono, fontSize: 11 },
        labelFormatter: (v: number) => rotuloSegundos(v),
      },
    ],
    axisPointer: { link: [{ xAxisIndex: 'all' }], lineStyle: { color: cores.corpo, width: 1 } },
    tooltip: dica(cores, {
      trigger: 'axis',
      formatter: (itens: { seriesName: string; seriesIndex: number; color: string; value: [number, number | null] }[]) => {
        if (!itens.length) return ''
        if (doResumo) {
          const linhas = itens.flatMap((p) => {
            const info = doResumo.meta[p.seriesIndex]
            const ponto = info?.pontos.get(p.value[0])
            if (!info || !ponto || ponto.n < Math.min(2, info.caso.rodadas)) return []
            const c = info.medida.casas
            const faixa = ponto.n > 1 ? ` (${formatarNumero(ponto.q1, c)}–${formatarNumero(ponto.q3, c)})` : ''
            const n = `${ponto.n} ${ponto.n === 1 ? 'rodada' : 'rodadas'}`
            return [`<span style="color:${p.color}">●</span> ${info.medida.rotulo} · ${p.seriesName}: ${formatarNumero(ponto.mediana, c)}${faixa} · ${n}`]
          })
          return [`<span style="color:${cores.mudo}">${rotuloSegundos(itens[0].value[0])}</span>`, ...linhas].join('<br/>')
        }
        // as séries vêm em blocos de uma grade (medida) por vez, na ordem de MEDIDAS
        const medida = (seriesIndex: number) => MEDIDAS[Math.floor(seriesIndex / Math.max(1, dados.length))] ?? MEDIDAS[0]
        const visiveis = itens.filter((p) => p.value[1] != null)
        const linhas = visiveis.slice(0, LINHAS_NA_DICA).map((p) => {
          const m = medida(p.seriesIndex)
          return `<span style="color:${p.color}">●</span> ${m.rotulo} · ${p.seriesName}: ${formatarNumero(p.value[1], m.casas)}`
        })
        const resto = visiveis.length - linhas.length
        return [`<span style="color:${cores.mudo}">${rotuloSegundos(itens[0].value[0])}</span>`, ...linhas, ...(resto > 0 ? [`+${resto} rodadas`] : [])].join('<br/>')
      },
    }),
    series,
  }
}
