import { rotuloTempo } from '../../graficos/aoVivo'
import { SOPROS_DEMO } from '../demo'
import type { Demonstracao } from '../useDemonstracao'
import './aovivo.css'

const [semAlcool, perfume, comAlcool] = SOPROS_DEMO

/** Streaming de teste sem placa: toca leituras geradas no navegador e mostra a classe do modelo real. */
export function ControleDemo({ demo }: { demo: Demonstracao }) {
  return (
    <div className="aovivo-demo">
      <div>
        <p className="legenda">Streaming de dados para teste do front-end.</p>
        <p className="corpo-sm">
          {demo.rodando
            ? `${rotuloTempo(demo.segundos)} de ${rotuloTempo(demo.duracaoS)}. Ar parado, sopro sem álcool aos ${semAlcool.inicio_ms / 1000} s, perfume no ar aos ${perfume.inicio_ms / 1000} s e sopro com álcool aos ${comAlcool.inicio_ms / 1000} s.`
            : 'Para testar sem a placa: leituras geradas no navegador, uma por segundo, com ar parado, um sopro sem álcool, perfume no ar e um sopro com álcool. O modelo classifica cada trecho como sem efeito ou sob efeito.'}
        </p>
      </div>
      <button type="button" className="aovivo-demo-botao" onClick={demo.rodando ? demo.parar : demo.iniciar}>
        {demo.rodando ? 'Parar' : 'Iniciar streaming'}
      </button>
    </div>
  )
}
