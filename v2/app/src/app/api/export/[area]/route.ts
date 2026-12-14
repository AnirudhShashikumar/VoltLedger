import { currentActor } from '@/server/auth/session';
import { recordFilter } from '@/server/operations/filters';
import { list } from '@/server/operations/read';
import { publicError } from '@/server/operations/write';
import { toCsv } from '@/lib/csv';

const columns = {
  consumers: ['id', 'reference', 'name', 'status'],
  meters: ['id', 'meter', 'consumer', 'installed', 'status'],
  readings: ['id', 'meter', 'month', 'cumulative_kwh'],
  tariffs: ['month', 'lower_kwh', 'upper_kwh', 'rate'],
  bills: [
    'id',
    'meter',
    'period',
    'due',
    'usage_kwh',
    'billed',
    'paid',
    'outstanding',
    'status',
  ],
  payments: ['id', 'receipt', 'bill_id', 'amount', 'posted_utc', 'method'],
  complaints: ['id', 'subject', 'consumer', 'bill_id', 'status', 'opened_utc'],
} as const;

export async function GET(
  request: Request,
  context: { params: Promise<{ area: string }> },
) {
  try {
    const actor = await currentActor();
    if (!actor) return new Response(null, { status: 401 });
    if (actor.role !== 'ADMIN') return new Response(null, { status: 403 });
    const { area } = await context.params;
    if (!Object.hasOwn(columns, area))
      return new Response(null, { status: 404 });
    const key = area as keyof typeof columns;
    const filter = recordFilter.safeParse(
      Object.fromEntries(new URL(request.url).searchParams),
    );
    if (!filter.success)
      return new Response('Invalid export filters.', { status: 400 });
    const records = await list(key, actor, filter.data, true);
    if (records.length > 500)
      return new Response(
        'Refine the filters before exporting more than 500 records.',
        { status: 422 },
      );
    const fields = [...columns[key]];
    return new Response(
      toCsv(
        fields,
        records.map((row) => fields.map((field) => row[field])),
      ),
      {
        headers: {
          'Content-Type': 'text/csv; charset=utf-8',
          'Content-Disposition':
            'attachment; filename="voltledger-' + key + '.csv"',
          'Cache-Control': 'private, no-store',
          'X-Content-Type-Options': 'nosniff',
        },
      },
    );
  } catch (error) {
    return new Response(null, { status: publicError(error).status });
  }
}
