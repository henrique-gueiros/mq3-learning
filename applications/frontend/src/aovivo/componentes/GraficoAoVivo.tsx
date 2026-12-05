import { LineChart } from 'echarts/charts'
import {
  AxisPointerComponent,
  DataZoomComponent,
  GridComponent,
  MarkAreaComponent,
  MarkLineComponent,
  TooltipComponent,
} from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import ReactEChartsCore from 'echarts-for-react/lib/core'
import { useLayoutEffect, useMemo, useRef, useState } from 'react'
import { JANELA_GRAFICO_S, opcoesAoVivo, segueAoVivo } from '../../graficos/aoVivo'
import { semMovimento, useCoresDoTema } from '../../graficos/temaEcharts'
import type { ClasseNoGrafico } from '../destaque'
import type { Base } from '../detector'
import type { Trecho } from '../estado'
import type { Janela } from '../janelas'
import type { Leitura } from '../mensagens'

echarts.use([
  LineChart,
  GridComponent,
  TooltipComponent,
  AxisPointerComponent,
  DataZoomComponent,
  MarkAreaComponent,
  MarkLineComponent,
  CanvasRenderer,
])

/**
 * PPM, MQ-135 e umidade ao vivo, empilhados no mesmo tempo. Arrastando (ou
 * pela barra de baixo) dá para voltar no histórico; enquanto ninguém mexe, o
 * gráfico segue os últimos 3 min.
 */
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
  const grafico = useRef<ReactEChartsCore>(null)
  // null: segue o ao vivo; [início, fim] em s: a janela que o usuário escolheu
  const [visivel, setVisivel] = useState<[number, number] | null>(null)
  // largura do zoom enquanto segue o ao vivo (a roda do mouse ou a pinça mudam)
  const [largura, setLargura] = useState(JANELA_GRAFICO_S)
  // o echarts-for-react registra o evento uma vez só: o handler lê a última leitura por ref
  const ultimo = useRef(0)
  const ultimoS = leituras.length ? leituras[leituras.length - 1].t_ms / 1000 : 0
  useLayoutEffect(() => {
    ultimo.current = ultimoS
  }, [ultimoS])
  const opcoes = useMemo(
    // arrastando, sem animação: a linha não "corre" enquanto a pessoa olha o passado
    () => opcoesAoVivo({
      leituras, base, trechos, marcadas, classes, cores, animar: !visivel && !semMovimento(), visivel, larguraAoVivo: largura,
    }),
    [leituras, base, trechos, marcadas, classes, cores, visivel, largura],
  )
  const eventos = useMemo(
    () => ({
      datazoom: () => {
        const zoom = grafico.current?.getEchartsInstance().getOption().dataZoom as { startValue?: number; endValue?: number }[] | undefined
        const atual = zoom?.[0]
        if (atual?.startValue === undefined || atual.endValue === undefined) return
        const fim = Math.max(ultimo.current, JANELA_GRAFICO_S)
        if (segueAoVivo(atual.endValue, fim)) {
          setLargura(atual.endValue - atual.startValue)
          setVisivel(null)
        } else {
          setVisivel([atual.startValue, atual.endValue])
        }
      },
    }),
    [],
  )
  return (
    <div className="grafico-aovivo-caixa">
      {visivel && (
        <button type="button" className="aovivo-demo-botao grafico-aovivo-voltar" onClick={() => setVisivel(null)}>
          Voltar ao ao vivo
        </button>
      )}
      <div className="grafico-aovivo" role="img" aria-label="Gráfico ao vivo de PPM, MQ-135 e umidade; arraste para ver o histórico">
        <ReactEChartsCore
          ref={grafico}
          echarts={echarts}
          option={opcoes}
          style={{ height: '100%', width: '100%' }}
          notMerge={false}
          lazyUpdate
          onEvents={eventos}
        />
      </div>
    </div>
  )
}
