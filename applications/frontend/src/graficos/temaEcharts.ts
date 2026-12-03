import { useLayoutEffect, useState } from 'react'
import type { CoresGrafico } from './aoVivo'

/** Lê os tokens do tema atual (no <html>) para os gráficos acompanharem a troca de tema. */
export function lerToken(nome: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(`--${nome}`).trim()
}

/** Cores dos gráficos no tema atual; `linhaSerie` é a cor do caso da rodada. */
export function coresDoTema(linhaSerie?: string): CoresGrafico {
  return {
    tinta: lerToken('tinta'),
    corpo: lerToken('corpo'),
    mudo: lerToken('mudo'),
    linha: lerToken('linha'),
    cartao: lerToken('cartao'),
    linhaSerie: linhaSerie ?? lerToken('tinta'),
    sopro: lerToken('rosa'),
    recuperando: lerToken('ambar'),
    sobEfeito: lerToken('vermelho'),
    semEfeito: lerToken('verde'),
    fonte: lerToken('fonte'),
    fonteMono: lerToken('fonte-mono'),
    neutro: lerToken('neutro-grafico'),
    // validadas contra rosa, âmbar, vermelho e verde (faixas do sopro e do modelo)
    medidas: { ppm: lerToken('violeta'), mq135: lerToken('tinta'), umid: lerToken('azul') },
  }
}

/** O visitante pediu menos movimento no sistema operacional. */
export const semMovimento = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false

/**
 * Cores do tema atual, relidas sempre que o `data-theme` do <html> muda.
 * Observar o atributo (e não só o estado do React) evita o gráfico ficar com as
 * cores do outro tema, por exemplo linhas claras do escuro sobre o fundo branco.
 */
export function useCoresDoTema(linhaSerie?: string): CoresGrafico {
  const [cores, setCores] = useState(() => coresDoTema(linhaSerie))
  useLayoutEffect(() => {
    const atualizar = () => {
      const novas = coresDoTema(linhaSerie)
      setCores((atuais) => (JSON.stringify(atuais) === JSON.stringify(novas) ? atuais : novas))
    }
    atualizar()
    const observador = new MutationObserver(atualizar)
    observador.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
    return () => observador.disconnect()
  }, [linhaSerie])
  return cores
}
