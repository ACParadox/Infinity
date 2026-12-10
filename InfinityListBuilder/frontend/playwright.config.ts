import {defineConfig} from '@playwright/test'
import {join, resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {randomUUID} from 'node:crypto'

const project = resolve('..')
const python = process.env.INFINITY_TEST_PYTHON ??
  join(project, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')
const port = Number(process.env.INFINITY_TEST_PORT || '18771')

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  timeout: 120_000,
  use: {baseURL: 'http://127.0.0.1:' + port, channel: process.env.INFINITY_TEST_BROWSER || 'msedge',
    viewport: {width: 1440, height: 1000}, actionTimeout: 12_000, screenshot: 'only-on-failure'},
  webServer: {
    cwd: project,
    command: '"' + python + '" -m uvicorn backend.api:create_app --factory --host 127.0.0.1 --port ' + port,
    url: 'http://127.0.0.1:' + port,
    env: {INFINITY_LIST_BUILDER_DB: join(tmpdir(), 'infinity-test-' + randomUUID() + '.sqlite3')},
  },
})
