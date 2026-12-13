import { currentActor } from '@/server/auth/session';
import { reports } from '@/server/operations/read';
import { reportFilter } from '@/server/operations/filters';
import { publicError } from '@/server/operations/write';

export async function GET(request: Request) {
  try {
    const actor = await currentActor();
    if (!actor) return new Response(null, { status: 401 });
    if (actor.role !== 'ADMIN') return new Response(null, { status: 403 });
    const filters = reportFilter.safeParse(
      Object.fromEntries(new URL(request.url).searchParams),
    );
    if (!filters.success) return new Response(null, { status: 400 });
    const { periods } = await reports(
      actor,
      filters.data.first,
      filters.data.last,
    );
    const lines = periods.map((row) =>
      [row.month, row.usage_kwh, row.billed, row.collected].join(','),
    );
    return new Response(
      ['month,usage_kwh,billed_inr,collected_inr', ...lines, ''].join('\r\n'),
      {
        headers: {
          'Content-Type': 'text/csv; charset=utf-8',
          'Content-Disposition':
            'attachment; filename="voltledger-monthly.csv"',
          'Cache-Control': 'private, no-store',
          'X-Content-Type-Options': 'nosniff',
        },
      },
    );
  } catch (error) {
    return new Response(null, { status: publicError(error).status });
  }
}
