import Link from 'next/link';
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
  const { q, page, id, deleted, month, state } = result.data;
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
      area === 'meters' ? await list('readings', actor, { id }) : [];
    return (
      <>
        <PageHeading title={title + ' / #' + id} />
        <p>
          <Link href={'/workspace/' + area}>Back to {title.toLowerCase()}</Link>
        </p>
        <section className="card">
          {recordTable(area, [row])}
          {area === 'consumers' && (
            <Details row={row} fields={fields.profile.slice(2)} />
          )}
          {area === 'complaints' && (
            <Details
              row={row}
              fields={[
                ['description', 'Description'],
                ['resolution', 'Resolution note'],
              ]}
            />
          )}
          {area === 'payments' && (
            <p>
              <Link href={'/api/download/payments/' + id}>
                Download receipt PDF
              </Link>
            </p>
          )}
          {area === 'bills' && (
            <p>
              <Link href={'/api/download/bills/' + id}>Download bill PDF</Link>
            </p>
          )}
        </section>
        {area === 'meters' && (
          <section className="card">
            <h2>Recent reading history</h2>
            {recordTable('readings', readingHistory.slice(0, 25))}
          </section>
        )}
        {area === 'bills' && (
          <section className="card">
            <h2>Progressive slab calculation</h2>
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
  const nextPage = (n: number) =>
    '/workspace/' +
    area +
    '?' +
    new URLSearchParams({
      page: String(n),
      ...(q ? { q } : {}),
      ...(month ? { month } : {}),
      ...(state ? { state } : {}),
    });
  const ownedBills =
    area === 'complaints' && !admin ? await list('bills', actor) : [];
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
      <CreateForm area={area} admin={admin} ownedBills={ownedBills} />
      <section className="card">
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
          <button className="secondary">Search</button>
          {(q || month || state) && (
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
