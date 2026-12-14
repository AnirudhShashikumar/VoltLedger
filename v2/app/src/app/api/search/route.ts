import { currentActor } from '@/server/auth/session';
import { globalSearch, searchTerm } from '@/server/operations/search';
import { publicError } from '@/server/operations/write';

const send = (body: unknown, status = 200) =>
  Response.json(body, {
    status,
    headers: { 'Cache-Control': 'private, no-store' },
  });

export async function GET(request: Request) {
  try {
    const actor = await currentActor();
    if (!actor) return send({ error: 'Sign in to search records.' }, 401);
    const q = searchTerm.safeParse(new URL(request.url).searchParams.get('q'));
    if (!q.success) return send({ error: 'Enter 2 to 64 characters.' }, 400);
    return send({ results: await globalSearch(actor, q.data) });
  } catch (error) {
    const safe = publicError(error);
    return send({ error: safe.message }, safe.status);
  }
}
