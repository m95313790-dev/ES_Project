import { defineConfig, devices } from '@playwright/test'

/**
 * End-to-end suite for the role journeys in `docs/journeys/`.
 *
 * The browser talks to the real Vue app on 5173, which proxies `/api` to the FastAPI app on 8000.
 * Both servers are reused when they are already running (the normal local setup), otherwise they are
 * started here so `npm run test:e2e` works from a cold checkout.
 */
export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  // One browser worker: the sign-in endpoint is rate limited and the app keeps its session in memory
  // per tab, so a deterministic queue is cheaper than debugging parallel logins.
  workers: 1,
  timeout: 45_000,
  expect: { timeout: 8_000 },
  reporter: [['list']],
  use: {
    baseURL: 'http://127.0.0.1:5173',
    locale: 'fa-IR',
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    {
      command: '../.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000',
      cwd: '..',
      url: 'http://127.0.0.1:8000/api/v1/health',
      reuseExistingServer: true,
      timeout: 120_000,
    },
    {
      command: 'npm run dev -- --host 127.0.0.1 --port 5173',
      url: 'http://127.0.0.1:5173/dashboard',
      reuseExistingServer: true,
      timeout: 120_000,
    },
  ],
})
