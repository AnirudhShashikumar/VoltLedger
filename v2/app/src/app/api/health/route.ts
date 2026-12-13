import { rows } from '@/server/db/client';

export const dynamic = 'force-dynamic';

export async function GET() {
  try {
    await Promise.all([
      rows('ADMIN', 'SELECT 1 AS ready'),
      rows('CONSUMER', 'SELECT 1 AS ready'),
    ]);
    return Response.json(
      { status: 'ready' },
      { headers: { 'Cache-Control': 'no-store' } },
    );
  } catch {
    return Response.json(
      { status: 'unavailable' },
      { status: 503, headers: { 'Cache-Control': 'no-store' } },
    );
  }
}
