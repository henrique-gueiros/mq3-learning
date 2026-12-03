import { useCallback, useEffect, useRef, useState } from 'react'
import { DURACAO_MS, PASSO_MS, leiturasDoRoteiro, mensagensEm, pedidoDoSopro, rodadaDemo, soproQueFechaEm, PLACA_DEMO } from './demo'
import type { Mensagem, Resultado } from './mensagens'

export interface Demonstracao {
  rodando: boolean
  /** Segundos já tocados do roteiro. */
  segundos: number
  duracaoS: number
  iniciar: () => void
  parar: () => void
}

/**
 * Toca os trechos reais de `demo.ts` no ritmo em que foram lidos, entregando as
 * mensagens ao mesmo estado da tela. Quando a janela de um trecho fecha, pede a
 * classe ao serviço real do modelo; se ele não responder, a tela diz isso e
 * nenhuma classe é inventada. A classe também é publicada no broker, para o
 * alerta do Telegram (só as leituras ficam no navegador).
 */
export function useDemonstracao(
  injetar: (m: Mensagem) => void,
  publicar: (topico: string, corpo: object) => void = () => {},
): Demonstracao {
  const [rodando, setRodando] = useState(false)
  const [segundos, setSegundos] = useState(0)
  const relogio = useRef<ReturnType<typeof setInterval> | null>(null)
  // rodada em curso: uma classe que chega depois de Parar ou de reiniciar é descartada
  const rodadaAtual = useRef<string | null>(null)

  /** Para o relógio; a classe do último trecho, ainda a caminho, continua valendo. */
  const encerrar = useCallback(() => {
    if (relogio.current) clearInterval(relogio.current)
    relogio.current = null
    setRodando(false)
  }, [])

  /** Parada pelo usuário: descarta também as classes que ainda vão chegar. */
  const parar = useCallback(() => {
    rodadaAtual.current = null
    encerrar()
  }, [encerrar])

  const iniciar = useCallback(() => {
    if (relogio.current) clearInterval(relogio.current)
    const rodada_id = `demo-${Date.now()}`
    rodadaAtual.current = rodada_id
    const leituras = leiturasDoRoteiro()
    let t = 0
    injetar(rodadaDemo(rodada_id))
    setRodando(true)
    setSegundos(0)

    const passo = () => {
      for (const m of mensagensEm(t, rodada_id)) injetar(m)
      const sopro = soproQueFechaEm(t)
      if (sopro) {
        void classificar(pedidoDoSopro(sopro, leituras, rodada_id), rodada_id, sopro.fim_ms).then((dados) => {
          if (rodadaAtual.current !== rodada_id) return
          entregar(dados, injetar, publicar)
        })
      }
      setSegundos(t / 1000)
      t += PASSO_MS
      if (t > DURACAO_MS) encerrar()
    }
    passo()
    relogio.current = setInterval(passo, PASSO_MS)
  }, [injetar, publicar, encerrar])

  useEffect(() => parar, [parar])

  return { rodando, segundos, duracaoS: DURACAO_MS / 1000, iniciar, parar }
}

/** Pede a classe ao serviço do modelo; se ele não responder, devolve um resultado de erro. */
async function classificar(pedido: ReturnType<typeof pedidoDoSopro>, rodada_id: string, t_ms: number): Promise<Resultado> {
  const base = { rodada_id, t_ms, sessao: pedido.sessao, attempt_id: pedido.attempt_id, origem: 'marcado' as const }
  let dados: Resultado
  try {
    const r = await fetch('/modelo/classificar', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(pedido),
    })
    if (!r.ok) throw new Error(String(r.status))
    const c = await r.json()
    dados = {
      ...base,
      status: String(c.status),
      prediction: c.prediction === 'sob_efeito' || c.prediction === 'sem_efeito' ? c.prediction : null,
      prob_sem_efeito: typeof c.prob_sem_efeito === 'number' ? c.prob_sem_efeito : null,
      prob_sob_efeito: typeof c.prob_sob_efeito === 'number' ? c.prob_sob_efeito : null,
      detalhe: typeof c.detalhe === 'string' ? c.detalhe : '',
    }
  } catch {
    dados = {
      ...base, status: 'erro', prediction: null, prob_sem_efeito: null, prob_sob_efeito: null,
      detalhe: 'O serviço do modelo não respondeu. Suba o container do modelo para ver a classe.',
    }
  }
  return dados
}

/** Entrega a classe à tela e, se classificada, ao broker. */
function entregar(dados: Resultado, injetar: (m: Mensagem) => void, publicar: (topico: string, corpo: object) => void): void {
  injetar({ placa: PLACA_DEMO, tipo: 'resultado', dados })
  // vai também ao broker: o serviço de alerta assina mq3/+/resultado e manda o
  // Telegram, marcado como teste pela placa "demonstracao"
  if (dados.status === 'classificado') publicar(`mq3/${PLACA_DEMO}/resultado`, { ...dados, alerta: dados.prediction === 'sob_efeito' })
}
