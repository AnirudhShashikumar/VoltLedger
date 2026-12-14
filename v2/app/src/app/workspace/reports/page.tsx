import Link from 'next/link';
import { notFound } from 'next/navigation';
import { idLink, PageHeading, rupees, Table, val } from '@/components/ledger';
import { requireActor } from '@/server/auth/session';
import { cutoff, reports } from '@/server/operations/read';
import { Trend } from '@/components/charts';
import { reportFilter } from '@/server/operations/filters';

export default async function ReportsPage({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const actor = await requireActor();
  if (actor.role !== 'ADMIN') notFound();
  const { date, fixed } = cutoff();
  const last = date.slice(0, 7);
  const raw = await searchParams;
  const filter = reportFilter.safeParse({
    first: raw.first ?? date.slice(0, 4) + '-01',
    last: raw.last ?? last,
  });
  const result = filter.success
    ? await reports(actor, filter.data.first, filter.data.last)
    : null;
  return (
    <>
      <PageHeading
        title="Operations reports"
        description={
          (fixed ? 'Demonstration snapshot as of ' : 'As of ') +
          date +
          ' · Asia/Kolkata'
        }
      />
      <section className="card">
        <form className="search">
          <label>
            First month
            <input
              name="first"
              type="month"
              required
              defaultValue={
                typeof raw.first === 'string'
                  ? raw.first
                  : date.slice(0, 4) + '-01'
              }
            />
          </label>
          <label>
            Last month
            <input
              name="last"
              type="month"
              required
              defaultValue={typeof raw.last === 'string' ? raw.last : last}
            />
          </label>
          <button className="action">Apply period</button>
        </form>
        {!filter.success && (
          <p className="notice error" role="alert">
            Enter a valid period with the first month at or before the last
            month.
          </p>
        )}
        {filter.success && (
          <a href={'/api/reports?' + new URLSearchParams(filter.data)}>
            Download monthly CSV
          </a>
        )}
      </section>
      {result && (
        <>
          {result.periods.length > 0 && (
            <div className="split">
              <section className="card">
                <h2>Billed and collected by month</h2>
                <Trend
                  collectionLabel="Receipts posted in month (₹)"
                  data={result.periods.map((row) => ({
                    period: val(row, 'month'),
                    billed: Number(row.billed),
                    paid: Number(row.collected),
                    kWh: Number(row.usage_kwh),
                  }))}
                />
              </section>
              <section className="card">
                <h2>Monthly billed consumption</h2>
                <Trend
                  usage
                  data={result.periods.map((row) => ({
                    period: val(row, 'month'),
                    billed: Number(row.billed),
                    paid: Number(row.collected),
                    kWh: Number(row.usage_kwh),
                  }))}
                />
              </section>
            </div>
          )}
          <section className="card">
            <h2>Monthly operations</h2>
            <p className="muted">
              Usage and billed amounts follow the opening month. Collections
              follow the local receipt posting month.
            </p>
            <Table
              columns={['Month', 'Usage (kWh)', 'Billed', 'Collected']}
              rows={result.periods.map((row) => ({
                key: val(row, 'month'),
                cells: [
                  val(row, 'month'),
                  val(row, 'usage_kwh'),
                  rupees(row.billed),
                  rupees(row.collected),
                ],
              }))}
            />
          </section>
          <section className="card">
            <h2>Consumer usage ranking</h2>
            <Table
              columns={['Consumer', 'Usage (kWh)']}
              rows={result.ranking.map((row) => ({
                key: val(row, 'owner'),
                cells: [
                  <Link key="consumer" href={idLink('consumers', row.owner)}>
                    {val(row, 'consumer')}
                  </Link>,
                  val(row, 'usage_kwh'),
                ],
              }))}
            />
          </section>
          <section className="card">
            <h2>Outstanding and overdue balances</h2>
            <Table
              columns={[
                'Bill',
                'Consumer',
                'Due date',
                'Outstanding',
                'Due status',
              ]}
              rows={result.balances.map((row) => ({
                key: val(row, 'id'),
                cells: [
                  <Link key="bill" href={idLink('bills', row.id)}>
                    #{val(row, 'id')}
                  </Link>,
                  val(row, 'consumer'),
                  val(row, 'due'),
                  rupees(row.outstanding),
                  val(row, 'overdue') || 'Current',
                ],
              }))}
            />
          </section>
        </>
      )}
    </>
  );
}
