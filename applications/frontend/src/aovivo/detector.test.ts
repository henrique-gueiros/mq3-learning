import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { detectar, LIMIARES, novoDetector, passo, type Amostra } from './detector'

// Séries montadas à mão, uma leitura por segundo; não representam o sensor real.
const serie = (n: number, f: (i: number) => Partial<Amostra>, inicio = 0): Amostra[] =>
  Array.from({ length: n }, (_, i) => ({ t_ms: (inicio + i) * 1000, umid: 45, mq135: 250, mq3: 650, ppm: 0.4, ...f(i) }))

const ruido = (i: number) => ((i * 7919) % 5) - 2 // -2..2, repetível

const estados = (amostras: Amostra[]) => detectar(amostras).map((d) => d.estado)

/** Quantas vezes o detector entrou em "sopro". */
const sopros = (amostras: Amostra[]) => {
  const r = estados(amostras)
  return r.filter((e, i) => e === 'sopro' && r[i - 1] !== 'sopro').length
}

describe('detector de sopro', () => {
  it('ambiente estável vira "ambiente" depois de calibrar e nunca dispara', () => {
    const r = detectar(serie(120, (i) => ({ mq135: 250 + ruido(i), umid: 45 + (i % 2) })))
    expect(r[0].estado).toBe('calibrando')
    expect(r.at(-1)!.estado).toBe('ambiente')
    expect(r.some((d) => d.estado === 'sopro')).toBe(false)
    expect(r.at(-1)!.base).toMatchObject({ umid: 45, mq135: expect.closeTo(250, -1) })
  })

  it('deriva lenta do carro não dispara', () => {
    expect(estados(serie(300, (i) => ({ mq135: 250 + i, umid: 45 + i * 0.02, mq3: 650 + i * 2 })))).not.toContain('sopro')
  })

  it('só gás subindo, sem umidade (perfume, álcool no ar), não é sopro', () => {
    const amostras = [...serie(30, () => ({})), ...serie(40, () => ({ mq135: 1100, mq3: 2400 }), 30)]
    expect(estados(amostras)).not.toContain('sopro')
  })

  it('umidade subindo é sopro na 2ª leitura acima', () => {
    const amostras = [...serie(30, () => ({})), ...serie(10, () => ({ umid: 72, mq135: 560, mq3: 1500 }), 30)]
    expect(estados(amostras).indexOf('sopro')).toBe(31)
  })

  it('em ambiente úmido (78%) uma subida de 3 pontos já é sopro: vale a subida, não o nível', () => {
    const amostras = [...serie(30, (i) => ({ umid: 78 + (i % 2) })), ...serie(5, () => ({ umid: 78 + LIMIARES.subidaUmidade }), 30)]
    expect(estados(amostras)).toContain('sopro')
  })

  it('a linha de base é a da calibração e não muda com os sopros', () => {
    const amostras = [
      ...serie(30, () => ({})),
      ...serie(5, () => ({ umid: 80 }), 30),
      ...serie(60, (i) => ({ umid: 79 - i * 0.3 }), 35), // o DHT11 desce devagar
      ...serie(5, () => ({ umid: 85 }), 95),
      ...serie(120, () => ({ umid: 62 }), 100), // o ar ficou mais úmido depois de tantos sopros
    ]
    const r = detectar(amostras)
    const bases = new Set(r.filter((d) => d.base).map((d) => d.base!.umid))
    expect([...bases]).toEqual([45])
  })

  it('depois do sopro passa por "recuperando" e volta a "ambiente" perto da base', () => {
    const amostras = [
      ...serie(30, () => ({})),
      ...serie(5, () => ({ umid: 72 }), 30),
      ...serie(25, (i) => ({ umid: 70 - i }), 35),
      ...serie(30, () => ({}), 60),
    ]
    const r = estados(amostras)
    expect(r.indexOf('recuperando')).toBeGreaterThan(r.indexOf('sopro'))
    expect(r.at(-1)).toBe('ambiente')
  })

  it('o 2º sopro com a umidade ainda alta do 1º também é sopro (como p03 em 27/11)', () => {
    const amostras = [
      ...serie(30, () => ({ umid: 47 })),
      ...serie(6, () => ({ umid: 80 }), 30),
      ...serie(20, (i) => ({ umid: 79 - i * 0.4 }), 36), // ainda em ~71%
      ...serie(6, () => ({ umid: 77 }), 56),
    ]
    expect(sopros(amostras)).toBe(2)
  })

  it('umidade que não volta à base: sai de "recuperando" depois do tempo máximo, sem mudar a base nem disparar', () => {
    const amostras = [
      ...serie(30, () => ({})),
      ...serie(5, () => ({ umid: 80 }), 30),
      ...serie(LIMIARES.recuperacaoMaxMs / 1000 + 30, () => ({ umid: 70 }), 35),
    ]
    const r = detectar(amostras)
    expect(r.at(-1)!.estado).toBe('ambiente')
    expect(r.at(-1)!.base!.umid).toBe(45)
    expect(sopros(amostras)).toBe(1)
  })

  it('leitura repetida (o MQTT reentrega) não confirma sopro sozinha', () => {
    let d = novoDetector()
    for (const a of serie(30, () => ({}))) d = passo(d, a)
    const pico = { t_ms: 30_000, umid: 90, mq135: 250, mq3: 650, ppm: 0.4 }
    d = passo(passo(d, pico), pico)
    expect(d.estado).toBe('ambiente')
  })

  it('o ppm do firmware não decide nada', () => {
    const amostras = [...serie(30, () => ({})), ...serie(10, () => ({ ppm: 5 }), 30)]
    expect(estados(amostras)).not.toContain('sopro')
  })

  it('umidade vazia (DHT11 no começo) não quebra nem dispara', () => {
    expect(estados(serie(40, () => ({ umid: null })))).not.toContain('sopro')
  })

  it('guarda há quanto tempo está no estado atual', () => {
    const r = detectar([...serie(30, () => ({})), ...serie(5, () => ({ umid: 72 }), 30)])
    expect(r.at(-1)!.estado).toBe('sopro')
    expect(r.at(-1)!.desdeMs).toBe(31_000)
  })
})

/** CSV de sessão do repositório (sem edição) como amostras do detector. */
function sessao(caminho: string): Amostra[] {
  const [cabecalho, ...linhas] = readFileSync(resolve(__dirname, '../../../../', caminho), 'utf8').trim().split('\n')
  const col = cabecalho.split(',')
  const num = (v: string | undefined) => (v === undefined || v === '' ? null : Number(v))
  return linhas
    .map((l) => l.split(','))
    .map((v) => ({
      t_ms: Number(v[col.indexOf('t_ms')]),
      umid: num(v[col.indexOf('humidity_pct')]),
      mq135: num(v[col.indexOf('mq135_raw')]),
      mq3: num(v[col.indexOf('mq3_raw')]),
      ppm: num(v[col.indexOf('ppm')]),
    }))
    .filter((a) => Number.isFinite(a.t_ms))
}

// Conferência nas sessões reais da equipe: as mesmas contagens do servidor
// (services/mq3mqtt/deteccao.py), para todo rosa da tela ser classificado.
describe('detector nas sessões reais', () => {
  it.each([
    ['ml/data/raw/sessions/2026-11-27_p01_sopro_sem_alcool_1.csv', 2],
    ['ml/data/raw/sessions/2026-11-27_p02_sopro_sem_alcool_1.csv', 2],
    ['ml/data/raw/sessions/2026-11-27_p03_sopro_sem_alcool_1.csv', 3],
    ['ml/data/placa/leituras_28_ambiente.csv', 0],
  ])('%s: %i sopro(s)', (caminho, esperado) => {
    expect(sopros(sessao(caminho))).toBe(esperado)
  })
})
