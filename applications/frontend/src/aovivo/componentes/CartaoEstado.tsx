import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { rotuloTempo } from '../../graficos/aoVivo'
import { formatarProbabilidade, textoDaClassificacao } from '../../modelo/textos'
import type { EstadoSopro } from '../detector'
import type { Resultado } from '../mensagens'
import './aovivo.css'

const TEXTOS: Record<EstadoSopro, { titulo: string; detalhe: string }> = {
  calibrando: { titulo: 'Calibrando.', detalhe: 'Medindo o ar do ambiente para a linha de base.' },
  ambiente: { titulo: 'Ambiente.', detalhe: 'Nenhum sopro no sensor.' },
  sopro: { titulo: 'Sopro detectado.', detalhe: 'Umidade e gás subiram juntos.' },
  recuperando: { titulo: 'Recuperando.', detalhe: 'Os sensores estão voltando à linha de base.' },
}

const TEXTO_ESPERA = { titulo: 'Sopro detectado.', detalhe: 'O modelo de ML está classificando este sopro.' }

// o gradiente da marca "respira" no sopro: é o único destaque da tela
const BRILHO: Record<EstadoSopro, number> = { calibrando: 0, ambiente: 0, sopro: 1, recuperando: 0.35 }

/**
 * O estado em letra grande. Quando chega a classe do modelo de ML (`modelo`),
 * ela toma o lugar da estimativa da tela por um tempo, com o alerta se for sob efeito.
 */
export function CartaoEstado({
  estado,
  segundosNoEstado,
  temDados,
  modelo = null,
  aguardando = null,
}: {
  estado: EstadoSopro
  segundosNoEstado: number
  temDados: boolean
  modelo?: Resultado | null
  /** Sopro marcado que terminou e ainda espera a classe do modelo. */
  aguardando?: { inicio_ms: number; fim_ms: number } | null
}) {
  const reduzir = useReducedMotion()
  const classe = modelo ? textoDaClassificacao(modelo) : null
  const espera = !classe && aguardando && estado !== 'sopro' ? aguardando : null
  const texto = classe ?? (espera ? TEXTO_ESPERA : temDados ? TEXTOS[estado] : { titulo: 'Aguardando a placa.', detalhe: 'Nenhuma leitura chegou ainda.' })
  const chave = classe && modelo ? `modelo-${classe.classe}-${modelo.t_ms}` : espera ? `espera-${espera.fim_ms}` : temDados ? estado : 'sem-dados'
  const alerta = classe?.classe === 'sob_efeito'

  return (
    <div className="estado" data-estado={classe ? `modelo-${classe.classe}` : chave}>
      <motion.div
        className="estado-brilho"
        aria-hidden
        initial={false}
        animate={{ opacity: classe ? (alerta ? 1 : 0.35) : temDados ? BRILHO[estado] : 0, scale: estado === 'sopro' && !reduzir ? [1, 1.08, 1] : 1 }}
        transition={{
          opacity: { duration: 0.6, ease: [0.23, 1, 0.32, 1] },
          scale: { duration: 2.4, repeat: estado === 'sopro' ? Infinity : 0, ease: 'easeInOut' },
        }}
      />
      <div className="estado-conteudo" aria-live="polite">
        <AnimatePresence mode="popLayout" initial={false}>
          <motion.div
            key={chave}
            className="estado-texto"
            initial={reduzir ? { opacity: 0 } : { opacity: 0, y: 12, filter: 'blur(4px)' }}
            animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
            exit={reduzir ? { opacity: 0 } : { opacity: 0, y: -12, filter: 'blur(4px)' }}
            transition={{ duration: 0.32, ease: [0.23, 1, 0.32, 1] }}
          >
            {alerta && <p className="estado-alerta">Alerta de detecção.</p>}
            <h3 className="display-xl">{texto.titulo}</h3>
            <p className="corpo-lg">{texto.detalhe}</p>
          </motion.div>
        </AnimatePresence>
        <div className="estado-rodape">
          {modelo ? (
            <>
              {modelo.status === 'classificado' && (
                <span className="mono legenda">
                  sob efeito {formatarProbabilidade(modelo.prob_sob_efeito)} · sem efeito {formatarProbabilidade(modelo.prob_sem_efeito)}
                </span>
              )}
              <span className="legenda">
                Classe do modelo de ML para o sopro que terminou em {rotuloTempo(modelo.t_ms / 1000)}.
              </span>
            </>
          ) : espera ? (
            <span className="legenda">Sopro marcado que terminou em {rotuloTempo(espera.fim_ms / 1000)}; a classe aparece aqui quando o modelo terminar.</span>
          ) : (
            <>
              {temDados && <span className="mono legenda">há {rotuloTempo(segundosNoEstado)}</span>}
              <span className="legenda">Estimativa da tela a partir da umidade e do gás; não é o modelo de ML.</span>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
