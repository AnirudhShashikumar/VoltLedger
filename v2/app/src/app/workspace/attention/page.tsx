import Link from 'next/link';
import { requireActor } from '@/server/auth/session';
import { attentionRecords, cutoff } from '@/server/operations/read';
import {
  idLink,
  PageHeading,
  rupees,
  Status,
  Table,
  val,
} from '@/components/ledger';

export default async function AttentionPage() {
  const actor = await requireActor();
  const { balances, cases, periods, schedules } = await attentionRecords(actor);
  const admin = actor.role === 'ADMIN';
  return (
    <>
      <PageHeading
        title={admin ? 'Operational attention' : 'Account updates'}
        description={
          'Derived from current ledger records · ' +
          cutoff().date +
          ' Asia/Kolkata'
        }
      />
      <div className="split">
        <section className="card">
          <h2>Outstanding bills</h2>
          <Table
            empty="No balances require attention."
            columns={['Bill', 'Due', 'Balance', 'Status']}
            rows={balances.map((row) => ({
              key: val(row, 'id'),
              cells: [
                <Link key="id" href={idLink('bills', row.id)}>
                  #{val(row, 'id')}
                </Link>,
                val(row, 'due'),
                rupees(row.outstanding),
                row.overdue ? <Status key="s">OVERDUE</Status> : 'Due',
              ],
            }))}
          />
        </section>
        <section className="card">
          <h2>{admin ? 'Unresolved complaints' : 'Resolved complaints'}</h2>
          <Table
            columns={['Complaint', 'Age (days)', 'Status']}
            rows={cases.map((row) => ({
              key: val(row, 'id'),
              cells: [
                <Link key="case" href={idLink('complaints', row.id)}>
                  {val(row, 'subject')}
                </Link>,
                val(row, 'elapsed_days'),
                <Status key="status">{val(row, 'status')}</Status>,
              ],
            }))}
          />
        </section>
      </div>
      {admin && (
        <div className="split">
          <section className="card">
            <h2>Latest closed period</h2>
            <Table
              empty="No listed meter exceptions in the latest closed period."
              columns={['Meter', 'Period', 'Review']}
              rows={periods.map((row) => ({
                key: val(row, 'id'),
                cells: [
                  val(row, 'meter'),
                  val(row, 'period'),
                  <Link
                    key="review"
                    href={
                      '/workspace/bills/eligibility?meter=' +
                      row.id +
                      '&month=' +
                      val(row, 'period').slice(0, 7)
                    }
                  >
                    {val(row, 'exception')}
                  </Link>,
                ],
              }))}
            />
          </section>
          <section className="card">
            <h2>Future tariff schedules</h2>
            <Table
              columns={['Effective month']}
              rows={schedules.map((row) => ({
                key: val(row, 'effective_month'),
                cells: [
                  <Link
                    key="tariff"
                    href={
                      '/workspace/tariffs?month=' +
                      val(row, 'effective_month').slice(0, 7)
                    }
                  >
                    {val(row, 'effective_month')}
                  </Link>,
                ],
              }))}
            />
          </section>
        </div>
      )}
    </>
  );
}
