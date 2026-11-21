import { defineConfig, devices } from '@playwright/test';

/**
* Environment URLs - Single Source of Truth
* Environment variables take precedence over defaults
*/
const TESTING_URL = process.env.TESTING_URL || 'https://testing.example.org';
const PRODUCTION_URL = process.env.PRODUCTION_URL || 'https://example.org';
const DDEV_URL = process.env.DDEV_URL || 'https://example.ddev.site';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 1 : undefined,
  timeout: process.env.CI ? 30000 : 60000,
  reporter: [
    ['html'],
    ['junit', { outputFile: 'test-results/junit.xml' }],
    ['github'],
  ],
  use: {
    baseURL: process.env.BASE_URL || (process.env.CI ? TESTING_URL : DDEV_URL),
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    /* DDEV's local certificate is trusted by the OS/browser but not by Node's
       own TLS stack, which the `request` fixture uses - only relax this locally. */
    ignoreHTTPSErrors: !process.env.CI,
    /* HTTP Authentication for password-protected environments */
    httpCredentials: process.env.HTTP_AUTH_USER && process.env.HTTP_AUTH_PASS ? {
      username: process.env.HTTP_AUTH_USER,
      password: process.env.HTTP_AUTH_PASS,
    } : undefined,
  },
  projects: process.env.CI ? [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  ] : [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'Mobile Chrome', use: { ...devices['Pixel 5'] } },
    { name: 'Mobile Safari', use: { ...devices['iPhone 12'] } },
  ],
  webServer: process.env.CI ? undefined : {
    command: 'ddev start && echo "TYPO3 development server ready"',
    url: DDEV_URL,
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
  },
});
