import { describe, expect, it } from 'vitest'
import { DESTAQUE_MS, ESPERA_MAX_MS, classesNoGrafico, resultadoEmDestaque, soproAguardandoModelo } from './destaque'
import type { Resultado } from './mensagens'

const r = (t_ms: number, extra: Partial<Resultado> = {}): Resultado => ({
  rodada_id: 'r1', t_ms, sessao: 's', attempt_id: null, status: 'classificado', prediction: 'sob_efeito',
  prob_sem_efeito: 0.2, prob_sob_efeito: 0.8, detalhe: '', origem: 'marcado', ...extra,
})

describe('resultadoEmDestaque', () => {
  it('sem resultado fica a estimativa da tela', () => {
    expect(resultadoEmDestaque([], 10_000, 'ambiente')).toBeNull()
  })
  it('mostra o último resultado enquanto é recente', () => {
    const ultimo = r(54_000)
    expect(resultadoEmDestaque([r(19_000), ultimo], 84_000, 'recuperando')).toBe(ultimo)
  })
  it('some depois do tempo de destaque', () => {
    expect(resultadoEmDestaque([r(19_000)], 19_000 + DESTAQUE_MS + 1000, 'ambiente')).toBeNull()
  })
  it('um sopro novo tem prioridade', () => {
    expect(resultadoEmDestaque([r(19_000)], 50_000, 'sopro')).toBeNull()
  })
  it('no modelo contínuo, só a janela com alerta', () => {
    expect(resultadoEmDestaque([r(10_000, { origem: 'continuo', alerta: false })], 12_000, 'ambiente')).toBeNull()
    const alerta = r(13_000, { origem: 'continuo', alerta: true })
    expect(resultadoEmDestaque([alerta, r(16_000, { origem: 'continuo', alerta: false })], 17_000, 'ambiente')).toBe(alerta)
  })
})

describe('classesNoGrafico', () => {
  it('pinta a janela marcada com a classe do modelo', () => {
    const marcadas = [{ inicio_ms: 15_000, fim_ms: 19_000 }, { inicio_ms: 50_000, fim_ms: 54_000 }]
    expect(classesNoGrafico([r(19_000, { prediction: 'sem_efeito' }), r(54_000)], marcadas)).toEqual([
      { inicio_ms: 15_000, fim_ms: 19_000, classe: 'sem_efeito' },
      { inicio_ms: 50_000, fim_ms: 54_000, classe: 'sob_efeito' },
    ])
  })
  it('sem classe (sem modelo) não marca', () => {
    expect(classesNoGrafico([r(19_000, { status: 'sem_modelo', prediction: null })], [])).toEqual([])
  })
  it('no contínuo, só a janela do alerta', () => {
    expect(classesNoGrafico([r(9_000, { origem: 'continuo', alerta: false }), r(12_000, { origem: 'continuo', alerta: true })], [])).toEqual([
      { inicio_ms: 10_000, fim_ms: 12_000, classe: 'sob_efeito' },
    ])
  })
  it('sopro detectado pelo servidor, sem trecho de sopro na tela: as 3 amostras que terminam no t_ms', () => {
    expect(classesNoGrafico([r(35_000, { origem: 'detectado', alerta: false, prediction: 'sem_efeito' })], [])).toEqual([
      { inicio_ms: 33_000, fim_ms: 35_000, classe: 'sem_efeito' },
    ])
  })
  it('sopro detectado: a classe vai sobre o trecho de sopro (rosa) da tela, nunca sobre a recuperação', () => {
    const trechos = [
      { estado: 'ambiente' as const, inicio_ms: 0, fim_ms: 35_500 },
      { estado: 'sopro' as const, inicio_ms: 35_500, fim_ms: 41_000 },
      { estado: 'recuperando' as const, inicio_ms: 41_000, fim_ms: 80_000 },
    ]
    // o servidor achou a subida um pouco antes da tela (limiar menor)
    expect(classesNoGrafico([r(35_000, { origem: 'detectado' })], [], trechos)).toEqual([
      { inicio_ms: 35_500, fim_ms: 41_000, classe: 'sob_efeito' },
    ])
    // e um pouco depois da tela entrar em sopro
    expect(classesNoGrafico([r(39_000, { origem: 'detectado' })], [], trechos)).toEqual([
      { inicio_ms: 35_500, fim_ms: 41_000, classe: 'sob_efeito' },
    ])
  })
  it('sopro detectado longe de qualquer trecho de sopro fica na janela do servidor', () => {
    const trechos = [
      { estado: 'sopro' as const, inicio_ms: 5_000, fim_ms: 9_000 },
      { estado: 'recuperando' as const, inicio_ms: 9_000, fim_ms: 70_000 },
    ]
    expect(classesNoGrafico([r(60_000, { origem: 'detectado' })], [], trechos)).toEqual([
      { inicio_ms: 58_000, fim_ms: 60_000, classe: 'sob_efeito' },
    ])
  })
})

describe('soproAguardandoModelo', () => {
  const marcadas = [{ inicio_ms: 15_000, fim_ms: 19_000 }]
  it('depois do fim do sopro marcado, enquanto a classe não chega', () => {
    expect(soproAguardandoModelo(marcadas, [], 25_000)).toEqual(marcadas[0])
  })
  it('durante o sopro ainda não espera nada', () => {
    expect(soproAguardandoModelo([{ inicio_ms: 15_000, fim_ms: 19_000 }], [], 17_000)).toBeNull()
  })
  it('para de esperar quando chega a classe (ou o erro) daquele sopro', () => {
    expect(soproAguardandoModelo(marcadas, [r(19_000)], 50_000)).toBeNull()
    expect(soproAguardandoModelo(marcadas, [r(19_000, { status: 'erro', prediction: null })], 50_000)).toBeNull()
  })
  it('desiste se o modelo nunca responde', () => {
    expect(soproAguardandoModelo(marcadas, [], 19_000 + ESPERA_MAX_MS + 1000)).toBeNull()
  })
})
