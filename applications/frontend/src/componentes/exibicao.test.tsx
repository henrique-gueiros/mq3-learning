import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { SeloPlaca, Stat } from './exibicao'

describe('Stat', () => {
  it('mostra rótulo, valor, unidade e variação', () => {
    render(<Stat rotulo="Umidade" valor={61.25} casas={1} unidade="%" variacao={12.4} />)
    expect(screen.getByText('Umidade')).toBeInTheDocument()
    expect(screen.getByText('61,3')).toBeInTheDocument()
    expect(screen.getByText(/\+12,4%/)).toBeInTheDocument()
  })

  it('variação para cima: seta para cima e sentido "sobe"; para baixo: seta para baixo', () => {
    const { container, rerender } = render(<Stat rotulo="PPM" valor={1} variacao={12.4} />)
    let v = container.querySelector('.stat-variacao')!
    expect(v.getAttribute('data-sentido')).toBe('sobe')
    expect(v.textContent).toContain('▲')
    rerender(<Stat rotulo="PPM" valor={1} variacao={-8} />)
    v = container.querySelector('.stat-variacao')!
    expect(v.getAttribute('data-sentido')).toBe('desce')
    expect(v.textContent).toContain('▼')
    rerender(<Stat rotulo="PPM" valor={1} variacao={0.01} />)
    expect(container.querySelector('.stat-variacao')!.hasAttribute('data-sentido')).toBe(false)
  })

  it('sem valor mostra traço', () => {
    render(<Stat rotulo="PPM" valor={null} />)
    expect(screen.getByText('—')).toBeInTheDocument()
  })
})

describe('SeloPlaca', () => {
  it.each([
    ['recebendo', 'Recebendo'],
    ['parada', 'Sem leituras'],
    ['offline', 'Placa offline'],
    ['aguardando', 'Aguardando placa'],
    ['sem-broker', 'Sem conexão'],
  ] as const)('estado %s', (estado, texto) => {
    render(<SeloPlaca estado={estado} />)
    expect(screen.getByRole('status')).toHaveTextContent(texto)
  })
})
