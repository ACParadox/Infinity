import {expect, test} from '@playwright/test'
import type {Page} from '@playwright/test'
import {mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {resolve, join} from 'node:path'
import {tmpdir} from 'node:os'
import {randomUUID} from 'node:crypto'

async function create(page: Page, name: string, faction: string, url = '/') {
  await page.goto(url)
  await page.getByRole('button', {name: '+ New list', exact: true}).click()
  const dialog = page.getByRole('dialog')
  await dialog.getByLabel('List name').fill(name)
  await dialog.getByLabel('Faction').selectOption(faction)
  await dialog.getByRole('button', {name: 'Create list', exact: true}).click()
  await expect(page.getByRole('heading', {name, exact: true})).toBeVisible()
}

async function apply(page: Page) {
  const dialog = page.getByRole('dialog')
  await expect(dialog).toBeVisible()
  await dialog.getByRole('button', {name: 'Apply change', exact: true}).click()
  await expect(dialog).toHaveCount(0)
}

async function catalog(page: Page, id: string, formation?: string, group = 1, optIn = false) {
  const panel = page.getByRole('complementary', {name: 'Candidate selection'})
  await panel.getByRole('button', {name: 'Catalog', exact: true}).click()
  await panel.getByLabel('Category', {exact: true}).selectOption('')
  await panel.getByLabel('Group', {exact: true}).selectOption(String(group))
  await panel.getByLabel('Key unit').selectOption('')
  await panel.getByRole('button', {name: 'All', exact: true}).click()
  await panel.getByRole('checkbox', {name: 'Conditional & tentative'}).setChecked(optIn)
  await panel.getByLabel('Search', {exact: true}).fill(id)
  const card = panel.locator('article.candidate').filter({has: page.getByText(new RegExp('^' + id + '(?:\\s*·.*)?$'))})
  const choice = formation
    ? card.getByRole('button', {name: new RegExp('^' + formation + ' ·', 'i')}).first()
    : card.locator('.choice-list button').first()
  await choice.click()
  await apply(page)
}

async function manual(page: Page, id: string, group = 1) {
  const panel = page.getByRole('complementary', {name: 'Candidate selection'})
  await panel.getByRole('button', {name: 'Manual', exact: true}).click()
  await panel.getByLabel('Category', {exact: true}).selectOption('')
  await panel.getByLabel('Group', {exact: true}).selectOption(String(group))
  await panel.getByLabel('Key unit').selectOption('')
  await panel.getByLabel('Search', {exact: true}).fill(id)
  await panel.getByRole('button', {name: /^Preview ·/}).first().click()
  await apply(page)
}

async function proof(page: Page, name: string) {
  if (process.env.INFINITY_TEST_PROOFS !== '1') return
  await expect(page.locator('.busy')).toHaveCount(0)
  await expect(page.getByText('Checking availability…', {exact: true})).toHaveCount(0)
  await mkdir('../.local/browser-proof', {recursive: true})
  await page.screenshot({path: '../.local/browser-proof/' + name + '.png', fullPage: true})
  const downloadPromise = page.waitForEvent('download')
  await page.getByRole('button', {name: 'Export JSON', exact: true}).click()
  const download = await downloadPromise
  await download.saveAs('../.local/browser-proof/' + name + '.json')
}

test('Military Orders builds and reopens a complete 298-point list', async ({page}) => {
  await create(page, 'Military Orders · 298', '103')
  await expect(page.locator('input[type=file]')).toBeHidden()
  await manual(page, '103/50/1/1/1')
  await catalog(page, 'MO-CH-01:base')
  const infrastructure = page.locator('[data-block="MO-CH-01"]')
  await infrastructure.locator('.member summary').filter({hasText: 'MULEBOT'}).first().click()
  await infrastructure.getByRole('button', {name: 'Move to Group 2', exact: true}).click()
  await infrastructure.getByRole('button', {name: 'Preview transfer'}).click()
  await apply(page)
  await expect(page.getByRole('region', {name: 'Combat Group 2'}).getByText('MULEBOT', {exact: false}).first()).toBeVisible()
  await catalog(page, 'MO-FT-11:base', 'Haris')
  const joan = page.locator('[data-block="MO-FT-11"]')
  await expect(joan.getByText('Referenced', {exact: false})).toBeVisible()
  await joan.getByText('Fireteam options', {exact: true}).click()
  await joan.getByLabel('Formation', {exact: true}).selectOption('ft-mo-03/core')
  await joan.getByRole('button', {name: 'Preview formation'}).click()
  await apply(page)
  await expect(joan.getByText('Core · FT2', {exact: true})).toBeVisible()
  await joan.getByLabel('Formation', {exact: true}).selectOption('ft-mo-03/haris')
  await joan.getByRole('button', {name: 'Preview formation'}).click()
  await apply(page)
  await catalog(page, 'MO-FT-01:base', 'Core')
  const core = page.locator('[data-block="MO-FT-01"]')
  await core.getByText('Fireteam options', {exact: true}).click()
  await page.getByRole('button', {name: 'Suggest next Core member'}).click()
  await expect(page.getByRole('dialog', {name: 'Core member suggestions'})).toBeVisible()
  await page.getByRole('dialog').getByRole('button', {name: 'Cancel', exact: true}).click()
  await manual(page, '103/33/1/1/3', 2)
  await manual(page, '103/35/1/1/2', 2)
  await manual(page, '103/16/1/1/1', 2)
  await expect(page.getByTestId('points')).toHaveText('298 / 300')
  await expect(page.getByTestId('validation-status')).toHaveText('Ready')
  await page.reload()
  await expect(page.getByTestId('points')).toHaveText('298 / 300')
  await page.getByRole('button', {name: 'Check complete list'}).click()
  await expect(page.getByTestId('validation-status')).toHaveText('Ready')
  await proof(page, 'military-orders')
})

test('Kestrel builds a complete list and applies a curated Pathfinder swap', async ({page}) => {
  await create(page, 'Kestrel · 295', '107')
  await catalog(page, 'KES-CH-02:base')
  await catalog(page, 'KES-CM-01:base', 'Duo')
  await manual(page, '107/33/1/1/1', 2)
  await expect(page.getByText('Tag engineer', {exact: true})).toBeVisible()
  await expect(page.getByText('Tag techbee', {exact: true})).toBeVisible()
  const panel = page.getByRole('complementary', {name: 'Candidate selection'})
  await panel.getByRole('button', {name: 'Catalog', exact: true}).click()
  await panel.getByRole('checkbox', {name: 'Conditional & tentative'}).check()
  await panel.getByLabel('Search', {exact: true}).fill('KES-SG-07')
  await expect(panel.getByText(/KES-SG-07:drummer-hrmc/)).toBeVisible()
  await panel.getByLabel('Search', {exact: true}).fill('KES-SG-06')
  await expect(panel.getByText(/KES-SG-06:/).first()).toBeVisible()
  await catalog(page, 'KES-PG-02:base', 'Duo')
  const griffin = page.locator('[data-block="KES-PG-02"]')
  await griffin.getByText('Fireteam options', {exact: true}).click()
  await expect(griffin.getByLabel('Formation', {exact: true}).locator('option[value="fennecs/duo"]')).toHaveCount(0)
  await griffin.getByLabel('Formation', {exact: true}).selectOption('fennecs/core')
  await griffin.getByRole('button', {name: 'Preview formation'}).click()
  await expect(page.getByRole('dialog').getByRole('button', {name: 'Apply change'})).toBeDisabled()
  await page.getByRole('dialog').getByRole('button', {name: 'Cancel', exact: true}).click()
  await catalog(page, 'KES-PG-08:base', 'Duo')
  const hetkari = page.locator('[data-block="KES-PG-08"]')
  await hetkari.locator('.member summary').filter({hasText: 'PATHFINDER'}).click()
  await hetkari.getByRole('button', {name: 'Slight downgrade'}).click()
  const modal = page.getByRole('dialog', {name: 'Curated budget adjustments'})
  await expect(modal.getByText('-3', {exact: true})).toBeVisible()
  await apply(page)
  await manual(page, '107/1651/1/1/1', 2)
  await expect(page.getByTestId('points')).toHaveText('295 / 300')
  const squalos = page.getByRole('region', {name: 'Combat Group 2'}).locator('.member').filter({hasText: 'SQUALO'})
  await squalos.locator('summary').click()
  await expect(squalos.getByText('1× CRABBOT (Ancillary)', {exact: true})).toBeVisible()
  await page.getByRole('button', {name: 'Check complete list'}).click()
  await expect(page.getByTestId('validation-status')).toHaveText('Ready')
  await page.getByRole('button', {name: 'Undo', exact: true}).click()
  await expect(page.getByTestId('points')).toHaveText('240 / 300')
  await page.getByRole('button', {name: 'Redo', exact: true}).click()
  await expect(page.getByTestId('points')).toHaveText('295 / 300')
  await proof(page, 'kestrel')
})

test('a curated Joan CoC team stays separate from Command and supports explicit repair', async ({page}) => {
  await create(page, 'Joan CoC and protected command', '103')
  await catalog(page, 'MO-FT-11:base:coc-2', 'Haris', 1, true)
  await expect(page.getByTestId('validation-status')).toHaveText('Incomplete')
  await expect(page.getByRole('region', {name: 'Army workspace'}).getByText('WARCOR', {exact: true})).toHaveCount(0)
  await catalog(page, 'MO-FT-149:base', 'Duo')
  await expect(page.getByTestId('validation-status')).toHaveText('Ready')
  await catalog(page, 'MO-FT-01:base', 'Core')
  const core = page.locator('[data-block="MO-FT-01"]')
  await core.getByText('Block actions', {exact: true}).click()
  await core.getByRole('button', {name: 'Edit curated variants'}).click()
  await page.getByRole('button', {name: 'Load variant previews'}).click()
  const modifier = page.getByRole('dialog').getByLabel('Choose explicit change')
  const expansion = await modifier.locator('option').filter({hasText: 'Standard + 1 Crosiers'}).getAttribute('value')
  await modifier.selectOption(expansion!)
  await apply(page)
  await expect(core.getByText('Core · FT4', {exact: true})).toBeVisible()
  await core.locator('.member summary').filter({hasText: 'CROSIER'}).last().click()
  await core.getByRole('button', {name: 'Remove from army'}).click()
  const repairs = page.getByRole('dialog').getByLabel('Choose explicit change')
  const keep = await repairs.locator('option').filter({hasText: 'Military Orders Fireteams · Core'}).getAttribute('value')
  await repairs.selectOption(keep!)
  await apply(page)
  await expect(core.getByText('Core · FT3', {exact: true})).toBeVisible()
  await expect(core.getByText('Modified', {exact: false})).toBeVisible()
})

test('native import and SQLite history survive an actual backend restart', async ({page}) => {
  const project = resolve('..')
  const python = process.env.INFINITY_TEST_PYTHON ?? join(project, '.venv',
    process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')
  const database = join(tmpdir(), 'infinity-restart-' + randomUUID() + '.sqlite3')
  const port = Number(process.env.INFINITY_TEST_PORT || '18771') + 1
  const base = 'http://127.0.0.1:' + port
  const start = () => spawn(python, ['-m', 'uvicorn', 'backend.api:create_app', '--factory',
    '--host', '127.0.0.1', '--port', String(port)], {
    cwd: project, env: {...process.env, INFINITY_LIST_BUILDER_DB: database}, windowsHide: true, stdio: 'ignore',
  })
  let server = start()
  async function ready() {
    await expect.poll(async () => {
      try { return (await page.request.get(base + '/api/armies', {timeout: 700})).ok() }
      catch { return false }
    }, {timeout: 12000}).toBe(true)
  }
  async function stop() {
    if (server.exitCode !== null || server.signalCode !== null) return
    const exited = once(server, 'exit')
    server.kill()
    await exited
  }
  try {
    await ready()
    await create(page, 'Restart proof', '103', base)
    await catalog(page, 'MO-CH-01:base')
    const downloadReady = page.waitForEvent('download')
    await page.getByRole('button', {name: 'Export JSON', exact: true}).click()
    const portable = await (await downloadReady).path()
    await page.locator('input[type=file]').setInputFiles(portable)
    await expect(page.getByTestId('points')).toHaveText('36 / 300')
    await create(page, 'Kestrel restart proof', '107', base)
    await catalog(page, 'KES-CM-01:base', 'Duo')
    await expect(page.getByTestId('points')).toHaveText('25 / 300')
    await stop()
    server = start()
    await ready()
    await page.reload()
    await expect(page.getByTestId('points')).toHaveText('25 / 300')
    await page.getByRole('button', {name: 'Undo', exact: true}).click()
    await expect(page.getByTestId('points')).toHaveText('0 / 300')
    await page.getByRole('button', {name: 'Saved lists'}).click()
    await page.getByRole('button', {name: /^Restart proof/}).first().click()
    await expect(page.getByTestId('points')).toHaveText('36 / 300')
  } finally {
    await stop()
  }
})
