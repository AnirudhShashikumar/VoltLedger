import Link from 'next/link';
import {
  Activity,
  CircleDollarSign,
  Gauge,
  HandCoins,
  ReceiptText,
  Users,
  type LucideIcon,
} from 'lucide-react';
import { requireActor } from '@/server/auth/session';
import { cutoff, dashboard } from '@/server/operations/read';
import {
  idLink,
  PageHeading,
  rupees,
  Status,
  Table,
  val,
} from '@/components/ledger';
import { Trend } from '@/components/charts';

export default async function Dashboard() {
  const actor = await requireActor();
  const { summary, assets, complaints, recent, trend, billStatuses } =
    await dashboard(actor);
  const { date, fixed } = cutoff();
  const admin = actor.role === 'ADMIN';
  const open = complaints
    .filter((item) => item.status !== 'RESOLVED')
    .reduce((sum, item) => sum + Number(item.total), 0);
  const metrics: [string, string, LucideIcon][] = [
    ['Billed', rupees(summary.billed), ReceiptText],
    ['Collected', rupees(summary.paid), HandCoins],
    ['Outstanding', rupees(summary.outstanding), CircleDollarSign],
    ['Usage', val(summary, 'usage_kwh') + ' kWh', Activity],
    [
      admin ? 'Consumers' : 'Bills',
      String(admin ? assets.consumers : summary.bills),
      Users,
    ],
    ['Meters', val(assets, 'meters'), Gauge],
    ...(admin
      ? [
          ['Bills', val(summary, 'bills'), ReceiptText] as [
            string,
            string,
            LucideIcon,
          ],
        ]
      : []),
  ];
  const chartData = trend.map((row) => ({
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
      <div className="metrics">
        {metrics.map(([name, value, Icon]) => (
          <article className="card metric" key={name}>
            <span className="metric-icon">
              <Icon size={17} aria-hidden="true" />
            </span>
            <p className="muted">{name}</p>
            <p className="metric-value">{value}</p>
          </article>
        ))}
      </div>
      <div className="overview-strip">
        <Link href="/workspace/bills">
          {val(summary, 'overdue')} overdue bills
        </Link>
        <Link href="/workspace/complaints">{open} active complaints</Link>
        {admin && (
          <span>
            {val(summary, 'collection_efficiency')}% collection efficiency
          </span>
        )}
      </div>
      <div className="split">
        <section className="card">
          <h2>Billing and collections</h2>
          {trend.length ? (
            <Trend data={chartData} />
          ) : (
            <p className="empty">No posted bills in this view.</p>
          )}
        </section>
        <section className="card">
          <h2>Monthly consumption</h2>
          {trend.length ? (
            <Trend data={chartData} usage />
          ) : (
            <p className="empty">No measured consumption in this view.</p>
          )}
        </section>
      </div>
      <section className="card">
        <h2>Bill payment status</h2>
        <Table
          columns={['Status', 'Bills']}
          rows={billStatuses.map((row) => ({
            key: val(row, 'status'),
            cells: [
              <Status key="status">{val(row, 'status')}</Status>,
              val(row, 'total'),
            ],
          }))}
        />
      </section>
      {trend.length > 0 && (
        <details className="card">
          <summary>Monthly figures</summary>
          <Table
            columns={[
              'Billing month',
              'Consumption (kWh)',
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
      <div className="split">
        <section className="card">
          <h2>Recent bills</h2>
          <Table
            columns={['Bill', 'Month', 'Amount', 'Status']}
            rows={recent.map((row) => ({
              key: val(row, 'id'),
              cells: [
                <Link key="link" href={idLink('bills', row.id)}>
                  #{val(row, 'id')}
                </Link>,
                val(row, 'period'),
                rupees(row.billed),
                <Status key="status">{val(row, 'status')}</Status>,
              ],
            }))}
          />
        </section>
        <section className="card">
          <h2>Complaint status</h2>
          <Table
            columns={['Status', 'Count']}
            rows={complaints.map((row) => ({
              key: val(row, 'status'),
              cells: [
                <Status key="status">{val(row, 'status')}</Status>,
                val(row, 'total'),
              ],
            }))}
          />
        </section>
      </div>
    </>
  );
}
