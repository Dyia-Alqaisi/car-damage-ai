// Optional offline browser checks. Point CLAIMS_PLAYWRIGHT_MODULE at an existing
// Playwright module; this script never downloads a browser or installs packages.
const assert = require('node:assert/strict')
const fs = require('node:fs/promises')
const path = require('node:path')
const { chromium } = require(process.env.CLAIMS_PLAYWRIGHT_MODULE || 'playwright')

const image = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=', 'base64')
const claim = {
  id: 'smoke-claim', status: 'expert_review', created_at: '2026-11-24T00:00:00Z',
  car: { make: 'Toyota', model: 'Yaris', year: 2020, car_class: 'economy', accident_date: '2026-11-23' },
  photos: [{ photo_id: 'p1', url: '/api/v1/claims/smoke-claim/photos/p1', width: 640, height: 480,
    damages: [{ label: 'dent', part: 'door', severity: 'minor', confidence: .9, polygon: [[100, 100], [300, 100], [300, 300], [100, 300]] }] }],
  estimate: { lines: [
    { part: 'door', damages: ['dent'], severity: 'minor', decision: 'repair', cost_low: 40, cost_high: 80, needs_expert_confirmation: true },
    { part: 'mirror', damages: ['crack'], severity: 'n/a', decision: 'expert_review', cost_low: null, cost_high: null },
  ], total_low: 40, total_high: 80, currency: 'JOD', prices_are_demo: true, warnings: ['FakeAssessor: deterministic demo detections, not a trained model.'] },
  review_signals: [{ code: 'duplicate_photo', message: 'Photo p1 resembles a photo in another claim; manual review only.' }],
  model_version: 'fake-v1', pricing_version: 'demo-v1',
}
const token = `e30.${Buffer.from(JSON.stringify({ sub: 'smoke', exp: Math.floor(Date.now() / 1000) + 3600 })).toString('base64url')}.signature`

async function main() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } })
    const errors = []
    const submissionKeys = []
    const patches = []
    let photoRequests = 0
    let pdfRequests = 0
    let expired = false
    page.on('pageerror', error => errors.push(error.message))
    await page.route('**/api/v1/**', async route => {
      const request = route.request()
      const pathname = new URL(request.url()).pathname
      if (pathname.endsWith('/auth/login')) {
        assert.match(request.headers()['content-type'], /application\/x-www-form-urlencoded/)
        const form = new URLSearchParams(request.postData())
        if (form.get('password') !== 'smoke-password') return route.fulfill({ status: 401, json: { detail: 'Incorrect username or password' } })
        return route.fulfill({ json: { access_token: token, role: form.get('username') === 'insurer' ? 'insurer' : 'customer' } })
      }
      assert.equal(request.headers().authorization, `Bearer ${token}`)
      if (expired) return route.fulfill({ status: 401, json: { detail: 'Invalid or expired token' } })
      if (pathname.endsWith('/report.pdf')) {
        pdfRequests++
        return route.fulfill({ contentType: 'application/pdf', body: Buffer.from('%PDF-1.4\n%%EOF') })
      }
      if (pathname.includes('/photos/')) {
        photoRequests++
        return route.fulfill({ contentType: 'image/png', body: image })
      }
      if (request.method() === 'POST') {
        submissionKeys.push(request.headers()['idempotency-key'])
        assert.match(request.headers()['content-type'], /multipart\/form-data; boundary=/)
        const body = request.postDataBuffer().toString('latin1')
        for (const name of ['photos[]', 'car_class', 'make', 'model', 'year', 'accident_date']) assert.ok(body.includes(`name="${name}"`), name)
        assert.ok(body.includes('Toyota'))
        if (submissionKeys.length === 1) return route.abort('failed')
        return route.fulfill({ status: 201, json: claim })
      }
      if (request.method() === 'PATCH') {
        const patch = request.postDataJSON()
        assert.ok(patch.note.trim())
        patches.push(patch)
        claim.status = patch.status
        return route.fulfill({ json: claim })
      }
      return route.fulfill({ json: pathname.endsWith('/claims') ? [claim] : claim })
    })
    const base = process.env.CLAIMS_FRONTEND_URL || 'http://127.0.0.1:5173'
    await page.goto(`${base}/claims`)
    await page.getByRole('heading', { name: 'Sign in' }).waitFor()
    await page.getByLabel('Username').fill('customer')
    await page.getByLabel('Password').fill('wrong')
    await page.getByRole('button', { name: 'Sign in', exact: true }).click()
    await page.getByRole('alert').filter({ hasText: 'Incorrect username or password' }).waitFor()
    await page.getByLabel('Password').fill('smoke-password')
    await page.getByRole('button', { name: 'Sign in', exact: true }).click()
    await page.getByRole('heading', { name: 'Your claims, in one place' }).waitFor()
    await page.reload()
    await page.getByRole('heading', { name: 'Your claims, in one place' }).waitFor()
    await page.getByRole('link', { name: '+ New claim' }).click()
    const upload = page.locator('input[type=file][multiple]')
    await upload.setInputFiles({ name: 'bad.txt', mimeType: 'text/plain', buffer: Buffer.from('invalid') })
    await page.getByRole('alert').filter({ hasText: 'Choose 1–8' }).waitFor()
    await upload.setInputFiles(Array.from({ length: 9 }, (_, i) => ({ name: `${i}.png`, mimeType: 'image/png', buffer: image })))
    assert.equal(await page.locator('.preview').count(), 0)
    await upload.setInputFiles({ name: 'photo.png', mimeType: 'image/png', buffer: image })
    assert.equal(await page.locator('.preview').count(), 1)
    await page.getByLabel('Make', { exact: true }).fill('Toyota')
    await page.getByLabel('Model', { exact: true }).fill('Yaris')
    await page.getByLabel('Year', { exact: true }).fill('2020')
    await page.getByLabel('Accident date', { exact: true }).fill('2026-11-23')
    await page.getByRole('button', { name: 'Submit for assessment' }).click()
    await page.getByRole('alert').filter({ hasText: 'Cannot reach the server' }).waitFor()
    await page.getByRole('button', { name: 'Submit for assessment' }).click()
    await page.getByRole('heading', { name: 'Claim assessment' }).waitFor()
    assert.equal(submissionKeys.length, 2)
    assert.ok(submissionKeys[0])
    assert.equal(submissionKeys[0], submissionKeys[1], 'retry keeps the idempotency key')
    await page.locator('.overlay-frame img').waitFor()
    assert.equal(await page.locator('svg polygon').count(), 1)
    await page.getByText('DEMO PRICES', { exact: true }).waitFor()
    await page.getByText('Unpriced · expert review', { exact: true }).waitFor()
    await page.getByRole('heading', { name: 'Review notes' }).waitFor()
    await page.getByText('Needs expert confirmation', { exact: true }).waitFor()
    assert.match(await page.locator('.total').innerText(), /40\.00.*80\.00/)
    assert.equal(await page.getByText('Repair estimate', { exact: true }).count(), 1)
    assert.equal(await page.getByText('Original server details', { exact: true }).count(), 1)
    assert.equal(await page.locator('.review-notes details').getAttribute('open'), null)
    await page.getByText('Original server details', { exact: true }).click()
    await page.getByText(claim.review_signals[0].message, { exact: true }).waitFor()
    await page.getByText(claim.estimate.warnings[0], { exact: true }).waitFor()
    await page.getByText('Original server details', { exact: true }).click()
    assert.equal(await page.locator('.estimate-table').evaluate(el => el.scrollWidth > el.clientWidth), false)
    assert.equal(await page.getByRole('button', { name: 'Approve', exact: true }).count(), 0)
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false)
    const downloadPromise = page.waitForEvent('download')
    await page.getByRole('button', { name: 'Download PDF' }).click()
    assert.equal((await downloadPromise).suggestedFilename(), 'claim-smoke-claim.pdf')
    await page.getByRole('button', { name: 'العربية' }).click()
    assert.equal(await page.locator('html').getAttribute('dir'), 'rtl')
    await page.getByRole('heading', { name: 'تقييم المطالبة' }).waitFor()
    assert.ok((await page.locator('body').innerText()).includes('انبعاج'))
    assert.doesNotMatch(await page.locator('body').innerText(), /[\u0660-\u0669\u06f0-\u06f9]/)
    assert.match(await page.locator('.total').innerText(), /40\.00.*80\.00/)
    assert.equal(await page.locator('time').innerText(), '2026-11-24')
    await page.getByText('يحتاج تأكيد خبير', { exact: true }).waitFor()
    assert.equal(await page.locator('.estimate-table').evaluate(el => el.scrollWidth > el.clientWidth), false)
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false)
    await fs.mkdir(path.resolve('output/playwright'), { recursive: true })
    await page.screenshot({ path: 'output/playwright/result-ar-mobile.png', fullPage: true })
    await page.getByRole('button', { name: 'English' }).click()
    const mixedLines = claim.estimate.lines
    claim.estimate.lines = [mixedLines[0]]
    await page.reload()
    await page.locator('.total').filter({ hasText: '40.00' }).waitFor()
    assert.equal(await page.locator('.subtotal-note').count(), 0)
    for (const [language, message] of [
      ['en', 'No automatic estimate — sent to expert review'],
      ['ar', 'لا يوجد تقدير آلي — أُحيلت إلى مراجعة خبير'],
    ]) {
      if (language === 'ar') await page.getByRole('button', { name: 'العربية' }).click()
      for (const lines of [[mixedLines[1]], []]) {
        claim.estimate.lines = lines
        claim.estimate.total_low = 0; claim.estimate.total_high = 0
        await page.reload()
        await page.locator('.total').filter({ hasText: message }).waitFor()
        assert.equal(await page.locator('.subtotal-note').count(), 0)
        await page.getByRole('link', { name: language === 'ar' ? 'العودة إلى المطالبات' : 'Back to claims' }).click()
        await page.locator('.claim-total').filter({ hasText: message }).waitFor()
        await page.getByRole('link', { name: /Toyota Yaris/ }).click()
        await page.locator('.total').filter({ hasText: message }).waitFor()
      }
    }
    await page.getByRole('button', { name: 'English' }).click()
    claim.estimate.lines = mixedLines
    claim.estimate.total_low = 40; claim.estimate.total_high = 80
    await page.getByRole('link', { name: 'Back to claims' }).click()
    await page.locator('.claim-summary .subtotal-note').waitFor()
    assert.match(await page.locator('.claim-total').innerText(), /40\.00.*80\.00/)
    await page.getByRole('button', { name: 'Sign out' }).click()
    await page.getByLabel('Username').fill('insurer')
    await page.getByLabel('Password').fill('smoke-password')
    await page.getByRole('button', { name: 'Sign in', exact: true }).click()
    await page.getByRole('heading', { name: 'Claims dashboard' }).waitFor()
    await page.getByRole('link', { name: /Toyota Yaris/ }).click()
    await page.getByRole('button', { name: 'Approve', exact: true }).click()
    assert.equal(patches.length, 0, 'a decision requires a note')
    for (const [name, status] of [['Approve', 'approved'], ['Reject', 'rejected'], ['Send to expert', 'expert_review']]) {
      await page.getByLabel('Review note', { exact: true }).fill(`Checked: ${status}`)
      await page.getByRole('button', { name, exact: true }).click()
      await page.getByText('Decision saved.', { exact: true }).waitFor()
      assert.equal(patches.at(-1).status, status)
    }
    await page.setViewportSize({ width: 1280, height: 900 })
    await page.screenshot({ path: 'output/playwright/result-en-desktop.png', fullPage: true })
    expired = true
    await page.getByRole('link', { name: 'Back to claims' }).click()
    await page.getByRole('heading', { name: 'Sign in' }).waitFor()
    await page.getByText('Your session expired. Please sign in again.').waitFor()
    assert.equal(await page.evaluate(() => sessionStorage.getItem('motor-claims.session.v1')), null)
    assert.equal(pdfRequests, 1)
    assert.ok(photoRequests > 0)
    assert.deepEqual(errors, [])
    console.log('PASS: login, session restore/expiry, uploads + retry, photos/PDF, overlays, priced/mixed/unpriced/empty estimates, confirmation pills, consolidated notes, Latin digits/dates, English/Arabic 390px layout without table overflow, and insurer decisions (mock API).')
  } finally { await browser.close() }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
