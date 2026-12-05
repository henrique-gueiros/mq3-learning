/**
 * Detector ambiente × sopro, para a tela ao vivo. Não diz se a pessoa bebeu, só
 * se alguém soprou no sensor; quem decide a classe é o modelo.
 *
 * A regra é a MESMA do servidor do modelo (`services/mq3mqtt/deteccao.py`), para
 * todo sopro que a tela pinta de rosa ser classificado:
 *
 * - sopro é a umidade subir `subidaUmidade` pontos sobre a **mínima** dos últimos
 *   15 s, por duas leituras seguidas (o ar expirado umedece o ar; só gás subindo,
 *   como perfume ou álcool no ar, não é sopro);
 * - vale a **subida**, não o nível: com o ambiente a 70%+ ou a umidade ainda alta
 *   do sopro anterior, o sopro seguinte também é visto;
 * - depois de um sopro, `refratarioMs` sem procurar outro.
 *
 * A **linha de base** é a mediana da calibração (os primeiros `esperaInicialMs` da
 * rodada) e fica fixa: não aprende os sopros nem a umidade que eles deixam no ar.
 * Ela serve para a variação mostrada na tela e para dizer quando os sensores
 * voltaram ao ambiente. Rodada nova (ou a placa reiniciada) calibra de novo.
 *
 * O `ppm` do firmware não entra na decisão (AGENTS.md); a base guarda o ppm só
 * para a tela mostrar a variação. Os números são HIPÓTESE, conferidos nas sessões
 * reais (`detector.test.ts`), e devem ser revistos com sessões novas.
 */

export interface Amostra {
  t_ms: number
  umid: number | null
  mq135: number | null
  mq3: number | null
  /** Só para exibir; não entra na decisão. */
  ppm: number | null
}

export interface Base {
  umid: number | null
  mq135: number | null
  mq3: number | null
  ppm: number | null
}

export type EstadoSopro = 'calibrando' | 'ambiente' | 'sopro' | 'recuperando'

export interface Limiares {
  /** Pontos de umidade acima da mínima recente para contar como sopro. */
  subidaUmidade: number
  /** Leituras seguidas acima para confirmar o sopro, e perto da base para confirmar a volta. */
  confirmar: number
  /** "Ar de antes": a janela da mínima de umidade. */
  janelaAntesMs: number
  /** Calibração: a base é a mediana deste começo da rodada. */
  esperaInicialMs: number
  /** Leituras mínimas no "ar de antes" para comparar. */
  minLeiturasAntes: number
  /** Depois de um sopro, sem procurar outro (é também quanto dura o rosa). */
  refratarioMs: number
  /** Umidade até esta distância da base: os sensores voltaram ao ambiente. */
  toleranciaUmidade: number
  /** Se não volta à base nesse tempo, sai de "recuperando" (a base não muda). */
  recuperacaoMaxMs: number
}

/** Os mesmos números de `services/mq3mqtt/deteccao.py`. */
export const LIMIARES: Limiares = {
  subidaUmidade: 3,
  confirmar: 2,
  janelaAntesMs: 15_000,
  esperaInicialMs: 10_000,
  minLeiturasAntes: 3,
  refratarioMs: 12_000,
  toleranciaUmidade: 3,
  recuperacaoMaxMs: 120_000,
}

export interface Detector {
  estado: EstadoSopro
  /** t_ms em que entrou no estado atual. */
  desdeMs: number
  /** Linha de base da calibração; `null` enquanto calibra. */
  base: Base | null
  /** Leituras da calibração. */
  calibracao: Amostra[]
  /** "Ar de antes" (últimos 15 s, sem as leituras acima dele). */
  antes: Amostra[]
  primeiraMs: number | null
  ultimaMs: number | null
  /** Leituras seguidas acima do ar de antes. */
  acima: number
  /** Até quando não procura outro sopro; `null` fora do refratário. */
  refratarioAteMs: number | null
  /** Em "recuperando": leituras seguidas perto da base. */
  perto: number
}

/** Detector no começo de uma rodada: calibrando, sem base. */
export function novoDetector(): Detector {
  return {
    estado: 'calibrando', desdeMs: 0, base: null, calibracao: [], antes: [],
    primeiraMs: null, ultimaMs: null, acima: 0, refratarioAteMs: null, perto: 0,
  }
}

function mediana(valores: (number | null)[]): number | null {
  const v = valores.filter((x): x is number => x !== null).sort((a, b) => a - b)
  if (v.length === 0) return null
  const meio = Math.floor(v.length / 2)
  return v.length % 2 ? v[meio] : (v[meio - 1] + v[meio]) / 2
}

function baseDe(amostras: Amostra[]): Base {
  return {
    umid: mediana(amostras.map((a) => a.umid)),
    mq135: mediana(amostras.map((a) => a.mq135)),
    mq3: mediana(amostras.map((a) => a.mq3)),
    ppm: mediana(amostras.map((a) => a.ppm)),
  }
}

const trocar = (d: Detector, estado: EstadoSopro, t_ms: number): Detector =>
  d.estado === estado ? d : { ...d, estado, desdeMs: t_ms, perto: 0 }

/**
 * A regra do servidor: devolve o detector e se esta leitura confirmou um sopro.
 * Igual a `DetectorDeSopro.receber` em `services/mq3mqtt/deteccao.py`.
 */
function procurarSopro(d: Detector, a: Amostra, l: Limiares): [Detector, boolean] {
  let antes = d.antes
  let refratarioAteMs = d.refratarioAteMs
  if (refratarioAteMs !== null) {
    if (a.t_ms < refratarioAteMs) return [d, false]
    refratarioAteMs = null
    antes = []
  }
  antes = antes.filter((x) => x.t_ms > a.t_ms - l.janelaAntesMs)
  const umidades = antes.map((x) => x.umid).filter((x): x is number => x !== null)
  const pronto = a.t_ms - (d.primeiraMs ?? a.t_ms) >= l.esperaInicialMs && antes.length >= l.minLeiturasAntes
  const subiu = pronto && a.umid !== null && umidades.length > 0 && a.umid - Math.min(...umidades) >= l.subidaUmidade
  if (subiu) {
    const acima = d.acima + 1
    if (acima >= l.confirmar) return [{ ...d, antes, acima: 0, refratarioAteMs: a.t_ms + l.refratarioMs }, true]
    return [{ ...d, antes, acima, refratarioAteMs }, false] // a leitura acima não entra no "ar de antes"
  }
  return [{ ...d, antes: [...antes, a], acima: 0, refratarioAteMs }, false]
}

/** Avança o detector com uma leitura nova. Não altera o detector recebido. */
export function passo(anterior: Detector, a: Amostra, l: Limiares = LIMIARES): Detector {
  if (anterior.ultimaMs !== null && a.t_ms <= anterior.ultimaMs) return anterior // repetida ou fora de ordem
  const primeiraMs = anterior.primeiraMs ?? a.t_ms
  let d: Detector = { ...anterior, primeiraMs, ultimaMs: a.t_ms, desdeMs: anterior.ultimaMs === null ? a.t_ms : anterior.desdeMs }

  if (d.estado === 'calibrando') {
    const calibracao = [...d.calibracao, a]
    d = { ...d, calibracao }
    if (a.t_ms - primeiraMs >= l.esperaInicialMs) d = { ...trocar(d, 'ambiente', a.t_ms), base: baseDe(calibracao) }
  }

  const [depois, soprou] = procurarSopro(d, a, l)
  d = depois
  if (soprou) return { ...d, estado: 'sopro', desdeMs: a.t_ms, perto: 0 }
  // o rosa dura o refratário: quando ele acaba, os sensores estão voltando
  if (d.estado === 'sopro' && d.refratarioAteMs === null) return trocar(d, 'recuperando', a.t_ms)

  if (d.estado === 'recuperando') {
    const baseUmid = d.base?.umid ?? null
    const voltou = a.umid === null || baseUmid === null || a.umid - baseUmid <= l.toleranciaUmidade
    const perto = voltou ? d.perto + 1 : 0
    if (perto >= l.confirmar || a.t_ms - d.desdeMs >= l.recuperacaoMaxMs) return trocar(d, 'ambiente', a.t_ms)
    return { ...d, perto }
  }
  return d
}

/** Roda o detector sobre uma série inteira; devolve o detector depois de cada leitura. */
export function detectar(amostras: Amostra[], l: Limiares = LIMIARES): Detector[] {
  const saida: Detector[] = []
  let d = novoDetector()
  for (const a of amostras) {
    d = passo(d, a, l)
    saida.push(d)
  }
  return saida
}
