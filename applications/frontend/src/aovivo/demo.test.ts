import { describe, expect, it } from 'vitest'
import {
  ANTES_MS, DEPOIS_MS, DURACAO_MS, PLACA_DEMO, SOPROS_DEMO, leituraEm, leiturasDoRoteiro, mensagensEm, pedidoDoSopro, rodadaDemo, soproQueFechaEm,
} from './demo'
import { estadoInicial, reduzir } from './estado'

const [semAlcool, perfume, comAlcool] = SOPROS_DEMO

describe('roteiro da demonstração', () => {
  it('é repetível', () => {
    expect(leituraEm(17_000)).toEqual(leituraEm(17_000))
  })

  it('sopro sem álcool: a umidade sobe bastante, o gás sobe pouco (menos que com álcool)', () => {
    const antes = leituraEm(10_000)
    const pico = leituraEm(semAlcool.fim_ms)
    const picoAlcool = leituraEm(comAlcool.fim_ms)
    expect(pico.humidity_pct - antes.humidity_pct).toBeGreaterThan(15)
    expect(pico.mq3_raw - antes.mq3_raw).toBeGreaterThan(100)
    expect(pico.mq135_raw - antes.mq135_raw).toBeGreaterThan(50)
    expect(pico.mq3_raw).toBeLessThan(picoAlcool.mq3_raw - 800)
    expect(pico.ppm - antes.ppm).toBeLessThan(0.3)
  })

  it('sopro com álcool: umidade, MQ-3 e PPM sobem juntos', () => {
    const antes = leituraEm(comAlcool.inicio_ms - 1000)
    const pico = leituraEm(comAlcool.fim_ms)
    expect(pico.humidity_pct - antes.humidity_pct).toBeGreaterThan(15)
    expect(pico.mq3_raw - antes.mq3_raw).toBeGreaterThan(800)
    expect(pico.ppm - antes.ppm).toBeGreaterThan(1)
  })

  it('perfume no ar: o gás sobe como na bebida, a umidade não', () => {
    const antes = leituraEm(perfume.inicio_ms - 1000)
    const pico = leituraEm(perfume.fim_ms)
    expect(pico.mq3_raw - antes.mq3_raw).toBeGreaterThan(800)
    expect(pico.humidity_pct - antes.humidity_pct).toBeLessThan(3)
  })

  it('o perfume não é sopro: não gera marcação', () => {
    for (let t = perfume.inicio_ms; t <= perfume.fim_ms; t += 1000) {
      expect(mensagensEm(t, 'demo-1').map((m) => m.tipo)).toEqual(['leituras'])
    }
  })

  it('a umidade volta perto da base antes do segundo sopro', () => {
    expect(leituraEm(comAlcool.inicio_ms - 1000).humidity_pct).toBeLessThan(leituraEm(0).humidity_pct + 2)
  })

  it('o pedido ao modelo leva a janela do treino em volta do sopro', () => {
    const p = pedidoDoSopro(comAlcool, leiturasDoRoteiro(), 'demo-1')
    expect(p.blow_start_s).toBe(comAlcool.inicio_ms / 1000)
    expect(p.leituras[0].t_ms).toBe(comAlcool.inicio_ms - ANTES_MS)
    expect(p.leituras.at(-1)!.t_ms).toBe(comAlcool.fim_ms + DEPOIS_MS)
  })

  it('cada sopro fecha a janela do modelo 30 s depois do fim', () => {
    expect(soproQueFechaEm(semAlcool.fim_ms + DEPOIS_MS)).toBe(semAlcool)
    expect(soproQueFechaEm(perfume.fim_ms + DEPOIS_MS)).toBe(perfume)
    expect(soproQueFechaEm(semAlcool.fim_ms)).toBeUndefined()
    expect(DURACAO_MS).toBe(comAlcool.fim_ms + DEPOIS_MS)
  })

  it('as mensagens passam pelo mesmo estado da tela, com os sopros marcados', () => {
    let e = reduzir(estadoInicial(), rodadaDemo('demo-1'), 0)
    for (let t = 0; t <= DURACAO_MS; t += 1000) for (const m of mensagensEm(t, 'demo-1')) e = reduzir(e, m, t)
    expect(e.placa).toBe(PLACA_DEMO)
    expect(e.rodada?.origem).toBe('demonstracao')
    expect(e.leituras).toHaveLength(DURACAO_MS / 1000 + 1)
    expect(e.eventos.map((x) => x.tipo)).toEqual(['sopro_inicio', 'sopro_fim', 'sopro_inicio', 'sopro_fim'])
  })
})
