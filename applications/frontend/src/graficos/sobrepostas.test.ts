import { describe, expect, it } from 'vitest'
import type { SerieSobreposta } from '../api/consultas'
import { corDoCaso } from '../dominio/casos'
import { BALDE_S, fimDoZoom, opcoesSobrepostas, resumoPorCaso } from './sobrepostas'
import { CORES_TESTE as cores } from './testes/cores'

const dados: SerieSobreposta[] = [
  { rodada: 'r1', caso: 'drink', pontos: [[0, 50, 400, 0.4], [1, 55, 420, 0.5]] },
  { rodada: 'r2', caso: 'clean', pontos: [[0, 45, 300, 0.3], [1, null, 310, 0.3]] },
  { rodada: 'r3', caso: 'drink', pontos: [[0, 60, 500, 0.6]] },
]

describe('opcoesSobrepostas', () => {
  it('três grades empilhadas: Umidade, MQ-135 e PPM', () => {
    const o = opcoesSobrepostas({ dados, cores, tema: 'escuro' })
    expect(o.grid).toHaveLength(3)
    expect(o.title.map((t) => t.text)).toEqual(['Umidade (%)', 'MQ-135', 'PPM'])
  })

  it('uma série por rodada em cada grade, com os pontos [tempo, valor]', () => {
    const o = opcoesSobrepostas({ dados, cores, tema: 'escuro' })
    expect(o.series).toHaveLength(9)
    const mq135 = o.series.filter((s) => s.xAxisIndex === 1)
    expect(mq135.map((s) => s.id)).toEqual(['r1-1', 'r2-1', 'r3-1'])
    expect(mq135[0].data).toEqual([[0, 400], [1, 420]])
    expect(o.series.find((s) => s.id === 'r2-0')!.data).toEqual([[0, 45], [1, null]])
  })

  it('linha na cor do caso da rodada e nome do caso (a legenda agrupa por caso)', () => {
    const o = opcoesSobrepostas({ dados, cores, tema: 'claro' })
    const r2 = o.series.find((s) => s.id === 'r2-2')!
    expect(r2.name).toBe('ambiente')
    expect((r2.lineStyle as { color: string }).color).toBe(corDoCaso('clean', 'claro'))
    expect(o.legend.data).toEqual(['ambiente', 'bebida'])
  })

  it('dica com as três grades: cada linha diz a medida e usa as casas dela', () => {
    const o = opcoesSobrepostas({ dados, cores, tema: 'escuro' })
    const formatar = (o.tooltip as { formatter: (itens: unknown[]) => string }).formatter
    const item = (seriesIndex: number, valor: number) => ({ seriesName: 'bebida', seriesIndex, color: '#f00', value: [1, valor] })
    const texto = formatar([item(0, 55), item(3, 420), item(6, 0.5)])
    expect(texto).toContain('Umidade (%) · bebida: 55,0')
    expect(texto).toContain('MQ-135 · bebida: 420')
    expect(texto).toContain('PPM · bebida: 0,50')
  })

  it('a janela inicial ignora a rodada longa de ambiente e arredonda ao minuto, com mínimo de 5 min', () => {
    const longas: SerieSobreposta[] = [
      { rodada: 'amb', caso: 'clean', pontos: [[0, 40, 200, 0.3], [11251, 40, 200, 0.3]] },
      { rodada: 'beb', caso: 'drink', pontos: [[0, 50, 400, 0.4], [368, 80, 600, 1]] },
      { rodada: 'curta', caso: 'perfume', pontos: [[0, 50, 400, 0.4], [138, 50, 400, 0.4]] },
    ]
    expect(fimDoZoom(longas)).toBe(420)
    expect(opcoesSobrepostas({ dados: longas, cores, tema: 'escuro' }).dataZoom[0].endValue).toBe(420)
    expect(fimDoZoom([{ rodada: 'a', caso: 'clean', pontos: [[0, 1, 1, 1], [90, 1, 1, 1]] }])).toBe(300)
    expect(fimDoZoom([{ rodada: 'a', caso: 'clean', pontos: [[0, 1, 1, 1], [400, 1, 1, 1]] }])).toBe(420)
  })

  it('reduz pontos com lttb e começa com o zoom em 0–300 s, ligado nas três grades', () => {
    const o = opcoesSobrepostas({ dados, cores, tema: 'escuro' })
    expect(o.series.every((s) => s.sampling === 'lttb')).toBe(true)
    expect(o.dataZoom).toHaveLength(2)
    for (const z of o.dataZoom) {
      expect(z.startValue).toBe(0)
      expect(z.endValue).toBe(300)
      expect(z.xAxisIndex).toEqual([0, 1, 2])
    }
  })
})

describe('resumo por caso', () => {
  const tres: SerieSobreposta[] = [
    { rodada: 'a', caso: 'drink', pontos: [[0, 50, 400, 0.4], [1, 52, 410, 0.4]] },
    { rodada: 'b', caso: 'drink', pontos: [[0, 60, 500, 0.6]] },
    { rodada: 'c', caso: 'drink', pontos: [[0.5, 70, 600, 0.8]] },
    { rodada: 'd', caso: 'clean', pontos: [[0, 40, 300, 0.3]] },
  ]

  it(`junta as rodadas do caso em baldes de ${BALDE_S} s: mediana, 1º e 3º quartis e quantas rodadas`, () => {
    const r = resumoPorCaso(tres)
    expect(r.map((c) => c.caso)).toEqual(['clean', 'drink'])
    const bebida = r.find((c) => c.caso === 'drink')!
    // umidade no balde 0: rodada a (média de 50 e 52 = 51), b = 60, c = 70
    expect(bebida.medidas[0][0]).toEqual({ t: 0, mediana: 60, q1: 55.5, q3: 65, n: 3 })
    expect(bebida.rodadas).toBe(3)
  })

  it('o resumo desenha uma linha por caso e a faixa entre os quartis, sem uma série por rodada', () => {
    const o = opcoesSobrepostas({ dados: tres, cores, tema: 'escuro', resumo: true })
    const linhas = o.series.filter((s) => s.id?.toString().startsWith('mediana-'))
    expect(linhas).toHaveLength(2 * 3)
    expect(linhas.find((s) => s.id === 'mediana-drink-0')!.lineStyle).toMatchObject({ color: corDoCaso('drink', 'escuro'), width: 2.4 })
    const faixas = o.series.filter((s) => s.id?.toString().startsWith('faixa-'))
    expect(faixas.length).toBeGreaterThan(0)
    expect(o.series.some((s) => s.id === 'a-0')).toBe(false)
    expect(o.legend.data).toEqual(['ambiente', 'bebida'])
  })

  it('a dica do resumo diz a mediana, a faixa e quantas rodadas entram no ponto', () => {
    const o = opcoesSobrepostas({ dados: tres, cores, tema: 'escuro', resumo: true })
    const formatar = (o.tooltip as { formatter: (itens: unknown[]) => string }).formatter
    const serie = o.series.findIndex((s) => s.id === 'mediana-drink-0')
    const texto = formatar([{ seriesName: 'bebida', seriesIndex: serie, color: '#f00', value: [0, 60] }])
    expect(texto).toContain('Umidade (%) · bebida: 60,0')
    expect(texto).toContain('55,5–65,0')
    expect(texto).toContain('3 rodadas')
  })

  it('a linha só aparece onde há pelo menos duas rodadas; um caso de rodada única aparece inteiro', () => {
    const dados: SerieSobreposta[] = [
      { rodada: 'a', caso: 'drink', pontos: [[0, 50, 400, 0.4], [100, 60, 500, 0.5]] },
      { rodada: 'b', caso: 'drink', pontos: [[0, 70, 600, 0.6]] },
      { rodada: 'p', caso: 'perfume', pontos: [[0, 55, 900, 0.7], [100, 56, 950, 0.7]] },
    ]
    const o = opcoesSobrepostas({ dados, cores, tema: 'escuro', resumo: true })
    const valores = (id: string) => (o.series.find((s) => s.id === id)!.data as [number, number | null][]).map((p) => p[1])
    expect(valores('mediana-drink-0')).toEqual([60, null])
    expect(valores('mediana-perfume-0')).toEqual([55, 56])
  })

  it('no resumo a janela inicial é dos primeiros 5 min, mesmo com rodada longa', () => {
    const longas: SerieSobreposta[] = [{ rodada: 'beb', caso: 'drink', pontos: [[0, 50, 400, 0.4], [3600, 80, 600, 1]] }]
    expect(opcoesSobrepostas({ dados: longas, cores, tema: 'escuro', resumo: true }).dataZoom[0].endValue).toBe(300)
  })
})

