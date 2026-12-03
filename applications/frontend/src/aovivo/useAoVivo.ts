import mqtt from 'mqtt'
import { useCallback, useEffect, useReducer, useRef, useState } from 'react'
import { estadoInicial, reduzir, type EstadoAoVivo } from './estado'
import { parsearMensagem, TOPICOS, type Mensagem } from './mensagens'

export type Conexao = 'conectando' | 'conectado' | 'sem-broker'

/** WebSocket do broker na mesma origem da página (o Vite ou o nginx encaminham /mqtt). */
export function urlDoBroker(): string {
  const protocolo = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return `${protocolo}://${window.location.host}/mqtt`
}

function redutor(e: EstadoAoVivo, m: Mensagem) {
  return reduzir(e, m, Date.now())
}

/** Assina as leituras ao vivo no broker e reconecta sozinho quando ele cai. */
/** `injetar` entrega uma mensagem sem passar pelo broker (a demonstração sem placa usa). */
export function useAoVivo(url: string = urlDoBroker()): {
  estado: EstadoAoVivo
  conexao: Conexao
  injetar: (m: Mensagem) => void
  /** Publica no broker, se conectado (o streaming de teste manda o resultado para o alerta). */
  publicar: (topico: string, corpo: object) => void
} {
  const [estado, despachar] = useReducer(redutor, undefined, estadoInicial)
  const [conexao, setConexao] = useState<Conexao>('conectando')
  const clienteRef = useRef<mqtt.MqttClient | null>(null)

  useEffect(() => {
    const cliente = mqtt.connect(url, { reconnectPeriod: 2000, connectTimeout: 5000, clean: true })
    clienteRef.current = cliente
    cliente.on('connect', () => {
      setConexao('conectado')
      cliente.subscribe(TOPICOS, { qos: 1 })
    })
    cliente.on('offline', () => setConexao('sem-broker'))
    cliente.on('error', () => setConexao('sem-broker'))
    cliente.on('message', (topico, corpo) => {
      const m = parsearMensagem(topico, corpo.toString())
      if (m) despachar(m)
    })
    return () => {
      clienteRef.current = null
      cliente.end(true)
    }
  }, [url])

  const publicar = useCallback((topico: string, corpo: object) => {
    const cliente = clienteRef.current
    if (cliente?.connected) cliente.publish(topico, JSON.stringify(corpo), { qos: 1 })
  }, [])

  return { estado, conexao, injetar: despachar, publicar }
}
