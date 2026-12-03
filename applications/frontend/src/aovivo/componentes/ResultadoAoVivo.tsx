import { rotuloTempo } from '../../graficos/aoVivo'
import { formatarProbabilidade, textoDaClassificacao } from '../../modelo/textos'
import type { Resultado } from '../mensagens'
import './aovivo.css'

/**
 * Linha curta com o último resultado do modelo de ML. A classe em destaque, com
 * o alerta e as probabilidades, fica no card principal (`CartaoEstado`); esta
 * linha guarda o resultado depois que o card volta para a estimativa da tela.
 */
export function ResultadoAoVivo({ resultados }: { resultados: Resultado[] }) {
  const ultimo = [...resultados].reverse().find((r) => r.origem !== 'continuo' || r.alerta) ?? resultados.at(-1)
  if (!ultimo) {
    return (
      <p className="aovivo-modelo corpo-sm" aria-live="polite">
        <span className="legenda">Modelo de ML</span>
        <span>Nenhum sopro classificado ainda.</span>
      </p>
    )
  }
  const texto = textoDaClassificacao(ultimo)
  return (
    <p className="aovivo-modelo corpo-sm" data-classe={texto.classe} aria-live="polite">
      <span className="legenda">Modelo de ML · último resultado</span>
      <span>
        <span className="aovivo-modelo-ponto" aria-hidden />
        <strong>{texto.titulo.replace(/\.$/, '')}</strong>
        {ultimo.status === 'classificado' && (
          <span className="mono"> · {formatarProbabilidade(ultimo.prob_sob_efeito)} sob efeito</span>
        )}
        <span className="mono legenda"> · sopro que terminou em {rotuloTempo(ultimo.t_ms / 1000)}</span>
      </span>
    </p>
  )
}
