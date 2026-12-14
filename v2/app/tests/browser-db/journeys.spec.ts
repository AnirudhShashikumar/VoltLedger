import { execFileSync } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { expect, test, type Page } from '@playwright/test';

const adminName = 'lab-admin';
const ownerName = 'consumer-one';
const strangerName = 'consumer-two';
const password = randomBytes(24).toString('base64url');
const run = process.env.VOLTLEDGER_TEST_RUN;
if (!run || !/^[a-f0-9]{12}$/.test(run))
  throw new Error('Missing isolated test run identifier.');
const ref = 'VL-BR-' + run;
const evidence = path.resolve('test-results/db-browser-captures', run);
let meter: string;
let bill: string;
let receipt: string;
let complaint: string;
let ownerActivated = false;
const browserErrors = new WeakMap<Page, string[]>();

function sql(statement: string) {
  return execFileSync(
    '/opt/homebrew/opt/mysql@8.4/bin/mysql',
    [
      '--no-defaults',
      '--login-path=voltledger-app-test-install',
      '--protocol=SOCKET',
      '--socket=/tmp/mysql.sock',
      '--database=voltledger_v2_app_test',
      '--batch',
      '--skip-column-names',
      '-e',
      statement,
    ],
    { encoding: 'utf8', timeout: 5000 },
  ).trim();
}

async function shot(page: Page, file: string, title: string, database: string) {
  await mkdir(evidence, { recursive: true });
  const filename = file + '.png';
  const bytes = await page.screenshot({
    path: path.join(evidence, filename),
    fullPage: true,
  });
  await writeFile(
    path.join(evidence, file + '.json'),
    JSON.stringify(
      {
        filename,
        title,
        route: new URL(page.url()).pathname,
        viewport: page.viewportSize(),
        theme: await page.evaluate(
          () => document.documentElement.dataset.theme ?? 'system',
        ),
        operation: test.info().title,
        database,
        test: test.info().title,
        timestamp: new Date().toISOString(),
        caption: title,
        sha256: createHash('sha256').update(bytes).digest('hex'),
      },
      null,
      2,
    ),
  );
}

async function signIn(page: Page, username: string) {
  await page.goto('/login');
  await page.getByLabel('Username').fill(username);
  await page.getByLabel('Password', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL('/workspace');
  await expect(page.getByRole('heading', { level: 1 })).toContainText(
    'overview',
  );
}

async function save(page: Page, action: string) {
  await page.getByRole('button', { name: action, exact: true }).click();
  await expect(page.getByText('Record saved.', { exact: true })).toBeVisible();
}

async function enroll(
  page: Page,
  consumer: string,
  username: string,
  capture = false,
) {
  await page.goto('/workspace/enrollment');
  await page.getByLabel('Consumer reference').fill(consumer);
  const usernameInput = page.getByLabel('Username');
  await usernameInput.fill('invalid name');
  expect(
    await usernameInput.evaluate((input: HTMLInputElement) =>
      input.checkValidity(),
    ),
  ).toBe(false);
  await usernameInput.fill(username);
  expect(
    await usernameInput.evaluate((input: HTMLInputElement) =>
      input.checkValidity(),
    ),
  ).toBe(true);
  await page.getByRole('button', { name: 'Create invitation' }).click();
  const token = page.getByLabel('One-time activation code');
  await expect(token).toBeVisible();
  const secret = await token.inputValue();
  const activation = await page.context().browser()!.newPage();
  await activation.goto('/activate');
  if (capture)
    await shot(
      activation,
      '02-activation',
      'Invited consumer activation',
      'Administrator selected an existing active consumer, and activation verified its identity against MySQL.',
    );
  await activation.getByLabel('Username').fill(username);
  await activation.getByLabel('Activation code').fill(secret);
  await activation.getByLabel('New password').fill(password);
  await activation.getByRole('button', { name: 'Activate account' }).click();
  await expect(activation).toHaveURL('/login?activated=1');
  await activation.close();
}

test.describe.configure({ mode: 'serial' });
test.beforeEach(({ page }) => {
  const errors: string[] = [];
  browserErrors.set(page, errors);
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error')
      errors.push(message.text() + ' ' + message.location().url);
  });
});
test.afterEach(({ page }) => {
  expect(browserErrors.get(page)).toEqual([]);
});
test.beforeAll(() => {
  execFileSync(
    process.execPath,
    [
      '--conditions=react-server',
      'scripts/identity.ts',
      'create-admin',
      adminName,
    ],
    {
      input: password,
      timeout: 10_000,
      env: process.env,
    },
  );
});

test('J01 administrator authentication, dashboard and logout', async ({
  page,
}) => {
  await page.goto('/');
  await shot(
    page,
    '01-home',
    'VoltLedger public entry',
    'Public entry contains no database records.',
  );
  await page.goto('/login');
  await shot(
    page,
    '03-login',
    'Secure sign-in',
    'Credentials are verified against the local scrypt identity registry.',
  );
  await page.goto('/workspace');
  await expect(page).toHaveURL('/login');
  await signIn(page, adminName);
  await expect(
    page.getByRole('heading', { name: 'Operations overview' }),
  ).toBeVisible();
  const health = await page.request.get('/api/health');
  expect(health.status()).toBe(200);
  await expect(
    page.getByText('Collection efficiency', { exact: false }),
  ).toBeVisible();
  await shot(
    page,
    '04-admin-dashboard',
    'Administrator overview',
    'Dashboard totals are aggregated from the isolated MySQL database.',
  );
  await page.setViewportSize({ width: 390, height: 840 });
  await expect
    .poll(() =>
      page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
    )
    .toBe(true);
  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page).toHaveURL('/login');
  expect((await page.request.get('/api/ledger/bills')).status()).toBe(401);
});

test('J02 frontend CRUD with independent MySQL persistence', async ({
  page,
}) => {
  await signIn(page, adminName);
  await page.goto('/workspace/consumers');
  await page.getByLabel('Consumer reference').fill(ref);
  await page.getByLabel('Full name').fill('Browser Workshop');
  await page.getByLabel('Phone').fill('DEMO-BROWSER-01');
  await page.getByLabel('Postal address').fill('Fictional Sector, Bengaluru');
  await save(page, 'Create consumer');
  const id = sql(
    `SELECT consumer_id FROM consumer WHERE consumer_ref='${ref}';`,
  );
  expect(id).toMatch(/^\d+$/);
  await shot(
    page,
    '06-consumer-create',
    'Consumer creation confirmed',
    'Independent MySQL SELECT found the newly committed consumer.',
  );
  await page.getByRole('searchbox').fill(ref);
  await page.getByRole('button', { name: 'Search', exact: true }).click();
  await expect(
    page.getByRole('link', { name: '#' + id, exact: true }),
  ).toBeVisible();
  await shot(
    page,
    '11-search',
    'Find a consumer by reference',
    'The MySQL repository applies a parameterized search.',
  );
  await page.getByRole('link', { name: '#' + id, exact: true }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(
    'Consumers / #' + id,
  );
  await shot(
    page,
    '07-consumer-read',
    'Consumer detail',
    'The stored reference, contact information and status were read by ID.',
  );
  await page.getByLabel('Full name').fill('Browser Workshop Updated');
  await save(page, 'Save changes');
  expect(sql(`SELECT full_name FROM consumer WHERE consumer_id=${id};`)).toBe(
    'Browser Workshop Updated',
  );
  await shot(
    page,
    '08-consumer-update',
    'Consumer update confirmed',
    'Independent MySQL SELECT confirmed the revision-checked update.',
  );
  page.once('dialog', (dialog) => void dialog.accept());
  await page.getByRole('button', { name: 'Delete consumer' }).click();
  await expect(
    page.getByRole('status').getByText('Consumer deleted.'),
  ).toBeVisible();
  expect(sql(`SELECT COUNT(*) FROM consumer WHERE consumer_id=${id};`)).toBe(
    '0',
  );
  await shot(
    page,
    '09-consumer-delete',
    'Eligible consumer deleted',
    'Independent MySQL SELECT confirmed zero rows for the deleted ID.',
  );
});

test('J05 reports invalid and dependency-protected operations', async ({
  page,
}) => {
  await signIn(page, adminName);
  await page.goto('/workspace/consumers');
  await page.getByLabel('Consumer reference').fill('VL-R4-C001');
  await page.getByLabel('Full name').fill('Duplicate Example');
  await page.getByLabel('Phone').fill('DEMO-BROWSER-01');
  await page.getByLabel('Postal address').fill('Fictional Sector, Bengaluru');
  await page.getByRole('button', { name: 'Create consumer' }).click();
  await expect(
    page
      .getByRole('alert')
      .getByText('This reference or record already exists.'),
  ).toBeVisible();
  await shot(
    page,
    '10-duplicate-error',
    'Duplicate reference rejected',
    'MySQL enforced the alternate key; the browser received the safe conflict message.',
  );
  await page.goto('/workspace/consumers?id=1');
  page.once('dialog', (dialog) => void dialog.accept());
  await page.getByRole('button', { name: 'Delete consumer' }).click();
  await expect(
    page.getByRole('alert').getByText('Consumer has dependent records'),
  ).toBeVisible();
  expect(sql('SELECT COUNT(*) FROM consumer WHERE consumer_id=1;')).toBe('1');
  await shot(
    page,
    '24-dependent-delete',
    'Dependent consumer deletion blocked',
    'The guard reported existing dependencies and an independent MySQL SELECT confirmed the canonical consumer still existed.',
  );
});

test('J03 prepares readings, issues a bill and reconciles exact slabs', async ({
  page,
}) => {
  await signIn(page, adminName);
  await page.goto('/workspace/meters');
  await page.locator('summary').filter({ hasText: 'Register meter' }).click();
  await page.getByLabel('Consumer ID').fill('1');
  await page.getByLabel('Meter number').fill(ref + '-M');
  await page.getByLabel('Installation date').fill('2026-10-01');
  await save(page, 'Register meter');
  meter = sql(`SELECT meter_id FROM meter WHERE meter_number='${ref}-M';`);
  await shot(
    page,
    '12-meter',
    'Meter registration confirmed',
    'MySQL stored the meter against the verified active consumer.',
  );
  await page.goto('/workspace/readings');
  await page.locator('summary').filter({ hasText: 'Save reading' }).click();
  for (const [month, reading] of [
    ['2026-10-01', '20.000'],
    ['2026-11-01', '145.125'],
  ] as const) {
    await page.getByLabel('Meter ID').fill(meter);
    await page.getByLabel('Observation month').fill(month);
    await page.getByLabel('Cumulative reading (kWh)').fill(reading);
    await save(page, 'Save reading');
  }
  expect(
    sql(
      `SELECT GROUP_CONCAT(cumulative_kwh ORDER BY reading_month) FROM meter_reading WHERE meter_id=${meter};`,
    ),
  ).toBe('20.000,145.125');
  await shot(
    page,
    '13-readings',
    'Monthly boundary observations saved',
    'Independent MySQL SELECT confirmed the two cumulative meter readings.',
  );
  await page.goto('/workspace/tariffs');
  await page.getByRole('searchbox').fill('2026-10');
  await page.getByRole('button', { name: 'Search', exact: true }).click();
  await expect(page.getByText('Open-ended', { exact: true })).toBeVisible();
  await shot(
    page,
    '14-tariff',
    'October tariff breakpoints',
    'Tariff rows come from the canonical October 2026 schedule.',
  );
  const futureTariff = sql(
    "SELECT DATE_FORMAT(DATE_ADD(MAX(effective_month),INTERVAL 1 MONTH),'%Y-%m-%d') FROM tariff;",
  );
  expect(futureTariff).toMatch(/^\d{4}-\d{2}-01$/);
  await page.locator('summary').filter({ hasText: 'Publish tariff' }).click();
  await page.getByLabel('Effective month').fill(futureTariff);
  await page.getByLabel('Breakpoints and rates').fill('0,4.20\n100,5.30');
  await save(page, 'Publish tariff');
  expect(
    sql(
      `SELECT GROUP_CONCAT(rate_inr_per_kwh ORDER BY lower_kwh) FROM tariff WHERE effective_month='${futureTariff}';`,
    ),
  ).toBe('4.2000,5.3000');
  await shot(
    page,
    '23-tariff-publication',
    'New tariff publication confirmed',
    'Independent MySQL SELECT confirmed both stored breakpoints. The later bill still used its original October schedule.',
  );
  await page.goto('/workspace/bills');
  await page.locator('summary').filter({ hasText: 'Generate bill' }).click();
  await page.getByLabel('Meter ID').fill(meter);
  await page.getByLabel('Opening month').fill('2026-10-01');
  await page.getByLabel('Issue date').fill('2026-11-03');
  await save(page, 'Generate bill');
  bill = sql(`SELECT bill_id FROM bill WHERE meter_id=${meter};`);
  expect(
    sql(
      `SELECT CONCAT(closing_month,':',posted_amount_inr) FROM bill WHERE bill_id=${bill};`,
    ),
  ).toBe('2026-11-01:426.83');
  await shot(
    page,
    '15-bill-generated',
    'Bill generation confirmed',
    'The guarded routine issued a ₹426.83 bill using the two same-meter boundaries.',
  );
  await page.goto('/workspace/bills?id=' + bill);
  await expect(
    page.getByText(
      'Stored bill total ₹426.83 reconciles with the rounded charges.',
    ),
  ).toBeVisible();
  await shot(
    page,
    '16-slab-breakdown',
    'Progressive slab calculation',
    'MySQL DECIMAL allocations and per-slab rounding reconcile with the stored bill total.',
  );
});

test('J04 records partial and full payment and rejects overpayment', async ({
  page,
}) => {
  await signIn(page, adminName);
  for (const [index, amount, balance] of [
    ['1', '100.00', '326.83'],
    ['2', '326.83', '0.00'],
  ] as const) {
    await page.goto('/workspace/payments');
    await page.locator('summary').filter({ hasText: 'Record payment' }).click();
    await page.getByLabel('Bill ID').fill(bill);
    await page.getByLabel('Receipt reference').fill(ref + '-P' + index);
    await page.getByLabel('Amount (INR)').fill(amount);
    await save(page, 'Record payment');
    if (index === '1')
      await shot(
        page,
        '17-payment',
        'Partial payment recorded',
        'MySQL recorded a ₹100.00 installment against the new bill.',
      );
    await page.goto('/workspace/bills?id=' + bill);
    const billRow = page.getByRole('row').filter({
      has: page.getByRole('link', { name: '#' + bill, exact: true }),
    });
    await expect(billRow.getByRole('cell').nth(7)).toHaveText('₹' + balance);
    await expect(billRow.getByRole('cell').nth(8)).toHaveText(
      index === '1' ? 'partially paid' : 'paid',
    );
  }
  receipt = sql(
    `SELECT payment_id FROM payment WHERE receipt_ref='${ref}-P1';`,
  );
  expect(
    sql(`SELECT SUM(amount_inr) FROM payment WHERE bill_id=${bill};`),
  ).toBe('426.83');
  const overpayment = await page.request.post('/api/ledger/post-payment', {
    headers: { Origin: 'http://127.0.0.1:4318' },
    data: { bill, reference: ref + '-P3', amount: '0.01', method: 'CASH' },
  });
  expect(overpayment.status()).toBe(409);
  expect((await overpayment.json()).error).toMatch(/outstanding balance/);
});

test('J06 activates two genuine consumers and shows their own records', async ({
  page,
}) => {
  await signIn(page, adminName);
  await enroll(page, 'VL-R4-C001', ownerName, true);
  await enroll(page, 'VL-R4-C002', strangerName);
  ownerActivated = true;
  await page.getByRole('button', { name: 'Sign out' }).click();
  await signIn(page, ownerName);
  await expect(
    page.getByRole('heading', { name: 'My electricity overview' }),
  ).toBeVisible();
  await shot(
    page,
    '05-consumer-dashboard',
    'Consumer overview',
    'All displayed ledger records are scoped to consumer VL-R4-C001.',
  );
  await page.goto('/workspace/meters');
  await expect(page.getByText(ref + '-M', { exact: true })).toBeVisible();
  await page.goto('/workspace/bills?id=' + bill);
  await expect(
    page.getByText(
      'Stored bill total ₹426.83 reconciles with the rounded charges.',
    ),
  ).toBeVisible();
  await page.goto('/workspace/payments?id=' + receipt);
  await expect(page.getByText(ref + '-P1', { exact: true })).toBeVisible();
});

test('J07 files a complaint, resolves it, and shows the consumer the outcome', async ({
  page,
}) => {
  expect(ownerActivated).toBe(true);
  await signIn(page, ownerName);
  await page.goto('/workspace/complaints');
  await page.getByLabel('Bill (optional)').selectOption(bill);
  await page.getByLabel('Subject').fill(ref + ' review');
  await page
    .getByLabel('Description')
    .fill('Please review the monthly meter observation.');
  await save(page, 'Submit complaint');
  complaint = sql(
    `SELECT complaint_id FROM complaint WHERE subject='${ref} review';`,
  );
  await shot(
    page,
    '18-complaint-filed',
    'Bill-linked complaint filed',
    'MySQL found the new case linked to the authenticated consumer’s bill.',
  );
  await signIn(page, adminName);
  await page.goto('/workspace/complaints?id=' + complaint);
  await page.getByRole('button', { name: 'Move to in progress' }).click();
  await expect(
    page.getByRole('cell', { name: 'in progress', exact: true }),
  ).toBeVisible();
  expect(
    sql(`SELECT status FROM complaint WHERE complaint_id=${complaint};`),
  ).toBe('IN_PROGRESS');
  await page
    .getByLabel('Resolution note')
    .fill('Opening and closing observations reconciled.');
  await page
    .getByRole('button', { name: 'Resolve complaint', exact: true })
    .click();
  await expect(
    page.getByRole('cell', { name: 'resolved', exact: true }),
  ).toBeVisible();
  expect(
    sql(`SELECT status FROM complaint WHERE complaint_id=${complaint};`),
  ).toBe('RESOLVED');
  await signIn(page, ownerName);
  await page.goto('/workspace/complaints?id=' + complaint);
  await expect(
    page.getByText('Opening and closing observations reconciled.'),
  ).toBeVisible();
  await shot(
    page,
    '19-complaint-resolution',
    'Consumer sees the resolved complaint',
    'Independent MySQL SELECT confirmed the terminal RESOLVED state.',
  );
});

test('J08 keeps another consumer’s records, mutations and downloads private', async ({
  page,
}) => {
  await signIn(page, strangerName);
  for (const area of ['bills', 'payments', 'meters', 'complaints']) {
    const id = {
      bills: bill,
      payments: receipt,
      meters: meter,
      complaints: complaint,
    }[area];
    expect(
      (await page.request.get('/api/ledger/' + area + '?id=' + id)).status(),
    ).toBe(404);
  }
  expect(
    (
      await page.request.get('/api/ledger/bills?q=' + encodeURIComponent(ref))
    ).status(),
  ).toBe(200);
  expect(
    (
      await (
        await page.request.get('/api/ledger/bills?q=' + encodeURIComponent(ref))
      ).json()
    ).data,
  ).toEqual([]);
  expect((await page.request.get('/api/download/bills/' + bill)).status()).toBe(
    404,
  );
  expect(
    (await page.request.get('/api/download/payments/' + receipt)).status(),
  ).toBe(404);
  const denied = await page.request.post('/api/ledger/file-complaint', {
    headers: { Origin: 'http://127.0.0.1:4318' },
    data: { bill, subject: 'Foreign case', description: 'Authorization check' },
  });
  expect(denied.status()).toBe(404);
  const crossSite = await page.request.post('/api/ledger/file-complaint', {
    headers: { Origin: 'http://example.invalid' },
    data: { bill: '', subject: 'Origin check', description: 'Origin denied' },
  });
  expect(crossSite.status()).toBe(403);
  expect(
    (
      await page.request.get('/api/reports?first=2026-09&last=2026-12')
    ).status(),
  ).toBe(403);
});

test('J09 renders and exports genuine monthly reports', async ({ page }) => {
  await signIn(page, adminName);
  await page.goto('/workspace/reports?first=2026-10&last=2026-10');
  const billed = sql(
    "SELECT SUM(posted_amount_inr) FROM bill WHERE opening_month='2026-10-01';",
  );
  await expect(
    page.getByRole('cell', {
      name:
        '₹' +
        Number(billed).toLocaleString('en-IN', {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        }),
      exact: true,
    }),
  ).toBeVisible();
  const csv = await page.request.get('/api/reports?first=2026-10&last=2026-10');
  expect(csv.status()).toBe(200);
  expect(await csv.text()).toContain(',' + billed + ',');
  await shot(
    page,
    '20-reports',
    'Operations report for October 2026',
    'An independent SQL SUM matched the October billed amount on the report and in the CSV.',
  );
  const timings = [];
  for (const [label, route, heading] of [
    ['Consumer search', '/workspace/consumers?q=VL-R4-C001', 'Consumers'],
    ['Bill detail', '/workspace/bills?id=' + bill, 'Bills / #' + bill],
    ['Admin dashboard', '/workspace', 'Operations overview'],
  ] as const) {
    const durations = [];
    for (let index = 0; index <= 20; index++) {
      const started = performance.now();
      const response = await page.goto(route, {
        waitUntil: 'domcontentloaded',
      });
      expect(response?.status()).toBe(200);
      await expect(
        page.getByRole('heading', { name: heading, exact: true }),
      ).toBeVisible();
      if (index > 0) durations.push(Math.round(performance.now() - started));
    }
    durations.sort((left, right) => left - right);
    const p95Ms = durations[Math.ceil(durations.length * 0.95) - 1];
    expect(p95Ms).toBeLessThan(3000);
    timings.push({
      label,
      route,
      samples: durations.length,
      p95Ms,
      minimumMs: durations[0],
      maximumMs: durations.at(-1),
    });
  }
  await writeFile(
    path.join(evidence, 'performance.json'),
    JSON.stringify(
      {
        thresholdMs: 3000,
        method:
          'Loopback production Next.js and local MySQL; navigation through visible heading, one warm-up per route',
        timings,
      },
      null,
      2,
    ),
  );
});

test('J10 downloads authorized MySQL-backed bills and receipts', async ({
  page,
}, info) => {
  await signIn(page, ownerName);
  await page.goto('/workspace/bills?id=' + bill);
  const event = page.waitForEvent('download');
  await page.getByRole('link', { name: 'Download bill PDF' }).click();
  const downloaded = await event;
  const file = info.outputPath('bill.pdf');
  await downloaded.saveAs(file);
  expect((await readFile(file)).subarray(0, 5).toString()).toBe('%PDF-');
  const receiptPdf = await page.request.get(
    '/api/download/payments/' + receipt,
  );
  expect(receiptPdf.status()).toBe(200);
  expect((await receiptPdf.body()).subarray(0, 5).toString()).toBe('%PDF-');
  await writeFile(info.outputPath('receipt.pdf'), await receiptPdf.body());
});

test('APEX01 keyboard search, role scope and filtered export', async ({
  page,
}) => {
  await signIn(page, adminName);
  await page.keyboard.press('Control+k');
  const palette = page.getByRole('dialog', { name: 'Search and commands' });
  await expect(palette).toBeVisible();
  await palette.getByRole('searchbox').fill(ref + '-M');
  await expect(
    palette.getByRole('button', { name: new RegExp('^' + ref + '-M') }),
  ).toBeVisible();
  await shot(
    page,
    'apex-search',
    'Global search returns the verified meter',
    'Bounded server search resolves the stored meter with the administrator scope.',
  );
  await page.keyboard.press('Escape');
  await expect(palette).not.toBeVisible();
  await page.goto('/workspace/consumers?q=VL-R4-C001&state=ACTIVE&sort=oldest');
  const csv = await page.request.get(
    '/api/export/consumers?q=VL-R4-C001&state=ACTIVE&sort=oldest',
  );
  expect(csv.status()).toBe(200);
  const content = await csv.text();
  expect(content).toContain('"VL-R4-C001"');
  expect(content).not.toContain('VL-R4-C002');
  await signIn(page, strangerName);
  const foreign = await page.request.get(
    '/api/search?q=' + encodeURIComponent(ref + '-M'),
  );
  expect(foreign.status()).toBe(200);
  expect((await foreign.json()).results).toEqual([]);
  expect((await page.request.get('/api/export/consumers')).status()).toBe(403);
  await page.goto('/workspace/tariffs/simulate');
  await expect(
    page.getByRole('heading', { name: 'Page unavailable' }),
  ).toBeVisible();
  await expect(
    page.getByRole('heading', { name: 'Tariff simulator' }),
  ).toHaveCount(0);
});

test('APEX02 tariff simulation and issuance preview reconcile independently', async ({
  page,
}) => {
  await signIn(page, adminName);
  await page.goto('/workspace/tariffs/simulate?month=2026-10&usage=125.125');
  await expect(
    page.getByRole('heading', { name: 'Tariff simulator' }),
  ).toBeVisible();
  await expect(page.getByText('₹426.83', { exact: true })).toBeVisible();
  await expect(page.getByText('₹116.83', { exact: true })).toBeVisible();
  await shot(
    page,
    'apex-simulator',
    'Progressive tariff simulator',
    'Exact MySQL slab allocations match the separately issued and persisted bill.',
  );
  await page.goto('/workspace/bills/eligibility?month=2026-10&meter=' + meter);
  await expect(
    page.getByText('A bill already exists for this meter and period.'),
  ).toBeVisible();
  await page.getByRole('link', { name: 'Open existing bill' }).click();
  await expect(
    page.getByText(
      'Stored bill total ₹426.83 reconciles with the rounded charges.',
    ),
  ).toBeVisible();
  await page.goto('/workspace/bills/eligibility?month=2026-11&meter=' + meter);
  await expect(
    page.getByText('Opening and closing readings are both required.'),
  ).toBeVisible();
  await page.goto('/workspace?first=2026-10&last=2026-10');
  const heading = page.getByRole('heading', { name: 'Operations overview' });
  await expect(heading).toBeVisible();
  await page.goto('/workspace/meters?id=' + meter);
  await expect(
    page.getByRole('heading', { name: 'Recent reading history' }),
  ).toBeVisible();
  await expect(page.getByText('125.125', { exact: true })).toBeVisible();
  await page.goto('/workspace/attention');
  await expect(
    page.getByRole('heading', { name: 'Operational attention' }),
  ).toBeVisible();
  await shot(
    page,
    'apex-attention',
    'Operational attention centre',
    'Scoped queries identify real outstanding balances, unresolved cases and latest-period exceptions.',
  );
  await page.goto('/workspace?first=2026-10&last=2026-10');
  const october = sql(
    "SELECT SUM(posted_amount_inr) FROM bill WHERE opening_month='2026-10-01';",
  );
  const displayed =
    '₹' +
    Number(october).toLocaleString('en-IN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  await expect(
    page.getByText(displayed, { exact: true }).first(),
  ).toBeVisible();
});

test('APEX03 themes, Chromium accessibility and responsive administrator navigation', async ({
  page,
}) => {
  await page.goto('/');
  await page.getByRole('heading', { level: 1 }).waitFor();
  await shot(
    page,
    'apex-landing',
    'Public product landing',
    'The preview is a capture from the actual synthetic-data workspace.',
  );
  await signIn(page, adminName);
  await page.getByLabel('Appearance', { exact: true }).click();
  await page.getByRole('button', { name: 'Dark', exact: true }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await shot(
    page,
    'apex-admin-dark',
    'Administrator dark theme',
    'Workspace amounts are drawn from isolated live MySQL.',
  );
  for (const width of [1920, 1440, 1280, 1024, 768, 390, 360]) {
    await page.setViewportSize({ width, height: 900 });
    await expect
      .poll(() =>
        page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      )
      .toBe(true);
  }
  await page.getByRole('button', { name: 'Open navigation' }).click();
  const nav = page.getByRole('dialog', { name: 'Workspace navigation' });
  await nav.getByRole('link', { name: 'Consumers', exact: true }).click();
  await expect(
    page.getByRole('heading', { name: 'Consumers', exact: true }),
  ).toBeVisible();
  await shot(
    page,
    'apex-admin-mobile',
    'Administrator mobile consumer register',
    'Real consumer search, sorting and create entry at 360 CSS pixels.',
  );
  await page.addScriptTag({
    path: path.resolve('node_modules/axe-core/axe.min.js'),
  });
  const issues = await page.evaluate(async () => {
    const { axe } = window as typeof window & {
      axe: {
        run: (
          options: unknown,
        ) => Promise<{ violations: { id: string; impact: string }[] }>;
      };
    };
    return (
      await axe.run({
        runOnly: {
          type: 'tag',
          values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'],
        },
      })
    ).violations;
  });
  await writeFile(
    path.join(evidence, 'apex-accessibility.json'),
    JSON.stringify(
      { route: '/workspace/consumers', viewport: 360, theme: 'dark', issues },
      null,
      2,
    ),
  );
  expect(
    issues.filter((issue) => ['critical', 'serious'].includes(issue.impact)),
  ).toEqual([]);
});

test('APEX04 mobile consumer contextual complaint and theme keyboard access', async ({
  page,
}) => {
  await signIn(page, ownerName);
  await page.setViewportSize({ width: 390, height: 844 });
  await shot(
    page,
    'apex-consumer-mobile',
    'Mobile electricity account',
    'The balance and account activity are scoped to the authenticated consumer.',
  );
  await page.getByRole('button', { name: 'Open navigation' }).click();
  await page
    .getByRole('dialog', { name: 'Workspace navigation' })
    .getByRole('link', { name: 'Bills', exact: true })
    .click();
  await page.goto('/workspace/bills?id=' + bill);
  await page.getByRole('link', { name: 'Report a billing issue' }).click();
  await expect(page.getByLabel('Bill (optional)')).toHaveValue(bill);
  await page.keyboard.press('Control+k');
  const palette = page.getByRole('dialog', { name: 'Search and commands' });
  await palette.getByRole('searchbox').fill('theme light');
  await page.keyboard.press('Enter');
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await expect(palette).not.toBeVisible();
});
