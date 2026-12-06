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
 * Um sopro novo tem prioridade. Sopro marcado ou detectado pelo servidor sempre
 * entra; a janela contínua (servidor antigo) só com alerta.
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

/** 3 amostras: `SOPRO_DETECTADO_MS` do servidor (e a janela contínua do servidor antigo). */
const JANELA_CONTINUA_MS = 2000

/**
 * Trechos do gráfico com a classe que o MODELO deu (não a estimativa da tela).
 * Sopro marcado: a janela marcada que termina no `t_ms` do resultado. Sopro
 * detectado: as 3 amostras que terminam no `t_ms`. Janela contínua (servidor
 * antigo): só a que disparou o alerta. Sem classe, não marca nada.
 */
export function classesNoGrafico(resultados: Resultado[], marcadas: { inicio_ms: number; fim_ms: number }[]): ClasseNoGrafico[] {
  return resultados.flatMap((r) => {
    if (r.status !== 'classificado' || !r.prediction) return []
    if (r.origem === 'continuo') {
      return r.alerta ? [{ inicio_ms: r.t_ms - JANELA_CONTINUA_MS, fim_ms: r.t_ms, classe: r.prediction }] : []
    }
    if (r.origem === 'detectado') {
      return [{ inicio_ms: r.t_ms - JANELA_CONTINUA_MS, fim_ms: r.t_ms, classe: r.prediction }]
    }
    const janela = marcadas.find((j) => j.fim_ms === r.t_ms) ?? { inicio_ms: r.t_ms - 5000, fim_ms: r.t_ms }
    return [{ ...janela, classe: r.prediction }]
  })
}

/** Se o modelo não responder neste tempo depois do fim do sopro, a tela para de esperar. */
export const ESPERA_MAX_MS = 60_000

/**
 * Sopro marcado que já terminou e ainda espera a classe do modelo, ou `null`.
 * Uma resposta com o mesmo `t_ms` do fim (classe ou erro) encerra a espera.
 * Não é estimativa de álcool: só diz que o modelo ainda vai responder.
 */
export function soproAguardandoModelo(
  marcadas: { inicio_ms: number; fim_ms: number }[],
  resultados: Resultado[],
  ultimaLeituraMs: number,
): { inicio_ms: number; fim_ms: number } | null {
  const j = marcadas[marcadas.length - 1]
  if (!j || j.fim_ms > ultimaLeituraMs || ultimaLeituraMs - j.fim_ms > ESPERA_MAX_MS) return null
  return resultados.some((r) => r.origem !== 'continuo' && r.t_ms === j.fim_ms) ? null : j
}
