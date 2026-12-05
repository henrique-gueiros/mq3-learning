/**
 * Quando o card principal mostra a classe do modelo no lugar da estimativa da tela.
 * Vale igual para a placa e para o streaming de teste: os dois chegam como `resultado`.
 */
import type { EstadoSopro } from './detector'
import type { Trecho } from './estado'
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
 * Quanto o início do sopro da tela pode estar antes ou depois do início que o
 * servidor detectou. As regras são diferentes (a tela pede umidade e gás juntos,
 * com limiar maior), então a tela costuma entrar em sopro alguns segundos depois.
 */
const TELA_ANTES_MS = 5_000
const TELA_DEPOIS_MS = 10_000

/**
 * O trecho de sopro (rosa) da tela que corresponde ao sopro detectado pelo
 * servidor, ou `null`. Nunca devolve recuperação: a classe tem que aparecer
 * onde a pessoa soprou.
 */
function trechoDoSopro(inicio_ms: number, trechos: Trecho[]): Trecho | null {
  const candidatos = trechos.filter(
    (t) =>
      t.estado === 'sopro' &&
      t.fim_ms >= inicio_ms - TELA_ANTES_MS &&
      t.inicio_ms <= inicio_ms + TELA_DEPOIS_MS,
  )
  if (candidatos.length === 0) return null
  return candidatos.reduce((melhor, t) =>
    Math.abs(t.inicio_ms - inicio_ms) < Math.abs(melhor.inicio_ms - inicio_ms) ? t : melhor,
  )
}

/**
 * Trechos do gráfico com a classe que o MODELO deu (não a estimativa da tela).
 * Sopro marcado: a janela marcada que termina no `t_ms` do resultado. Sopro
 * detectado: o trecho de sopro (rosa) da tela que corresponde a ele; sem esse
 * trecho, as 3 amostras que terminam no `t_ms` (o servidor começa o sopro na
 * subida, nunca na recuperação). Janela contínua (servidor antigo): só a que
 * disparou o alerta. Sem classe, não marca nada.
 */
export function classesNoGrafico(
  resultados: Resultado[],
  marcadas: { inicio_ms: number; fim_ms: number }[],
  trechos: Trecho[] = [],
): ClasseNoGrafico[] {
  return resultados.flatMap((r) => {
    if (r.status !== 'classificado' || !r.prediction) return []
    if (r.origem === 'continuo') {
      return r.alerta ? [{ inicio_ms: r.t_ms - JANELA_CONTINUA_MS, fim_ms: r.t_ms, classe: r.prediction }] : []
    }
    if (r.origem === 'detectado') {
      const inicio_ms = r.t_ms - JANELA_CONTINUA_MS
      const trecho = trechoDoSopro(inicio_ms, trechos)
      return [trecho ? { inicio_ms: trecho.inicio_ms, fim_ms: trecho.fim_ms, classe: r.prediction } : { inicio_ms, fim_ms: r.t_ms, classe: r.prediction }]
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
