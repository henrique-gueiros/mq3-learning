/**
 * Streaming de teste sem a placa: repete, no navegador, TRECHOS REAIS da coleta
 * para quem abre o deploy sem hardware ver o gráfico subir e o modelo classificar.
 *
 * Os trechos estão em `trechosReais.json`, gerado do banco por
 * `python -m coleta.trechos_demo` (de `applications/`). As leituras são as
 * coletadas, sem mudar nenhum valor; os horários de cada trecho são os de uma
 * tentativa do `attempts.csv`. Os três arquivos são do grupo de TESTE do
 * `ml/config/split.json`: o modelo não treinou com eles.
 *
 * 1. sopro sem álcool (p03, 27/11);
 * 2. perfume no ar, sem sopro (o modelo só tem sem efeito e sob efeito: o
 *    perfume testa se gás sem hálito vira "bebeu");
 * 3. sopro com álcool (leituras_14_Alcool3).
 *
 * Os trechos vêm de arquivos diferentes, emendados um depois do outro: entre
 * eles o nível dos sensores pula, porque cada coleta teve o seu ar de base.
 */
import type { Mensagem, Rodada } from './mensagens'
import trechos from './trechosReais.json'

export const PLACA_DEMO = 'demonstracao'
/** O relógio do streaming anda de 1 em 1 s; as leituras caem no segundo em que foram lidas. */
export const PASSO_MS = 1000
/** Janela do treino: 15 s antes do sopro e 30 s depois (`ml/src/features.py`). */
export const ANTES_MS = 15_000
export const DEPOIS_MS = 30_000
/** Intervalo entre o fim de um trecho e o começo do próximo. */
const EMENDA_MS = 1500

export interface SoproDemo {
  rotulo: 'sem_alcool' | 'perfume' | 'com_alcool'
  /** Tentativa do attempts.csv de onde vêm os horários. */
  attempt_id: string
  inicio_ms: number
  fim_ms: number
  /** Sopro marcado (gera sopro_inicio/sopro_fim). O perfume no ar não é sopro. */
  sopro: boolean
}

export interface LeituraDemo {
  t_ms: number
  mq3_raw: number
  mq135_raw: number
  temperature_c: number | null
  humidity_pct: number | null
  ppm: number | null
}

/** Emenda os trechos numa linha do tempo só, mantendo o espaçamento real entre leituras. */
function montar(): { leituras: LeituraDemo[]; sopros: SoproDemo[] } {
  const leituras: LeituraDemo[] = []
  const sopros: SoproDemo[] = []
  let deslocamento = 0
  for (const t of trechos) {
    const t0 = t.leituras[0].t_s
    const ms = (s: number) => deslocamento + Math.round((s - t0) * 1000)
    for (const l of t.leituras) {
      leituras.push({
        t_ms: ms(l.t_s), mq3_raw: l.mq3_raw, mq135_raw: l.mq135_raw,
        temperature_c: l.temperature_c, humidity_pct: l.humidity_pct, ppm: l.ppm,
      })
    }
    sopros.push({
      rotulo: t.rotulo as SoproDemo['rotulo'], attempt_id: t.attempt_id, inicio_ms: ms(t.inicio_s), fim_ms: ms(t.fim_s), sopro: t.sopro,
    })
    deslocamento = leituras[leituras.length - 1].t_ms + EMENDA_MS
  }
  return { leituras, sopros }
}

const ROTEIRO = montar()
export const SOPROS_DEMO: SoproDemo[] = ROTEIRO.sopros
/** Até o segundo em que a janela do último trecho fecha. */
export const DURACAO_MS =
  Math.ceil(Math.max(ROTEIRO.leituras[ROTEIRO.leituras.length - 1].t_ms, ...SOPROS_DEMO.map((s) => s.fim_ms + DEPOIS_MS)) / PASSO_MS) * PASSO_MS

/** Todas as leituras do roteiro, em ordem. */
export function leiturasDoRoteiro(): LeituraDemo[] {
  return ROTEIRO.leituras
}

/** Pedido para `POST /modelo/classificar`: a janela do treino em volta do trecho. */
export function pedidoDoSopro(s: SoproDemo, leituras: LeituraDemo[], rodada_id: string) {
  return {
    sessao: `${rodada_id}.csv`,
    attempt_id: `${rodada_id}_${s.rotulo}`,
    blow_start_s: s.inicio_ms / 1000,
    blow_end_s: s.fim_ms / 1000,
    leituras: leituras.filter((l) => l.t_ms >= s.inicio_ms - ANTES_MS && l.t_ms <= s.fim_ms + DEPOIS_MS),
  }
}

/** Mensagem da rodada do streaming, com origem marcada para a tela dizer que é teste. */
export function rodadaDemo(rodada_id: string): Mensagem {
  const dados: Rodada = {
    rodada_id, placa: PLACA_DEMO, caso: null, participante: null, inicio: null, arquivo_sessao: null, origem: 'demonstracao',
  }
  return { placa: PLACA_DEMO, tipo: 'rodada', dados }
}

/** No segundo que termina em `t_ms` (intervalo `(t_ms − 1 s, t_ms]`). */
const noSegundo = (x: number, t_ms: number) => x > t_ms - PASSO_MS && x <= t_ms

/** Mensagens do segundo que termina em `t_ms`: as leituras e, se houver, início ou fim de sopro. */
export function mensagensEm(t_ms: number, rodada_id: string): Mensagem[] {
  const msgs: Mensagem[] = []
  ROTEIRO.leituras.forEach((l, i) => {
    if (noSegundo(l.t_ms, t_ms) || (t_ms === 0 && l.t_ms === 0)) {
      msgs.push({ placa: PLACA_DEMO, tipo: 'leituras', dados: { rodada_id, amostra: i, ...l } })
    }
  })
  for (const s of SOPROS_DEMO.filter((x) => x.sopro)) {
    if (noSegundo(s.inicio_ms, t_ms)) msgs.push({ placa: PLACA_DEMO, tipo: 'eventos', dados: { rodada_id, tipo: 'sopro_inicio', t_ms: s.inicio_ms } })
    if (noSegundo(s.fim_ms, t_ms)) msgs.push({ placa: PLACA_DEMO, tipo: 'eventos', dados: { rodada_id, tipo: 'sopro_fim', t_ms: s.fim_ms } })
  }
  return msgs
}

/** Trecho cuja janela do modelo (fim + 30 s) fecha no segundo que termina em `t_ms`. */
export function soproQueFechaEm(t_ms: number): SoproDemo | undefined {
  return SOPROS_DEMO.find((s) => noSegundo(s.fim_ms + DEPOIS_MS, t_ms))
}
