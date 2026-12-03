import { useCallback, useState } from 'react'
import { useSobrepostas } from '../api/consultas'
import type { CoresGrafico } from '../graficos/aoVivo'
import { GraficoECharts } from '../graficos/GraficoECharts'
import { BALDE_S, fimDoZoom, opcoesSobrepostas, ZOOM_MINIMO_S } from '../graficos/sobrepostas'
import { rotuloSegundos } from '../graficos/comum'
import { Segmentado } from '../componentes/controles'
import { Secao } from '../layout/Secao'
import { useTema } from '../tema/TemaProvider'
import { CartaoGrafico } from './CartaoGrafico'
import type { PropsSecao } from './tipos'

const ALTURA = 560

/** Frente 2B: rodadas sobrepostas (plano, 4.4). */
export function SecaoRodadas({ filtros }: PropsSecao) {
  const { tema } = useTema()
  const sobrepostas = useSobrepostas(filtros)
  const n = sobrepostas.data?.length ?? 0
  // padrão: uma linha por caso; cada rodada fica a um clique, para conferir
  const [modo, setModo] = useState<'resumo' | 'rodadas'>('resumo')
  const resumo = modo === 'resumo'
  const opcoes = useCallback(
    (cores: CoresGrafico, animar: boolean) => opcoesSobrepostas({ dados: sobrepostas.data ?? [], cores, tema, animar, resumo }),
    [sobrepostas.data, tema, resumo],
  )
  return (
    <Secao
      id="rodadas"
      titulo="Todas as rodadas juntas."
      descricao="Por padrão, uma linha por caso: a mediana das rodadas, com a faixa onde fica a metade do meio delas."
    >
      <Segmentado
        rotulo="Mostrar"
        valor={modo}
        aoMudar={setModo}
        opcoes={[
          { valor: 'resumo', rotulo: 'Resumo por caso' },
          { valor: 'rodadas', rotulo: 'Cada rodada' },
        ]}
      />
      <CartaoGrafico
        titulo="Todas as rodadas sobrepostas"
        descricao={`${
          resumo
            ? `Linha: mediana das rodadas de cada caso (${n} no total), a cada ${BALDE_S} s desde a primeira leitura, só onde pelo menos duas rodadas têm leitura. Faixa: do 1º ao 3º quartil.`
            : 'Umidade, MQ-135 e PPM de cada rodada desde a primeira leitura, coloridos pelo caso.'
        } Mostra até ${rotuloSegundos(resumo ? ZOOM_MINIMO_S : fimDoZoom(sobrepostas.data ?? []))}; arraste a barra de baixo para ver o resto. O PPM é calculado pelo firmware e só aparece aqui, não decide nada.`}
        consulta={sobrepostas}
        vazio={n === 0 ? 'Sem leituras para os filtros escolhidos.' : undefined}
        altura={ALTURA}
      >
        <GraficoECharts opcoes={opcoes} rotulo={resumo ? `Mediana e quartis por caso de ${n} rodadas: umidade, MQ-135 e PPM ao longo do tempo` : `${n} rodadas sobrepostas: umidade, MQ-135 e PPM ao longo do tempo`} altura={ALTURA} />
      </CartaoGrafico>
    </Secao>
  )
}
