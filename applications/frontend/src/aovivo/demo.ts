/**
 * Demonstração sem a placa: um fluxo de leituras SINTÉTICAS, gerado aqui no
 * navegador, para quem abre o deploy sem hardware ver o gráfico subir e o
 * modelo classificar.
 *
 * O roteiro tem quatro trechos:
 * 1. ar parado (ambiente);
 * 2. um sopro sem álcool: a umidade sobe bastante, o MQ-3 e o MQ-135 sobem pouco;
 * 3. perfume no ar, sem sopro: o gás sobe como na bebida, a umidade não;
 * 4. um sopro com álcool: a umidade, o MQ-3 e o MQ-135 sobem juntos.
 *
 * O modelo só tem duas classes, sem efeito e sob efeito: o perfume é um teste
 * de que o gás sozinho não vira "bebeu", não uma classe.
 *
 * As curvas são inventadas, dentro das faixas reais de cada caso no banco da
 * coleta. Não são medições. A classe NÃO é inventada: ao fim de cada trecho
 * a tela manda o recorte ao serviço real do modelo (`POST /modelo/classificar`),
 * como a aba Modelo faz.
 */
import type { Mensagem, Rodada } from './mensagens'

export const PLACA_DEMO = 'demonstracao'
/** Uma leitura por segundo, como a placa. */
export const PASSO_MS = 1000
/** Janela do treino: 15 s antes do sopro e 30 s depois (`ml/src/features.py`). */
export const ANTES_MS = 15_000
export const DEPOIS_MS = 30_000

export interface SoproDemo {
  rotulo: 'sem_alcool' | 'perfume' | 'com_alcool'
  inicio_ms: number
  fim_ms: number
  /** Sopro marcado (gera sopro_inicio/sopro_fim). O perfume no ar não é sopro. */
  sopro: boolean
}

/**
 * Os trechos do roteiro; cada um começa depois que os sensores voltam do anterior.
 * O perfume dura 5 s: a mesma janela que a tela usa para um resultado sem marcação.
 */
export const SOPROS_DEMO: SoproDemo[] = [
  { rotulo: 'sem_alcool', inicio_ms: 15_000, fim_ms: 19_000, sopro: true },
  { rotulo: 'perfume', inicio_ms: 50_000, fim_ms: 55_000, sopro: false },
  { rotulo: 'com_alcool', inicio_ms: 95_000, fim_ms: 99_000, sopro: true },
]
/** Última leitura: 30 s depois do fim do último sopro, para fechar a janela do modelo. */
export const DURACAO_MS = SOPROS_DEMO[SOPROS_DEMO.length - 1].fim_ms + DEPOIS_MS

export interface LeituraSintetica {
  t_ms: number
  mq3_raw: number
  mq135_raw: number
  temperature_c: number
  humidity_pct: number
  ppm: number
}

const BASE = { mq3: 950, mq135: 380, umid: 45, ppm: 0.3, temp: 25 }
/**
 * Pico acima da base em cada sopro. Níveis dentro das faixas reais da coleta
 * (percentis 5–95 por caso no banco, 03/12): o sopro sem álcool também sobe o
 * gás (o hálito tem outros gases), só menos que o de quem bebeu. Conferido no
 * modelo real: sem álcool P(sob_efeito) 0,06; com álcool 0,74. O perfume sobe
 * o gás como na bebida (MQ-3 ~2.250, MQ-135 ~1.080), mas não a umidade: no
 * teste isolado, 0,11 a 0,16.
 */
const PICOS: Record<SoproDemo['rotulo'], { mq3: number; mq135: number; umid: number; ppm: number }> = {
  sem_alcool: { mq3: 200, mq135: 110, umid: 33, ppm: 0.1 },
  perfume: { mq3: 1300, mq135: 700, umid: 1, ppm: 1.5 },
  com_alcool: { mq3: 1300, mq135: 700, umid: 45, ppm: 1.5 },
}

/** Forma do sopro no tempo: sobe durante o sopro e desce devagar depois (0 a 1). */
function forma(t: number, s: SoproDemo, descidaMs: number): number {
  if (t < s.inicio_ms) return 0
  if (t <= s.fim_ms) return Math.min(1, (t - s.inicio_ms + PASSO_MS) / (s.fim_ms - s.inicio_ms))
  return Math.exp(-(t - s.fim_ms) / descidaMs)
}

/** Ruído pequeno e repetível (a mesma demonstração toda vez). */
function ruido(i: number, escala: number): number {
  const x = Math.sin(i * 12.9898) * 43758.5453
  return (x - Math.floor(x) - 0.5) * 2 * escala
}

const arred = (v: number, casas: number) => Math.round(v * 10 ** casas) / 10 ** casas

/** Leitura sintética no instante `t_ms`. Função pura: o teste e a tela veem os mesmos números. */
export function leituraEm(t_ms: number): LeituraSintetica {
  const i = Math.round(t_ms / PASSO_MS)
  let mq3 = BASE.mq3
  let mq135 = BASE.mq135
  let umid = BASE.umid
  let ppm = BASE.ppm
  for (const s of SOPROS_DEMO) {
    const p = PICOS[s.rotulo]
    // a umidade cai mais rápido que o gás no sensor
    mq3 += p.mq3 * forma(t_ms, s, 12_000)
    mq135 += p.mq135 * forma(t_ms, s, 10_000)
    umid += p.umid * forma(t_ms, s, 5_000)
    ppm += p.ppm * forma(t_ms, s, 12_000)
  }
  return {
    t_ms,
    mq3_raw: Math.round(mq3 + ruido(i, 12)),
    mq135_raw: Math.round(mq135 + ruido(i + 1000, 8)),
    temperature_c: BASE.temp,
    humidity_pct: arred(umid + ruido(i + 2000, 0.2), 1),
    ppm: arred(Math.max(0, ppm + ruido(i + 3000, 0.02)), 2),
  }
}

/** Todas as leituras do roteiro, de 0 a DURACAO_MS. */
export function leiturasDoRoteiro(): LeituraSintetica[] {
  return Array.from({ length: DURACAO_MS / PASSO_MS + 1 }, (_, i) => leituraEm(i * PASSO_MS))
}

/** Pedido para `POST /modelo/classificar`: a janela do treino em volta do sopro. */
export function pedidoDoSopro(s: SoproDemo, leituras: LeituraSintetica[], rodada_id: string) {
  return {
    sessao: `${rodada_id}.csv`,
    attempt_id: `${rodada_id}_${s.rotulo}`,
    blow_start_s: s.inicio_ms / 1000,
    blow_end_s: s.fim_ms / 1000,
    leituras: leituras.filter((l) => l.t_ms >= s.inicio_ms - ANTES_MS && l.t_ms <= s.fim_ms + DEPOIS_MS),
  }
}

/** Mensagem da rodada da demonstração, com origem marcada para a tela dizer que é sintético. */
export function rodadaDemo(rodada_id: string): Mensagem {
  const dados: Rodada = {
    rodada_id, placa: PLACA_DEMO, caso: null, participante: null, inicio: null, arquivo_sessao: null, origem: 'demonstracao',
  }
  return { placa: PLACA_DEMO, tipo: 'rodada', dados }
}

/** Mensagens que a leitura do instante `t_ms` gera: a leitura e, se houver, o início ou o fim de um sopro. */
export function mensagensEm(t_ms: number, rodada_id: string): Mensagem[] {
  const l = leituraEm(t_ms)
  const msgs: Mensagem[] = [
    { placa: PLACA_DEMO, tipo: 'leituras', dados: { rodada_id, amostra: t_ms / PASSO_MS, ...l } },
  ]
  for (const s of SOPROS_DEMO.filter((x) => x.sopro)) {
    if (s.inicio_ms === t_ms) msgs.push({ placa: PLACA_DEMO, tipo: 'eventos', dados: { rodada_id, tipo: 'sopro_inicio', t_ms } })
    if (s.fim_ms === t_ms) msgs.push({ placa: PLACA_DEMO, tipo: 'eventos', dados: { rodada_id, tipo: 'sopro_fim', t_ms } })
  }
  return msgs
}

/** Sopro cuja janela do modelo fecha em `t_ms` (fim + 30 s), se houver. */
export function soproQueFechaEm(t_ms: number): SoproDemo | undefined {
  return SOPROS_DEMO.find((s) => s.fim_ms + DEPOIS_MS === t_ms)
}
