import { NextResponse } from 'next/server';
import { currentActor, requireOrigin } from '@/server/auth/session';
import { recordFilter } from '@/server/operations/filters';
import { areaInfo, areaOf, list } from '@/server/operations/read';
import {
  commandOf,
  execute,
  OperationError,
  publicError,
} from '@/server/operations/write';

const reply = (body: unknown, status = 200) =>
  NextResponse.json(body, {
    status,
    headers: { 'Cache-Control': 'private, no-store' },
  });
type Context = { params: Promise<{ area: string }> };

async function readInput(request: Request): Promise<unknown> {
  const reader = request.body?.getReader();
  const decoder = new TextDecoder('utf-8', { fatal: true });
  let size = 0;
  let body = '';
  try {
    if (!reader) throw new Error('Missing body');
    for (;;) {
      const part = await reader.read();
      if (part.done) break;
      size += part.value.byteLength;
      if (size > 12000) {
        await reader.cancel();
        throw new OperationError('Request exceeds the size limit.', 413);
      }
      body += decoder.decode(part.value, { stream: true });
    }
    return JSON.parse(body + decoder.decode());
  } catch (error) {
    if (error instanceof OperationError) throw error;
    throw new OperationError('Invalid JSON.', 400);
  } finally {
    reader?.releaseLock();
  }
}

export async function GET(request: Request, context: Context) {
  try {
    const actor = await currentActor();
    if (!actor) return reply({ error: 'Sign in to access records.' }, 401);
    const area = areaOf((await context.params).area);
    if (!area || (area === 'profile' && actor.role !== 'CONSUMER'))
      return reply({ error: 'Record unavailable.' }, 404);
    if (areaInfo(area).admin && actor.role !== 'ADMIN')
      return reply({ error: 'Access denied.' }, 403);
    const filter = recordFilter.safeParse(
      Object.fromEntries(new URL(request.url).searchParams),
    );
    if (!filter.success) return reply({ error: 'Invalid filter.' }, 400);
    const data = await list(area, actor, filter.data);
    if (filter.data.id && data.length === 0)
      return reply({ error: 'Record unavailable.' }, 404);
    return reply({
      data: data.slice(0, 25),
      page: filter.data.page,
      hasMore: data.length > 25,
    });
  } catch (error) {
    const safe = publicError(error);
    return reply({ error: safe.message }, safe.status);
  }
}

export async function POST(request: Request, context: Context) {
  try {
    const actor = await currentActor();
    if (!actor) return reply({ error: 'Sign in to update records.' }, 401);
    try {
      await requireOrigin();
    } catch {
      return reply({ error: 'Request origin rejected.' }, 403);
    }
    if (
      !/^application\/json\b/i.test(request.headers.get('content-type') ?? '')
    )
      return reply({ error: 'Use application/json.' }, 415);
    const command = commandOf((await context.params).area);
    if (!command) return reply({ error: 'Operation unavailable.' }, 404);
    await execute(command, await readInput(request), actor);
    return reply({ success: true }, command.startsWith('create-') ? 201 : 200);
  } catch (error) {
    const safe = publicError(error);
    return reply({ error: safe.message }, safe.status);
  }
}
