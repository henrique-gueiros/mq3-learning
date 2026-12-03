import { describe, expect, it } from 'vitest'
import {
  ANTES_MS, DEPOIS_MS, DURACAO_MS, PLACA_DEMO, SOPROS_DEMO, leiturasDoRoteiro, mensagensEm, pedidoDoSopro, rodadaDemo, soproQueFechaEm,
} from './demo'
import { estadoInicial, reduzir } from './estado'
import trechos from './trechosReais.json'

const [semAlcool, perfume, comAlcool] = SOPROS_DEMO
const roteiro = leiturasDoRoteiro()

describe('roteiro do streaming de teste (trechos reais da coleta)', () => {
  it('repete as leituras do banco sem mudar nenhum valor, na ordem', () => {
    const originais = trechos.flatMap((t) => t.leituras)
    expect(roteiro).toHaveLength(originais.length)
    roteiro.forEach((l, i) => {
      const o = originais[i]
      expect([l.mq3_raw, l.mq135_raw, l.humidity_pct, l.ppm]).toEqual([o.mq3_raw, o.mq135_raw, o.humidity_pct, o.ppm])
    })
  })

  it('o tempo só anda para a frente, com o espaçamento real entre leituras', () => {
    for (let i = 1; i < roteiro.length; i++) expect(roteiro[i].t_ms).toBeGreaterThan(roteiro[i - 1].t_ms)
    const t = trechos[0].leituras
    expect(roteiro[1].t_ms - roteiro[0].t_ms).toBe(Math.round((t[1].t_s - t[0].t_s) * 1000))
  })

  it('os trechos vêm na ordem sem álcool, perfume, com álcool, com os horários do attempts.csv', () => {
    expect(SOPROS_DEMO.map((s) => s.rotulo)).toEqual(['sem_alcool', 'perfume', 'com_alcool'])
    expect(comAlcool.attempt_id).toBe('leituras_14_Alcool3_s14')
    expect(comAlcool.fim_ms - comAlcool.inicio_ms).toBe(Math.round((68.427 - 65.325) * 1000))
  })

  it('o perfume não é sopro: não gera marcação', () => {
    for (let t = perfume.inicio_ms - 1000; t <= perfume.fim_ms + 1000; t += 1000) {
      expect(mensagensEm(t, 'demo-1').every((m) => m.tipo === 'leituras')).toBe(true)
    }
  })

  it('o pedido ao modelo leva a janela do treino em volta do trecho', () => {
    const p = pedidoDoSopro(comAlcool, roteiro, 'demo-1')
    expect(p.blow_start_s).toBe(comAlcool.inicio_ms / 1000)
    expect(p.leituras.every((l) => l.t_ms >= comAlcool.inicio_ms - ANTES_MS && l.t_ms <= comAlcool.fim_ms + DEPOIS_MS)).toBe(true)
    expect(p.leituras.length).toBeGreaterThan(30)
  })

  it('cada trecho fecha a janela do modelo no segundo em que os 30 s terminam', () => {
    const fecha = (s: (typeof SOPROS_DEMO)[number]) => Math.ceil((s.fim_ms + DEPOIS_MS) / 1000) * 1000
    expect(soproQueFechaEm(fecha(semAlcool))).toBe(semAlcool)
    expect(soproQueFechaEm(fecha(perfume))).toBe(perfume)
    expect(soproQueFechaEm(fecha(semAlcool) - 1000)).toBeUndefined()
    expect(DURACAO_MS).toBeGreaterThanOrEqual(fecha(comAlcool))
  })

  it('as mensagens passam pelo mesmo estado da tela, com os sopros marcados', () => {
    let e = reduzir(estadoInicial(), rodadaDemo('demo-1'), 0)
    for (let t = 0; t <= DURACAO_MS; t += 1000) for (const m of mensagensEm(t, 'demo-1')) e = reduzir(e, m, t)
    expect(e.placa).toBe(PLACA_DEMO)
    expect(e.rodada?.origem).toBe('demonstracao')
    expect(e.leituras).toHaveLength(roteiro.length)
    expect(e.eventos.map((x) => x.tipo)).toEqual(['sopro_inicio', 'sopro_fim', 'sopro_inicio', 'sopro_fim'])
  })
})
