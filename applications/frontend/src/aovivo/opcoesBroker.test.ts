import { expect, it } from 'vitest'
import { opcoesDoBroker } from './useAoVivo'

it('sem usuário o navegador entra anônimo, como na rede local', () => {
  expect(opcoesDoBroker({ usuario: '', senha: '' })).toEqual({
    reconnectPeriod: 2000,
    connectTimeout: 5000,
    clean: true,
  })
})

it('com usuário manda a senha de leitura da tela', () => {
  expect(opcoesDoBroker({ usuario: 'tela', senha: 'segredo' })).toMatchObject({
    username: 'tela',
    password: 'segredo',
  })
})
