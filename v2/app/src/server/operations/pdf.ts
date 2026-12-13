import 'server-only';

import { PDFDocument, StandardFonts, rgb } from 'pdf-lib';
import type { Row } from '@/server/db/client';

const read = (row: Row, key: string) => String(row[key] ?? '—');

export async function ledgerPdf(
  kind: 'bills' | 'payments',
  item: Row,
  bands: Row[],
  balance?: Row,
) {
  const doc = await PDFDocument.create();
  const regular = await doc.embedFont(StandardFonts.Helvetica);
  const bold = await doc.embedFont(StandardFonts.HelveticaBold);
  const blue = rgb(0.12, 0.25, 0.55);
  const ink = rgb(0.08, 0.13, 0.22);
  const charset = new Set(regular.getCharacterSet());
  const clean = (value: string) =>
    Array.from(value.normalize('NFC').replace(/\s+/g, ' '), (char) =>
      charset.has(char.codePointAt(0) ?? 0) ? char : '?',
    ).join('');
  const heading = kind === 'bills' ? 'Electricity bill' : 'Payment receipt';
  doc.setTitle('VoltLedger ' + heading);
  doc.setCreator('VoltLedger');
  let page = doc.addPage([595.28, 841.89]);
  let y = 785;
  const line = (value: string, size = 11, strong = false) => {
    const font = strong ? bold : regular;
    const text = clean(value);
    if (y < 56) {
      page = doc.addPage([595.28, 841.89]);
      y = 785;
    }
    page.drawText(text, {
      x: 48,
      y,
      size,
      font,
      color: strong ? blue : ink,
      maxWidth: 499,
      lineHeight: size + 4,
    });
    y -=
      Math.max(1, Math.ceil(font.widthOfTextAtSize(text, size) / 485)) *
        (size + 4) +
      4;
  };
  const field = (label: string, key: string) =>
    line(label + '  ' + read(item, key));
  line('VoltLedger', 20, true);
  line(heading + ' #' + read(item, 'id'), 27, true);
  line('Academic demonstration ledger', 10);
  y -= 14;
  field('Consumer', 'consumer');
  if (kind === 'bills') {
    field('Meter', 'meter');
    field('Opening month', 'period');
    field('Due date', 'due');
    if (bands[0]) {
      line(
        'Register readings  ' +
          read(bands[0], 'opening_kwh') +
          ' to ' +
          read(bands[0], 'closing_kwh') +
          ' kWh',
      );
      field('Consumption (kWh)', 'usage_kwh');
      line('Tariff effective month  ' + read(bands[0], 'schedule'), 12, true);
      for (const slab of bands) {
        line(
          read(slab, 'lower_kwh') +
            ' to ' +
            String(slab.upper_kwh ?? 'unlimited') +
            ' kWh  |  ' +
            read(slab, 'allocated_kwh') +
            ' kWh x INR ' +
            read(slab, 'rate_inr_per_kwh') +
            '  |  INR ' +
            read(slab, 'slab_charge'),
        );
      }
    }
    line('Total billed INR ' + read(item, 'billed'), 14, true);
    field('Paid INR', 'paid');
    field('Outstanding INR', 'outstanding');
  } else {
    field('Receipt', 'receipt');
    field('Associated bill', 'bill_id');
    field('Posted (UTC)', 'posted_utc');
    field('Method', 'method');
    line('Payment INR ' + read(item, 'amount'), 14, true);
    if (balance)
      line(
        'Bill balance at reporting cutoff INR ' + read(balance, 'outstanding'),
      );
  }
  return doc.save();
}
