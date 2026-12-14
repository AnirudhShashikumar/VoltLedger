import Link from 'next/link';
import type { ReactNode } from 'react';

export type Values = Record<string, unknown>;
export { rupees } from '@/lib/money';
export const val = (row: Values, key: string) => String(row[key] ?? '');
export const idLink = (area: string, id: unknown) =>
  '/workspace/' + area + '?id=' + encodeURIComponent(String(id));

export function PageHeading({
  title,
  description,
}: {
  title: string;
  description?: string | undefined;
}) {
  return (
    <header className="page-heading">
      <Link href="/workspace" className="breadcrumb">
        Workspace
      </Link>
      <h1>{title}</h1>
      {description && <p className="muted">{description}</p>}
    </header>
  );
}

export function Status({ children }: { children: string }) {
  const style = ['ACTIVE', 'PAID', 'RESOLVED'].includes(children)
    ? 'status-good'
    : ['OVERDUE', 'UNPAID', 'INACTIVE'].includes(children)
      ? 'status-bad'
      : 'status-neutral';
  return (
    <span className={'status ' + style}>
      {children.toLowerCase().replace('_', ' ')}
    </span>
  );
}

export function Table({
  columns,
  rows,
  empty = 'No records match this view.',
}: {
  columns: string[];
  rows: { key: string; cells: ReactNode[] }[];
  empty?: string;
}) {
  if (!rows.length) return <p className="empty">{empty}</p>;
  const numeric = columns.map((column) =>
    /kWh|INR|Billed|Outstanding|Collected|Amount|Count|^Paid$|^Cases$|^Age \(days\)$/.test(
      column,
    ),
  );
  return (
    <div
      className="table-scroll"
      role="region"
      aria-label="Data table"
      tabIndex={0}
    >
      <table>
        <thead>
          <tr>
            {columns.map((column, index) => (
              <th
                scope="col"
                key={column}
                className={numeric[index] ? 'number-cell' : undefined}
              >
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key}>
              {row.cells.map((cell, index) => (
                <td
                  key={index}
                  className={numeric[index] ? 'number-cell' : undefined}
                >
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Details({
  row,
  fields,
}: {
  row: Values;
  fields: [string, string][];
}) {
  return (
    <dl className="details">
      {fields.map(([key, label]) => (
        <div key={key}>
          <dt>{label}</dt>
          <dd>{val(row, key) || '—'}</dd>
        </div>
      ))}
    </dl>
  );
}

export function Field({
  name,
  children,
  value,
  type = 'text',
  required = true,
  max,
  pattern,
}: {
  name: string;
  children: ReactNode;
  value?: string;
  type?: string;
  required?: boolean;
  max?: number;
  pattern?: string;
}) {
  return (
    <label>
      {children}
      <input
        name={name}
        type={type}
        defaultValue={value}
        required={required}
        maxLength={max}
        pattern={pattern}
        min={type === 'number' ? 1 : undefined}
      />
    </label>
  );
}

export function Hidden({ name, value }: { name: string; value: unknown }) {
  return <input type="hidden" name={name} value={String(value)} />;
}
