import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TemaProvider } from '../../tema/TemaProvider'
import { estadoInicial, reduzir, type EstadoAoVivo } from '../estado'
import type { Mensagem } from '../mensagens'
import { CartaoEstado } from './CartaoEstado'
import { PainelAoVivo } from './PainelAoVivo'
import { ResultadoAoVivo } from './ResultadoAoVivo'

// o ECharts precisa de canvas, que o jsdom não tem; o gráfico é testado pelas opções
vi.mock('./GraficoAoVivo', () => ({ GraficoAoVivo: () => null }))

const leitura = (amostra: number, extra: Record<string, number> = {}): Mensagem => ({
  placa: 'placa01',
  tipo: 'leituras',
  dados: { rodada_id: 'r1', amostra, t_ms: amostra * 1000, mq3_raw: 800, ppm: 0.4, mq135_raw: 250, temperature_c: 28, humidity_pct: 45, ...extra },
})

const montar = (msgs: Mensagem[]): EstadoAoVivo => msgs.reduce((e, m) => reduzir(e, m, 1000), estadoInicial())

describe('CartaoEstado', () => {
  it.each([
    ['calibrando', 'Calibrando.'],
    ['ambiente', 'Ambiente.'],
    ['sopro', 'Sopro detectado.'],
    ['recuperando', 'Recuperando.'],
  ] as const)('estado %s', (estado, titulo) => {
    render(<CartaoEstado estado={estado} segundosNoEstado={12} temDados />)
    expect(screen.getByRole('heading', { name: titulo })).toBeInTheDocument()
    expect(screen.getByText(/estimativa da tela/i)).toBeInTheDocument()
  })

  it('sem dados pede a placa', () => {
    render(<CartaoEstado estado="calibrando" segundosNoEstado={0} temDados={false} />)
    expect(screen.getByRole('heading', { name: 'Aguardando a placa.' })).toBeInTheDocument()
  })
})

describe('PainelAoVivo', () => {
  it('sem leituras mostra como pôr dados na tela', () => {
    render(<TemaProvider><PainelAoVivo estado={estadoInicial()} /></TemaProvider>)
    expect(screen.getByRole('heading', { name: 'Aguardando a placa.' })).toBeInTheDocument()
    expect(screen.getByText(/coleta.simulador/)).toBeInTheDocument()
  })

  it('mostra os três números com a variação em relação à base', () => {
    const e = montar([
      { placa: 'placa01', tipo: 'rodada', dados: { rodada_id: 'r1', placa: 'placa01', caso: 'drink', participante: 'p01', inicio: null, arquivo_sessao: null, origem: 'ponte' } },
      ...Array.from({ length: 30 }, (_, i) => leitura(i)),
      leitura(30, { humidity_pct: 72, mq135_raw: 560, mq3_raw: 1500, ppm: 0.9 }),
      leitura(31, { humidity_pct: 72, mq135_raw: 560, mq3_raw: 1500, ppm: 0.9 }),
    ])
    render(<TemaProvider><PainelAoVivo estado={e} /></TemaProvider>)
    expect(screen.getByRole('heading', { name: 'Sopro detectado.' })).toBeInTheDocument()
    expect(screen.getByText('560')).toBeInTheDocument()
    expect(screen.getByText('+124,0%')).toBeInTheDocument()
    expect(screen.getByText('bebida')).toBeInTheDocument()
  })
})

describe('ResultadoAoVivo', () => {
  const r = (prediction: 'sob_efeito' | 'sem_efeito' | null, t_ms = 45000) => ({
    rodada_id: 'r1', t_ms, sessao: 'a.csv', attempt_id: null, status: prediction ? 'classificado' : 'sem_modelo',
    prediction, prob_sem_efeito: prediction ? 0.2 : null, prob_sob_efeito: prediction ? 0.8 : null,
    detalhe: prediction ? '' : 'ainda não existe modelo treinado',
  })

  it('antes do primeiro resultado explica onde a classe aparece', () => {
    render(<ResultadoAoVivo resultados={[]} />)
    expect(screen.getByText(/Nenhum sopro classificado ainda/)).toBeInTheDocument()
  })

  it('resume o último resultado numa linha, sem repetir o alerta do card principal', () => {
    render(<ResultadoAoVivo resultados={[r('sem_efeito', 10000), r('sob_efeito')]} />)
    expect(screen.getByText('Sob efeito')).toBeInTheDocument()
    expect(screen.getByText(/80,0% sob efeito/)).toBeInTheDocument()
    expect(screen.getByText(/sopro que terminou em 0:45/)).toBeInTheDocument()
    expect(screen.queryByText('Alerta de detecção.')).toBeNull()
  })

  it('sem modelo não inventa classe', () => {
    render(<ResultadoAoVivo resultados={[r(null)]} />)
    expect(screen.getByText('Sem modelo')).toBeInTheDocument()
    expect(screen.queryByText(/sob efeito/)).toBeNull()
  })
})

describe('ControleDemo', () => {
  it('parado oferece iniciar; rodando oferece parar e mostra o tempo', async () => {
    const { ControleDemo } = await import('./ControleDemo')
    const demo = { rodando: false, segundos: 0, duracaoS: 84, iniciar: vi.fn(), parar: vi.fn() }
    const { rerender } = render(<ControleDemo demo={demo} />)
    screen.getByRole('button', { name: 'Iniciar streaming' }).click()
    expect(demo.iniciar).toHaveBeenCalled()
    rerender(<ControleDemo demo={{ ...demo, rodando: true, segundos: 20 }} />)
    screen.getByRole('button', { name: 'Parar' }).click()
    expect(demo.parar).toHaveBeenCalled()
    expect(screen.getByText(/Streaming de dados para teste/)).toBeInTheDocument()
  })
})

describe('CartaoEstado com a classe do modelo', () => {
  const resultado = (prediction: 'sob_efeito' | 'sem_efeito') => ({
    rodada_id: 'r1', t_ms: 54_000, sessao: 's', attempt_id: null, status: 'classificado', prediction,
    prob_sem_efeito: 0.2, prob_sob_efeito: 0.8, detalhe: '', origem: 'marcado' as const,
  })
  it('sob efeito mostra o alerta no lugar da estimativa', () => {
    render(<CartaoEstado estado="recuperando" segundosNoEstado={3} temDados modelo={resultado('sob_efeito')} />)
    expect(screen.getByRole('heading', { name: 'Sob efeito.' })).toBeInTheDocument()
    expect(screen.getByText('Alerta de detecção.')).toBeInTheDocument()
    expect(screen.queryByText(/estimativa da tela/i)).not.toBeInTheDocument()
    expect(screen.getByText(/sob efeito 80,0% · sem efeito 20,0%/)).toBeInTheDocument()
  })
  it('sem efeito não mostra alerta', () => {
    render(<CartaoEstado estado="ambiente" segundosNoEstado={3} temDados modelo={resultado('sem_efeito')} />)
    expect(screen.getByRole('heading', { name: 'Sem efeito.' })).toBeInTheDocument()
    expect(screen.queryByText('Alerta de detecção.')).not.toBeInTheDocument()
  })
})

describe('CartaoEstado aguardando o modelo', () => {
  it('diz que o sopro foi detectado e que o modelo está classificando', () => {
    render(<CartaoEstado estado="recuperando" segundosNoEstado={3} temDados aguardando={{ inicio_ms: 15_000, fim_ms: 19_000 }} />)
    expect(screen.getByText('Sopro detectado.')).toBeInTheDocument()
    expect(screen.getByText(/modelo de ML está classificando/)).toBeInTheDocument()
  })
})
