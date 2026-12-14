import { administerInvitation, submit } from '@/app/actions';
import { ActionForm } from '@/components/action-form';
import { Field, Hidden, val, type Values } from '@/components/ledger';
import type { Area } from '@/server/operations/read';

const positiveId = { type: 'number' };
const dec = '[0-9]+([.][0-9]+)?';

function ConsumerFields({ row = {} }: { row?: Values }) {
  return (
    <>
      <Field name="name" value={val(row, 'name')} max={120}>
        Full name
      </Field>
      <Field name="phone" value={val(row, 'phone')} max={24} type="tel">
        Phone
      </Field>
      <Field
        name="email"
        value={val(row, 'email')}
        max={254}
        type="email"
        required={false}
      >
        Email (optional)
      </Field>
      <Field name="address" value={val(row, 'address')} max={255}>
        Postal address
      </Field>
    </>
  );
}

export function Enrollment() {
  return (
    <section className="card">
      <h2>Create a consumer invitation</h2>
      <p>
        Confirm the consumer’s identity before sharing the activation code
        privately.
      </p>
      <ActionForm action={administerInvitation} label="Create invitation">
        <Field name="reference" max={24}>
          Consumer reference
        </Field>
        <Field
          name="username"
          max={40}
          pattern={'[A-Za-z0-9][A-Za-z0-9._\\-]{2,39}'}
        >
          Username
        </Field>
      </ActionForm>
    </section>
  );
}

export function DetailCommands({ area, row }: { area: Area; row: Values }) {
  switch (area) {
    case 'consumers':
      return (
        <div className="split">
          <section className="card">
            <h2>Update consumer</h2>
            <ActionForm
              command="update-consumer"
              action={submit}
              label="Save changes"
            >
              <Hidden name="id" value={row.id} />
              <Hidden name="revision" value={row.revision} />
              <ConsumerFields row={row} />
              <label>
                Status
                <select name="status" defaultValue={val(row, 'status')}>
                  <option value="ACTIVE">Active</option>
                  <option value="INACTIVE">Inactive</option>
                </select>
              </label>
            </ActionForm>
          </section>
          <section className="card">
            <h2>Delete consumer</h2>
            <p>
              Deletion requires a non-canonical consumer with no meters,
              complaints or account binding.
            </p>
            <ActionForm
              command="delete-consumer"
              action={submit}
              label="Delete consumer"
              confirm={'Delete consumer ' + val(row, 'reference') + '?'}
            >
              <Hidden name="id" value={row.id} />
            </ActionForm>
          </section>
        </div>
      );
    case 'meters':
      return (
        row.status === 'ACTIVE' && (
          <section className="card">
            <h2>Retire meter</h2>
            <p>Retirement preserves its readings and posted bills.</p>
            <ActionForm
              command="retire-meter"
              action={submit}
              label="Retire meter"
              confirm={'Retire meter ' + val(row, 'meter') + '?'}
            >
              <Hidden name="id" value={row.id} />
            </ActionForm>
          </section>
        )
      );
    case 'complaints': {
      const open = row.status === 'OPEN';
      if (!open && row.status !== 'IN_PROGRESS') return null;
      return (
        <section className="card">
          <h2>Complaint workflow</h2>
          {open && (
            <ActionForm
              command="transition"
              action={submit}
              label="Move to in progress"
            >
              <Hidden name="id" value={row.id} />
              <Hidden name="expected" value="OPEN" />
              <Hidden name="status" value="IN_PROGRESS" />
              <Hidden name="note" value="" />
            </ActionForm>
          )}
          <ActionForm
            command="transition"
            action={submit}
            label="Resolve complaint"
          >
            <Hidden name="id" value={row.id} />
            <Hidden name="expected" value={row.status} />
            <Hidden name="status" value="RESOLVED" />
            <label>
              Resolution note
              <textarea name="note" maxLength={500} required />
            </label>
          </ActionForm>
        </section>
      );
    }
    default:
      return null;
  }
}

export function CreateForm({
  area,
  admin,
  ownedBills = [],
  selectedBill,
  paymentBill,
  issueMeter,
  issueMonth,
}: {
  area: Area;
  admin: boolean;
  ownedBills?: Values[];
  selectedBill?: string | undefined;
  paymentBill?: Values | undefined;
  issueMeter?: number | undefined;
  issueMonth?: string | undefined;
}) {
  if (!admin) {
    if (area !== 'complaints') return null;
    return (
      <section className="card">
        <h2>File a complaint</h2>
        <ActionForm
          command="file-complaint"
          action={submit}
          label="Submit complaint"
        >
          <label>
            Bill (optional)
            <select name="bill" defaultValue={selectedBill ?? ''}>
              <option value="">General complaint</option>
              {ownedBills.map((row) => (
                <option key={val(row, 'id')} value={val(row, 'id')}>
                  #{val(row, 'id')} · {val(row, 'meter')} · {val(row, 'period')}
                </option>
              ))}
            </select>
          </label>
          <Field name="subject" max={120}>
            Subject
          </Field>
          <label>
            Description
            <textarea name="description" required maxLength={1000} />
          </label>
        </ActionForm>
      </section>
    );
  }
  const form = (() => {
    switch (area) {
      case 'consumers':
        return {
          command: 'create-consumer',
          label: 'Create consumer',
          fields: (
            <>
              <Field name="reference" max={24}>
                Consumer reference
              </Field>
              <ConsumerFields />
            </>
          ),
        };
      case 'meters':
        return {
          command: 'register-meter',
          label: 'Register meter',
          fields: (
            <>
              <Field name="owner" {...positiveId}>
                Consumer ID
              </Field>
              <Field name="meter" max={32}>
                Meter number
              </Field>
              <Field name="installed" type="date">
                Installation date
              </Field>
            </>
          ),
        };
      case 'readings':
        return {
          command: 'record-reading',
          label: 'Save reading',
          fields: (
            <>
              <p className="muted">
                Enter a first-of-month observation. A posted bill keeps its
                boundary readings fixed.
              </p>
              <Field name="meter" {...positiveId}>
                Meter ID
              </Field>
              <Field name="month" type="date">
                Observation month
              </Field>
              <Field name="reading" pattern={dec}>
                Cumulative reading (kWh)
              </Field>
              <label>
                Operation
                <select name="correct">
                  <option value="0">New observation</option>
                  <option value="1">Correct an unused observation</option>
                </select>
              </label>
            </>
          ),
        };
      case 'tariffs':
        return {
          command: 'publish-tariff',
          label: 'Publish tariff',
          fields: (
            <>
              <p className="muted">
                Use first-of-month dates and one lower breakpoint and INR/kWh
                rate per line. Academic sample rates.
              </p>
              <Field name="month" type="date">
                Effective month
              </Field>
              <label>
                Breakpoints and rates
                <textarea
                  name="bands"
                  required
                  maxLength={4096}
                  placeholder={'0,4.20\n100,5.30'}
                />
              </label>
            </>
          ),
        };
      case 'bills':
        return {
          command: 'issue-bill',
          label: 'Generate bill',
          fields: (
            <>
              <Field
                name="meter"
                {...positiveId}
                value={issueMeter ? String(issueMeter) : ''}
              >
                Meter ID
              </Field>
              <Field
                name="month"
                type="date"
                value={issueMonth ? issueMonth + '-01' : ''}
              >
                Opening month
              </Field>
              <Field name="issued" type="date">
                Issue date
              </Field>
              <Field name="due" type="date" required={false}>
                Due date (optional)
              </Field>
            </>
          ),
        };
      case 'payments':
        return {
          command: 'post-payment',
          label: 'Record payment',
          fields: (
            <>
              <Field
                name="bill"
                {...positiveId}
                value={paymentBill ? val(paymentBill, 'id') : ''}
              >
                Bill ID
              </Field>
              <Field name="reference" max={32}>
                Receipt reference
              </Field>
              <Field
                name="amount"
                pattern={dec}
                value={paymentBill ? val(paymentBill, 'outstanding') : ''}
              >
                Amount (INR)
              </Field>
              <label>
                Payment method
                <select name="method">
                  <option>CASH</option>
                  <option>UPI</option>
                  <option>BANK_TRANSFER</option>
                </select>
              </label>
              <p className="muted">
                Records an academic ledger payment. No funds are transferred.
              </p>
            </>
          ),
        };
      default:
        return null;
    }
  })();
  if (!form) return null;
  return (
    <details className="card operation" open={area === 'consumers'}>
      <summary>{form.label}</summary>
      <ActionForm command={form.command} action={submit} label={form.label}>
        {form.fields}
      </ActionForm>
    </details>
  );
}
