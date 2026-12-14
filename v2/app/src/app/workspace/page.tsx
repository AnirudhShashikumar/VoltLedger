import Link from 'next/link';
import {
  Activity,
  ArrowRight,
  CircleDollarSign,
  Gauge,
  HandCoins,
  ReceiptText,
  Users,
  type LucideIcon,
} from 'lucide-react';
import { requireActor } from '@/server/auth/session';
import { cutoff, dashboard } from '@/server/operations/read';
import { reportFilter } from '@/server/operations/filters';
import {
  idLink,
  PageHeading,
  rupees,
  Status,
  Table,
  val,
} from '@/components/ledger';
import { Trend } from '@/components/charts';

export default async function Dashboard({
  searchParams,
}: {
  searchParams: Promise<{ first?: string; last?: string }>;
}) {
  const actor = await requireActor();
  const admin = actor.role === 'ADMIN';
  const { date, fixed } = cutoff();
  const raw = await searchParams;
  const filtered = admin && Boolean(raw.first || raw.last);
  const period = reportFilter.safeParse(raw);
  const {
    summary,
    assets,
    complaints,
    recent,
    trend,
    billStatuses,
    recentPayment,
    nextBill,
  } = await dashboard(
    actor,
    filtered && period.success ? period.data : undefined,
  );
  const activeComplaints = complaints
    .filter((row) => row.status !== 'RESOLVED')
    .reduce((sum, row) => sum + Number(row.total), 0);
  const metrics: [string, string, LucideIcon][] = [
    [
      admin ? 'Total billed' : 'Billed to date',
      rupees(summary.billed),
      ReceiptText,
    ],
    [
      admin ? 'Total collected' : 'Payments made',
      rupees(summary.paid),
      HandCoins,
    ],
    ['Outstanding', rupees(summary.outstanding), CircleDollarSign],
    ['Consumption', val(summary, 'usage_kwh') + ' kWh', Activity],
  ];
  const chart = trend.map((row) => ({
    period: val(row, 'period').slice(0, 7),
    billed: Number(row.billed),
    paid: Number(row.paid),
    kWh: Number(row.usage_kwh),
  }));
  return (
    <>
      <PageHeading
        title={admin ? 'Operations overview' : 'My electricity overview'}
        description={
          (fixed ? 'Demonstration snapshot' : 'Billing as of') +
          ' ' +
          date +
          ' · Asia/Kolkata'
        }
      />
      {admin && (
        <form
          className="search date-toolbar"
          aria-label="Dashboard billing period"
        >
          <label>
            From month
            <input
              name="first"
              type="month"
              required
              defaultValue={
                period.success ? period.data.first : date.slice(0, 4) + '-01'
              }
            />
          </label>
          <label>
            To month
            <input
              name="last"
              type="month"
              required
              defaultValue={
                period.success ? period.data.last : date.slice(0, 7)
              }
            />
          </label>
          <button className="secondary">Apply range</button>
          {filtered && <Link href="/workspace">Clear range</Link>}
          {filtered && !period.success && (
            <p className="notice error" role="alert">
              Enter a valid range. The full dashboard is shown.
            </p>
          )}
        </form>
      )}
      {!admin && (
        <section className="account-hero" aria-labelledby="account-balance">
          <div>
            <p className="account-kicker">Account balance</p>
            <h2 id="account-balance">{rupees(summary.outstanding)}</h2>
            <p>
              {nextBill
                ? 'Earliest unpaid bill was due on ' +
                  val(nextBill, 'due') +
                  '.'
                : 'Your issued bills are settled.'}
            </p>
          </div>
          {nextBill ? (
            <Link className="action" href={idLink('bills', nextBill.id)}>
              View bill <ArrowRight aria-hidden="true" size={16} />
            </Link>
          ) : (
            <Link className="action" href="/workspace/bills">
              View bills <ArrowRight aria-hidden="true" size={16} />
            </Link>
          )}
        </section>
      )}
      <div className="metrics">
        {metrics.map(([name, value, Icon]) => (
          <article className="card metric" key={name}>
            <span className="metric-icon">
              <Icon aria-hidden="true" size={17} />
            </span>
            <p className="muted">{name}</p>
            <p className="metric-value">{value}</p>
          </article>
        ))}
      </div>
      <div className="dash-grid">
        <section className="card">
          <div className="section-head">
            <h2>{admin ? 'Billing and collections' : 'Billing history'}</h2>
            <span>Billing month</span>
          </div>
          {chart.length ? (
            <Trend data={chart} />
          ) : (
            <p className="empty">No issued bills in this period.</p>
          )}
        </section>
        <section className="card attention" aria-labelledby="attention">
          <div className="section-head">
            <h2 id="attention">
              {admin ? 'Needs attention' : 'Account activity'}
            </h2>
          </div>
          <Link href="/workspace/bills?state=OVERDUE">
            <span>
              <strong>{val(summary, 'overdue')}</strong> overdue bills
            </span>
            <ArrowRight size={16} aria-hidden="true" />
          </Link>
          <Link href="/workspace/complaints?state=UNRESOLVED">
            <span>
              <strong>{activeComplaints}</strong> unresolved complaints
            </span>
            <ArrowRight size={16} aria-hidden="true" />
          </Link>
          {admin ? (
            <Link href="/workspace/reports">
              <span>
                <strong>{val(summary, 'collection_efficiency')}%</strong>{' '}
                collection efficiency
              </span>
              <ArrowRight size={16} aria-hidden="true" />
            </Link>
          ) : (
            recentPayment && (
              <Link href={idLink('payments', recentPayment.id)}>
                <span>
                  <strong>{rupees(recentPayment.amount)}</strong> latest payment
                </span>
                <ArrowRight size={16} aria-hidden="true" />
              </Link>
            )
          )}
          <Link href="/workspace/meters?state=ACTIVE">
            <span>
              <Gauge size={16} aria-hidden="true" /> {val(assets, 'meters')}{' '}
              active meters
            </span>
            <ArrowRight size={16} aria-hidden="true" />
          </Link>
          {admin && (
            <Link href="/workspace/consumers?state=ACTIVE">
              <span>
                <Users size={16} aria-hidden="true" />{' '}
                {val(assets, 'consumers')} active consumers
              </span>
              <ArrowRight size={16} aria-hidden="true" />
            </Link>
          )}
        </section>
      </div>
      <div className="split">
        <section className="card">
          <div className="section-head">
            <h2>Monthly consumption</h2>
            <span>kWh</span>
          </div>
          {chart.length ? (
            <Trend data={chart} usage />
          ) : (
            <p className="empty">No billed consumption in this period.</p>
          )}
        </section>
        <section className="card">
          <div className="section-head">
            <h2>Recent bills</h2>
            <Link href="/workspace/bills">View all</Link>
          </div>
          <Table
            columns={['Bill', 'Month', 'Amount', 'Status']}
            rows={recent.map((row) => ({
              key: val(row, 'id'),
              cells: [
                <Link key="id" href={idLink('bills', row.id)}>
                  #{val(row, 'id')}
                </Link>,
                val(row, 'period'),
                rupees(row.billed),
                <Status key="status">{val(row, 'status')}</Status>,
              ],
            }))}
          />
        </section>
      </div>
      <div className="split">
        <section className="card">
          <h2>Payment status</h2>
          <Table
            columns={['Status', 'Bills']}
            rows={billStatuses.map((row) => ({
              key: val(row, 'status'),
              cells: [
                <Status key="s">{val(row, 'status')}</Status>,
                val(row, 'total'),
              ],
            }))}
          />
        </section>
        <section className="card">
          <h2>Complaint status</h2>
          <Table
            columns={['Status', 'Cases']}
            rows={complaints.map((row) => ({
              key: val(row, 'status'),
              cells: [
                <Status key="s">{val(row, 'status')}</Status>,
                val(row, 'total'),
              ],
            }))}
          />
        </section>
      </div>
      {trend.length > 0 && (
        <details className="card">
          <summary>Monthly figures</summary>
          <Table
            columns={[
              'Billing month',
              'Usage (kWh)',
              'Billed',
              'Collected against period bills',
            ]}
            rows={trend.map((row) => ({
              key: val(row, 'period'),
              cells: [
                val(row, 'period'),
                val(row, 'usage_kwh'),
                rupees(row.billed),
                rupees(row.paid),
              ],
            }))}
          />
        </details>
      )}
    </>
  );
}
