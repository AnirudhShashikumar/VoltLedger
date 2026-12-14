import Link from 'next/link';
import { ArrowRight, Download, ListFilter } from 'lucide-react';
import { notFound } from 'next/navigation';
import { requireActor } from '@/server/auth/session';
import { recordFilter } from '@/server/operations/filters';
import {
  areaInfo,
  areaOf,
  areaStates,
  billBreakdown,
  cutoff,
  list,
  meterHistory,
  monthColumn,
  type Area,
} from '@/server/operations/read';
import {
  Details,
  idLink,
  PageHeading,
  rupees,
  Status,
  Table,
  val,
  type Values,
} from '@/components/ledger';
import { CreateForm, DetailCommands } from '@/components/ledger-forms';

const fields: Record<Area, [string, string][]> = {
  consumers: [
    ['id', 'ID'],
    ['reference', 'Reference'],
    ['name', 'Full name'],
    ['status', 'Status'],
  ],
  meters: [
    ['id', 'ID'],
    ['meter', 'Meter number'],
    ['consumer', 'Consumer'],
    ['installed', 'Installed'],
    ['status', 'Status'],
  ],
  readings: [
    ['id', 'Meter ID'],
    ['meter', 'Meter'],
    ['month', 'Observation month'],
    ['cumulative_kwh', 'Cumulative kWh'],
  ],
  tariffs: [
    ['month', 'Effective month'],
    ['lower_kwh', 'From (kWh)'],
    ['upper_kwh', 'To (kWh)'],
    ['rate', 'INR per kWh'],
  ],
  bills: [
    ['id', 'Bill'],
    ['meter', 'Meter'],
    ['period', 'Opening month'],
    ['due', 'Due date'],
    ['usage_kwh', 'kWh'],
    ['billed', 'Billed'],
    ['paid', 'Paid'],
    ['outstanding', 'Outstanding'],
    ['status', 'Status'],
    ['overdue', 'Due status'],
  ],
  payments: [
    ['id', 'Payment ID'],
    ['receipt', 'Receipt'],
    ['bill_id', 'Bill'],
    ['amount', 'Amount'],
    ['posted_utc', 'Posted (UTC)'],
    ['method', 'Method'],
  ],
  complaints: [
    ['id', 'Case'],
    ['subject', 'Subject'],
    ['consumer', 'Consumer'],
    ['bill_id', 'Linked bill'],
    ['status', 'Status'],
    ['opened_utc', 'Opened (UTC)'],
  ],
  profile: [
    ['reference', 'Consumer reference'],
    ['name', 'Full name'],
    ['phone', 'Phone'],
    ['email', 'Email'],
    ['address', 'Postal address'],
  ],
};
const detailed = new Set<Area>([
  'consumers',
  'meters',
  'bills',
  'payments',
  'complaints',
]);

function cell(area: Area, row: Values, key: string) {
  const value = val(row, key);
  if (key === 'id' && detailed.has(area))
    return <Link href={idLink(area, value)}>#{value}</Link>;
  if (key === 'bill_id' && value)
    return <Link href={idLink('bills', value)}>#{value}</Link>;
  if (['overdue', 'status'].includes(key) && value)
    return <Status>{value}</Status>;
  if (['billed', 'amount', 'paid', 'outstanding'].includes(key))
    return rupees(value);
  return value || (key === 'upper_kwh' ? 'Open-ended' : '—');
}

function recordTable(area: Area, data: Values[]) {
  return (
    <Table
      columns={fields[area].map(([, label]) => label)}
      rows={data.map((row) => ({
        key: [row.id, row.month].join('-'),
        cells: fields[area].map(([key]) => cell(area, row, key)),
      }))}
    />
  );
}

export default async function AreaPage({
  params,
  searchParams,
}: {
  params: Promise<{ area: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const [{ area: slug }, raw, actor] = await Promise.all([
    params,
    searchParams,
    requireActor(),
  ]);
  const area = areaOf(slug);
  if (
    !area ||
    (areaInfo(area).admin && actor.role !== 'ADMIN') ||
    (area === 'profile' && actor.role !== 'CONSUMER')
  )
    notFound();
  const admin = actor.role === 'ADMIN';
  const result = recordFilter.safeParse(raw);
  if (!result.success) notFound();
  const {
    q,
    page,
    id,
    deleted,
    month,
    state,
    owner,
    meter,
    from,
    to,
    context,
    sort,
    forBill,
  } = result.data;
  if (id && !detailed.has(area)) notFound();
  const data = await list(area, actor, result.data);
  const title = areaInfo(area).label;
  if (area === 'profile')
    return (
      <>
        <PageHeading title={title} />
        <section className="card">
          {data[0] ? (
            <Details row={data[0]} fields={fields.profile} />
          ) : (
            <p className="empty">Profile unavailable.</p>
          )}
        </section>
      </>
    );
  if (id) {
    const row = data[0];
    if (!row) notFound();
    const bands = area === 'bills' ? await billBreakdown(actor, id) : [];
    const readingHistory =
      area === 'meters' ? await meterHistory(actor, id) : [];
    return (
      <>
        <PageHeading title={title + ' / #' + id} />
        <p>
          <Link href={'/workspace/' + area}>Back to {title.toLowerCase()}</Link>
        </p>
        <section className="card">
          {recordTable(area, [row])}
          {area === 'consumers' && (
            <>
              <Details row={row} fields={fields.profile.slice(2)} />
              <nav className="record-links" aria-label="Consumer records">
                {['meters', 'readings', 'bills', 'payments', 'complaints'].map(
                  (related) => (
                    <Link
                      className="secondary"
                      key={related}
                      href={'/workspace/' + related + '?owner=' + id}
                    >
                      {areaInfo(related as Area).label}
                    </Link>
                  ),
                )}
              </nav>
            </>
          )}
          {area === 'complaints' && (
            <Details
              row={row}
              fields={[
                ['description', 'Description'],
                ['resolution', 'Resolution note'],
                ['elapsed_days', 'Age in whole days'],
              ]}
            />
          )}
          {area === 'payments' && (
            <p>
              <a href={'/api/download/payments/' + id}>Download receipt PDF</a>
            </p>
          )}
          {area === 'bills' && (
            <>
              <Details
                row={row}
                fields={[
                  ['consumer', 'Account holder'],
                  ['meter', 'Meter'],
                  ['due', 'Due date'],
                ]}
              />
              <div className="record-links">
                <a className="secondary" href={'/api/download/bills/' + id}>
                  <Download size={15} aria-hidden="true" />
                  Download bill PDF
                </a>
                <Link
                  className="secondary"
                  href={'/workspace/payments?forBill=' + id}
                >
                  Payment history
                </Link>
                {!admin && (
                  <Link
                    className="secondary"
                    href={'/workspace/complaints?forBill=' + id}
                  >
                    Report a billing issue
                  </Link>
                )}
              </div>
            </>
          )}
        </section>
        {area === 'meters' && (
          <section className="card">
            <h2>Recent reading history</h2>
            <p className="muted">
              Usage compares adjacent monthly observations. A review flag is
              informational.
            </p>
            <Table
              columns={[
                'Observation',
                'Cumulative kWh',
                'Previous kWh',
                'Monthly usage',
                'Review',
              ]}
              rows={readingHistory.map((reading) => ({
                key: val(reading, 'reading_month'),
                cells: [
                  val(reading, 'reading_month'),
                  val(reading, 'cumulative_kwh'),
                  val(reading, 'previous_kwh') || '—',
                  val(reading, 'usage_kwh') || '—',
                  val(reading, 'observation') || '—',
                ],
              }))}
            />
            <nav className="record-links" aria-label="Meter history">
              <Link
                className="secondary"
                href={'/workspace/readings?meter=' + id}
              >
                All observations
              </Link>
              <Link className="secondary" href={'/workspace/bills?meter=' + id}>
                Associated bills
              </Link>
              {admin && (
                <Link
                  className="secondary"
                  href={'/workspace/bills/eligibility?meter=' + id}
                >
                  Check billing eligibility
                </Link>
              )}
            </nav>
          </section>
        )}
        {area === 'bills' && (
          <section className="card">
            <h2>Progressive slab calculation</h2>
            <p className="muted">
              Each band charges only the units consumed within that range. The
              total uses each band’s rounded charge.
            </p>
            {bands[0] && (
              <Details
                row={bands[0]}
                fields={[
                  ['opening_kwh', 'Opening reading (kWh)'],
                  ['closing_kwh', 'Closing reading (kWh)'],
                  ['schedule', 'Applicable tariff month'],
                ]}
              />
            )}
            <Table
              columns={[
                'From (kWh)',
                'To (kWh)',
                'Allocated (kWh)',
                'Rate (INR/kWh)',
                'Rounded charge',
              ]}
              rows={bands.map((band) => ({
                key: val(band, 'lower_kwh'),
                cells: [
                  val(band, 'lower_kwh'),
                  val(band, 'upper_kwh') || 'Open-ended',
                  val(band, 'allocated_kwh'),
                  val(band, 'rate_inr_per_kwh'),
                  rupees(band.slab_charge),
                ],
              }))}
            />
            {bands.length > 0 && (
              <div
                className="slab-strips"
                aria-label="Consumption allocation by slab"
              >
                {bands.map((band, index) => (
                  <div key={val(band, 'lower_kwh')}>
                    <span>Slab {index + 1}</span>
                    <progress
                      max={Math.max(1, Number(row.usage_kwh))}
                      value={Number(band.allocated_kwh)}
                      aria-label={'Units in slab ' + (index + 1)}
                    />
                    <span>{val(band, 'allocated_kwh')} kWh</span>
                  </div>
                ))}
              </div>
            )}
            {Number(bands[0]?.reconciles) === 1 ? (
              <p className="notice success">
                Stored bill total {rupees(row.billed)} reconciles with the
                rounded charges.
              </p>
            ) : (
              <p className="notice error">
                The tariff projection could not be reconciled.
              </p>
            )}
          </section>
        )}
        {admin && <DetailCommands area={area} row={row} />}
      </>
    );
  }
  const filterParams = Object.fromEntries(
    Object.entries({
      q,
      month,
      state,
      sort,
      owner,
      meter,
      from,
      to,
      context,
      forBill,
    })
      .filter(([, value]) => value)
      .map(([key, value]) => [key, String(value)]),
  );
  const nextPage = (n: number) =>
    '/workspace/' +
    area +
    '?' +
    new URLSearchParams({ ...filterParams, page: String(n) });
  const paymentBill =
    admin && area === 'payments' && forBill
      ? (await list('bills', actor, { id: forBill }))[0]
      : undefined;
  const ownedBills =
    area === 'complaints' && !admin ? await list('bills', actor) : [];
  const ownedSelection =
    area === 'complaints' && !admin && forBill
      ? (await list('bills', actor, { id: forBill }))[0]
      : undefined;
  if (
    ownedSelection &&
    !ownedBills.some((item) => item.id === ownedSelection.id)
  )
    ownedBills.unshift(ownedSelection);
  return (
    <>
      <PageHeading
        title={title}
        description={
          area === 'bills'
            ? (cutoff().fixed ? 'Demonstration snapshot as of ' : 'As of ') +
              cutoff().date +
              ' · Asia/Kolkata'
            : area === 'tariffs'
              ? 'Published academic sample rates. The final slab has no upper limit.'
              : undefined
        }
      />
      {deleted && (
        <p role="status" className="notice success">
          Consumer deleted.
        </p>
      )}
      {admin &&
        ['tariffs', 'bills', 'payments', 'complaints'].includes(area) && (
          <div className="record-links">
            {area === 'tariffs' && (
              <Link className="secondary" href="/workspace/tariffs/simulate">
                Tariff simulator <ArrowRight aria-hidden="true" size={15} />
              </Link>
            )}
            {area === 'bills' && (
              <Link className="secondary" href="/workspace/bills/eligibility">
                Check bill eligibility{' '}
                <ArrowRight aria-hidden="true" size={15} />
              </Link>
            )}
            {area === 'payments' && (
              <Link className="secondary" href="/workspace/bills?state=OVERDUE">
                Overdue collections <ArrowRight aria-hidden="true" size={15} />
              </Link>
            )}
            {area === 'complaints' && (
              <Link
                className="secondary"
                href="/workspace/complaints?state=OPEN"
              >
                Open complaints <ArrowRight aria-hidden="true" size={15} />
              </Link>
            )}
          </div>
        )}
      {paymentBill && (
        <section className="card">
          <div className="section-head">
            <h2>Balance before payment</h2>
            <Link href={idLink('bills', paymentBill.id)}>View bill</Link>
          </div>
          <Details
            row={{
              ...paymentBill,
              billed: rupees(paymentBill.billed),
              paid: rupees(paymentBill.paid),
              outstanding: rupees(paymentBill.outstanding),
            }}
            fields={[
              ['billed', 'Billed'],
              ['paid', 'Collected'],
              ['outstanding', 'Available to settle'],
              ['due', 'Due date'],
            ]}
          />
        </section>
      )}
      <CreateForm
        paymentBill={paymentBill}
        issueMeter={area === 'bills' && meter ? meter : undefined}
        issueMonth={area === 'bills' ? month : undefined}
        area={area}
        admin={admin}
        ownedBills={ownedBills}
        selectedBill={ownedSelection ? String(ownedSelection.id) : undefined}
      />
      <section className="card">
        <div className="section-head records-header">
          <h2>
            <ListFilter aria-hidden="true" size={16} /> Records
          </h2>
          {admin && (
            <a
              className="secondary"
              href={
                '/api/export/' + area + '?' + new URLSearchParams(filterParams)
              }
            >
              <Download size={15} aria-hidden="true" />
              Export CSV
            </a>
          )}
        </div>
        <form className="search" method="get">
          <label>
            Search {title.toLowerCase()}
            <input name="q" defaultValue={q} maxLength={80} type="search" />
          </label>
          {Object.hasOwn(monthColumn, area) && (
            <label>
              Month
              <input name="month" type="month" defaultValue={month} />
            </label>
          )}
          {areaStates[area] && (
            <label>
              Status
              <select name="state" defaultValue={state ?? ''}>
                <option value="">All statuses</option>
                {areaStates[area]?.map((value) => (
                  <option key={value} value={value}>
                    {value.toLowerCase().replace('_', ' ')}
                  </option>
                ))}
              </select>
            </label>
          )}
          {admin &&
            ['bills', 'meters', 'readings', 'payments', 'complaints'].includes(
              area,
            ) && (
              <label>
                Consumer filter
                <input
                  name="owner"
                  type="number"
                  min="1"
                  max="4294967295"
                  defaultValue={owner}
                />
              </label>
            )}
          {['bills', 'readings', 'payments'].includes(area) && (
            <label>
              Meter filter
              <input
                name="meter"
                type="number"
                min="1"
                max="4294967295"
                defaultValue={meter}
              />
            </label>
          )}
          {area === 'payments' && (
            <>
              <label>
                From date
                <input name="from" type="date" defaultValue={from} />
              </label>
              <label>
                To date
                <input name="to" type="date" defaultValue={to} />
              </label>
            </>
          )}
          {area === 'complaints' && (
            <label>
              Context
              <select name="context" defaultValue={context ?? ''}>
                <option value="">All cases</option>
                <option value="general">General</option>
                <option value="bill">Bill-linked</option>
              </select>
            </label>
          )}
          {area === 'payments' && (
            <label>
              Bill filter
              <input
                name="forBill"
                type="number"
                min="1"
                max="4294967295"
                defaultValue={forBill}
              />
            </label>
          )}
          <label>
            Sort
            <select name="sort" defaultValue={sort ?? 'newest'}>
              <option value="newest">Newest first</option>
              <option value="oldest">Oldest first</option>
            </select>
          </label>
          <button className="secondary">Search</button>
          {Object.keys(filterParams).length > 0 && (
            <Link href={'/workspace/' + area}>Clear</Link>
          )}
        </form>
        {recordTable(area, data.slice(0, 25))}
        <nav className="pagination" aria-label="Pagination">
          {page > 1 && (
            <Link className="secondary" href={nextPage(page - 1)}>
              Previous
            </Link>
          )}
          <span>Page {page}</span>
          {data.length > 25 && page < 400 && (
            <Link className="secondary" href={nextPage(page + 1)}>
              Next
            </Link>
          )}
        </nav>
      </section>
    </>
  );
}
