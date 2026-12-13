import { currentActor } from '@/server/auth/session';
import { billBreakdown, list } from '@/server/operations/read';
import { recordId } from '@/server/operations/filters';
import { ledgerPdf } from '@/server/operations/pdf';
import { publicError } from '@/server/operations/write';

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ area: string; id: string }> },
) {
  try {
    const actor = await currentActor();
    if (!actor) return new Response(null, { status: 401 });
    const raw = await params;
    const area = raw.area;
    const parsed = recordId.safeParse(raw.id);
    if (!parsed.success || (area !== 'bills' && area !== 'payments'))
      return new Response(null, { status: 404 });
    const id = parsed.data;
    const [item] = await list(area, actor, { id });
    if (!item) return new Response(null, { status: 404 });
    const bands = area === 'bills' ? await billBreakdown(actor, id) : [];
    if (area === 'bills' && Number(bands[0]?.reconciles) !== 1)
      return new Response(null, { status: 409 });
    const balance =
      area === 'payments'
        ? (await list('bills', actor, { id: Number(item.bill_id) }))[0]
        : undefined;
    const bytes = await ledgerPdf(area, item, bands, balance);
    return new Response(new Uint8Array(bytes), {
      headers: {
        'Content-Type': 'application/pdf',
        'Content-Disposition':
          'attachment; filename="voltledger-' +
          (area === 'bills' ? 'bill-' : 'receipt-') +
          id +
          '.pdf"',
        'Cache-Control': 'private, no-store',
        'X-Content-Type-Options': 'nosniff',
      },
    });
  } catch (error) {
    return new Response(null, { status: publicError(error).status });
  }
}
