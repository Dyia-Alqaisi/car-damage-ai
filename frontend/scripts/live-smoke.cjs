// Run only against a disposable local backend, with its storage inside frontend/.
const assert = require('node:assert/strict')
const { chromium } = require(process.env.CLAIMS_PLAYWRIGHT_MODULE || 'playwright')

async function main() {
  const password = process.env.CLAIMS_SMOKE_PASSWORD
  const customer = process.env.CLAIMS_SMOKE_CUSTOMER
  const insurer = process.env.CLAIMS_SMOKE_INSURER
  assert.ok(password && customer && insurer, 'Set CLAIMS_SMOKE_PASSWORD, CLAIMS_SMOKE_CUSTOMER and CLAIMS_SMOKE_INSURER for disposable accounts')
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } })
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    // Forward requests to an isolated backend port without changing Vite's required proxy.
    const apiBase = process.env.CLAIMS_SMOKE_API || 'http://127.0.0.1:8019'
    await page.route('**/api/v1/**', async route => {
      const source = new URL(route.request().url())
      const response = await route.fetch({ url: apiBase + source.pathname + source.search })
      await route.fulfill({ response })
    })
    const base = process.env.CLAIMS_FRONTEND_URL || 'http://127.0.0.1:5173'
    await page.goto(base)
    async function login(username) {
      await page.getByLabel('Username').fill(username)
      await page.getByLabel('Password').fill(password)
      await page.getByRole('button', { name: 'Sign in', exact: true }).click()
    }
    await login(customer)
    await page.getByRole('link', { name: '+ New claim' }).click()
    const image = await page.evaluate(() => {
      const canvas = document.createElement('canvas')
      canvas.width = 640; canvas.height = 480
      const context = canvas.getContext('2d')
      context.fillStyle = '#ddd'; context.fillRect(0, 0, 640, 480)
      return canvas.toDataURL('image/png').split(',')[1]
    })
    await page.locator('input[type=file][multiple]').setInputFiles({ name: 'smoke.png', mimeType: 'image/png', buffer: Buffer.from(image, 'base64') })
    await page.getByLabel('Make', { exact: true }).fill('Toyota')
    await page.getByLabel('Model', { exact: true }).fill('Yaris')
    await page.getByLabel('Year', { exact: true }).fill('2020')
    await page.getByLabel('Accident date', { exact: true }).fill('2026-11-23')
    await page.getByRole('button', { name: 'Submit for assessment' }).click()
    await page.getByRole('heading', { name: 'Claim assessment' }).waitFor()
    const claimPath = new URL(page.url()).pathname
    await page.getByText('DEMO PRICES', { exact: true }).waitFor()
    await page.locator('.overlay-frame img').waitFor()
    assert.ok(await page.locator('svg polygon').count() > 0)
    assert.equal(await page.locator('.overlay-frame img').evaluate(image => image.complete && image.naturalWidth === 640), true)
    const pendingDownload = page.waitForEvent('download')
    await page.getByRole('button', { name: 'Download PDF' }).click()
    const download = await pendingDownload
    const stream = await download.createReadStream()
    const chunks = []
    for await (const chunk of stream) chunks.push(chunk)
    assert.equal(Buffer.concat(chunks).subarray(0, 5).toString(), '%PDF-')
    await page.getByRole('button', { name: 'Sign out' }).click()
    await login(insurer)
    await page.getByRole('heading', { name: 'Claims dashboard' }).waitFor()
    await page.goto(base + claimPath)
    await page.getByLabel('Review note', { exact: true }).fill('Isolated frontend integration smoke check.')
    await page.getByRole('button', { name: 'Approve', exact: true }).click()
    await page.getByText('Decision saved.', { exact: true }).waitFor()
    await page.reload()
    await page.locator('.pill.approved').waitFor()
    await page.getByRole('button', { name: 'العربية' }).click()
    await page.getByRole('heading', { name: 'تقييم المطالبة' }).waitFor()
    assert.equal(await page.locator('html').getAttribute('dir'), 'rtl')
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false)
    assert.deepEqual(errors, [])
    console.log('PASS: actual FastAPI login → multipart claim → FakeAssessor result/polygons → protected photo → valid PDF → insurer approval persisted after reload → Arabic RTL.')
  } finally { await browser.close() }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
