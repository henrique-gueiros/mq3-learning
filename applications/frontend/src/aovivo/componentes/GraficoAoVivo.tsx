import { LineChart } from 'echarts/charts'
import { AxisPointerComponent, GridComponent, MarkAreaComponent, MarkLineComponent, TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import ReactEChartsCore from 'echarts-for-react/lib/core'
import { useMemo } from 'react'
import { opcoesAoVivo } from '../../graficos/aoVivo'
import { semMovimento, useCoresDoTema } from '../../graficos/temaEcharts'
import type { ClasseNoGrafico } from '../destaque'
import type { Base } from '../detector'
import type { Trecho } from '../estado'
import type { Janela } from '../janelas'
import type { Leitura } from '../mensagens'

echarts.use([LineChart, GridComponent, TooltipComponent, AxisPointerComponent, MarkAreaComponent, MarkLineComponent, CanvasRenderer])

/** PPM, MQ-135 e umidade ao vivo, empilhados no mesmo tempo. */
export function GraficoAoVivo({
  leituras,
  base,
  trechos,
  marcadas,
  classes,
  corDaRodada,
}: {
  leituras: Leitura[]
  base: Base | null
  trechos: Trecho[]
  marcadas: Janela[]
  classes: ClasseNoGrafico[]
  corDaRodada?: string
}) {
  const cores = useCoresDoTema(corDaRodada)
  const opcoes = useMemo(
    () => opcoesAoVivo({ leituras, base, trechos, marcadas, classes, cores, animar: !semMovimento() }),
    [leituras, base, trechos, marcadas, classes, cores],
  )
  return (
    <div className="grafico-aovivo" role="img" aria-label="Gráfico ao vivo de PPM, MQ-135 e umidade nos últimos 3 minutos">
      <ReactEChartsCore echarts={echarts} option={opcoes} style={{ height: '100%', width: '100%' }} notMerge={false} lazyUpdate />
    </div>
  )
}
