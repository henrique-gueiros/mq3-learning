import { expect, test } from '@playwright/test'
import { BrokerFalso } from './brokerFalso'

// Celular (390 px, a largura conferida no AGENTS.md): nada pode alargar a página.
test.use({ viewport: { width: 390, height: 844 } })

for (const rota of ['/', '/modelo']) {
  test(`${rota} cabe na largura do celular, sem rolagem lateral`, async ({ page }) => {
    await new BrokerFalso().instalar(page)
    await page.route('**/api/**', (r) => r.fulfill({ status: 404, json: { detail: 'sem API no e2e' } }))
    await page.goto(rota)
    await expect(page.getByRole('banner')).toBeVisible()
    const larguras = await page.evaluate(() => ({
      pagina: document.documentElement.scrollWidth,
      tela: document.documentElement.clientWidth,
    }))
    expect(larguras.pagina).toBeLessThanOrEqual(larguras.tela)
  })
}
