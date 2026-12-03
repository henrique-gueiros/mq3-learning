/**
 * Quando o card principal mostra a classe do modelo no lugar da estimativa da tela.
 * Vale igual para a placa e para o streaming de teste: os dois chegam como `resultado`.
 */
import type { EstadoSopro } from './detector'
import type { Resultado } from './mensagens'

/** A classe sai ~30 s depois do fim do sopro; fica em destaque mais este tempo. */
export const DESTAQUE_MS = 50_000

/**
 * Resultado que o card principal deve mostrar, ou `null` para a estimativa da tela.
 * Um sopro novo tem prioridade; no modelo contínuo só a janela com alerta entra.
 */
export function resultadoEmDestaque(resultados: Resultado[], ultimaLeituraMs: number, estado: EstadoSopro): Resultado | null {
  if (estado === 'sopro') return null
  const r = [...resultados].reverse().find((x) => x.origem !== 'continuo' || x.alerta)
  if (!r) return null
  return ultimaLeituraMs - r.t_ms <= DESTAQUE_MS ? r : null
}

export interface ClasseNoGrafico {
  inicio_ms: number
  fim_ms: number
  classe: 'sob_efeito' | 'sem_efeito'
}

/** Duração da janela do modelo contínuo (3 amostras, `CONTINUO_SOPRO_MS` do servidor). */
const JANELA_CONTINUA_MS = 2000

/**
 * Trechos do gráfico com a classe que o MODELO deu (não a estimativa da tela).
 * Sopro marcado: a janela marcada que termina no `t_ms` do resultado. Modelo
 * contínuo: só a janela que disparou o alerta. Sem classe, não marca nada.
 */
export function classesNoGrafico(resultados: Resultado[], marcadas: { inicio_ms: number; fim_ms: number }[]): ClasseNoGrafico[] {
  return resultados.flatMap((r) => {
    if (r.status !== 'classificado' || !r.prediction) return []
    if (r.origem === 'continuo') {
      return r.alerta ? [{ inicio_ms: r.t_ms - JANELA_CONTINUA_MS, fim_ms: r.t_ms, classe: r.prediction }] : []
    }
    const janela = marcadas.find((j) => j.fim_ms === r.t_ms) ?? { inicio_ms: r.t_ms - 5000, fim_ms: r.t_ms }
    return [{ ...janela, classe: r.prediction }]
  })
}
