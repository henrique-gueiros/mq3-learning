import { rotuloTempo } from '../../graficos/aoVivo'
import { SOPROS_DEMO } from '../demo'
import type { Demonstracao } from '../useDemonstracao'
import './aovivo.css'

const [semAlcool, perfume, comAlcool] = SOPROS_DEMO

/** Streaming de teste sem placa: repete trechos reais da coleta e mostra a classe do modelo real. */
export function ControleDemo({ demo }: { demo: Demonstracao }) {
  return (
    <div className="aovivo-demo">
      <div>
        <p className="legenda">Streaming de dados para teste do front-end.</p>
        <p className="corpo-sm">
          {demo.rodando
            ? `${rotuloTempo(demo.segundos)} de ${rotuloTempo(demo.duracaoS)}. Sopro sem álcool aos ${rotuloTempo(semAlcool.inicio_ms / 1000)}, perfume no ar aos ${rotuloTempo(perfume.inicio_ms / 1000)} e sopro com álcool aos ${rotuloTempo(comAlcool.inicio_ms / 1000)}.`
            : 'Para testar sem a placa: repete trechos reais da coleta, leitura por leitura (um sopro sem álcool, perfume no ar e um sopro com álcool), de arquivos que o modelo não usou no treino. O modelo classifica cada trecho como sem efeito ou sob efeito.'}
        </p>
      </div>
      <button type="button" className="aovivo-demo-botao" onClick={demo.rodando ? demo.parar : demo.iniciar}>
        {demo.rodando ? 'Parar' : 'Iniciar streaming'}
      </button>
    </div>
  )
}
