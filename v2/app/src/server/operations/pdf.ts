import 'server-only';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import fontkit from '@pdf-lib/fontkit';
import { PDFDocument, rgb } from 'pdf-lib';
import type { Row } from '@/server/db/client';
import { rupees } from '@/lib/money';

const fontPath = path.join(
  process.cwd(),
  'src/assets/fonts/NotoSans-Regular.ttf',
);
let bytes: Promise<Buffer> | undefined;
const read = (row: Row, key: string) => String(row[key] ?? '—');
const money = (row: Row, key: string) => rupees(row[key]);

export async function ledgerPdf(
  kind: 'bills' | 'payments',
  item: Row,
  bands: Row[],
  balance?: Row,
) {
  const pdf = await PDFDocument.create();
  pdf.registerFontkit(fontkit);
  const font = await pdf.embedFont(await (bytes ??= readFile(fontPath)), {
    subset: true,
  });
  const charset = new Set(font.getCharacterSet());
  const clean = (value: string) =>
    Array.from(value.normalize('NFC').replace(/\s+/g, ' '), (char) =>
      charset.has(char.codePointAt(0) ?? 0) ? char : '?',
    ).join('');
  const ink = rgb(0.09, 0.16, 0.12),
    muted = rgb(0.28, 0.36, 0.31),
    pale = rgb(0.93, 0.95, 0.91),
    green = rgb(0.81, 0.92, 0.51),
    white = rgb(1, 1, 1);
  const isBill = kind === 'bills';
  const heading = isBill ? 'Electricity bill' : 'Payment receipt';
  const size: [number, number] = [595.28, 841.89];
  pdf.setTitle(heading + ' #' + read(item, 'id') + ' | VoltLedger');
  pdf.setCreator('VoltLedger');
  let page = pdf.addPage(size),
    y = 702;
  function text(
    value: string,
    x: number,
    top: number,
    height = 10,
    color = ink,
  ) {
    page.drawText(clean(value), {
      x,
      y: top,
      size: height,
      font,
      color,
      maxWidth: Math.max(55, 549 - x),
      lineHeight: height + 4,
    });
  }
  function frame(continued = false) {
    page.drawRectangle({
      x: 0,
      y: 0,
      width: size[0],
      height: size[1],
      color: white,
    });
    page.drawRectangle({
      x: 0,
      y: 744,
      width: size[0],
      height: 98,
      color: ink,
    });
    page.drawRectangle({ x: 46, y: 789, width: 17, height: 17, color: green });
    text('VoltLedger', 72, 790, 15, white);
    text(
      heading + ' #' + read(item, 'id') + (continued ? ' (continued)' : ''),
      46,
      759,
      23,
      white,
    );
    page.drawLine({
      start: { x: 46, y: 58 },
      end: { x: 549, y: 58 },
      thickness: 0.6,
      color: muted,
    });
    text('Academic demonstration ledger', 46, 40, 9, muted);
    text('Page ' + pdf.getPageCount(), 504, 40, 9, muted);
  }
  function gap(height: number) {
    if (y - height < 80) {
      page = pdf.addPage(size);
      y = 702;
      frame(true);
      return true;
    }
    return false;
  }
  function line(value: string, height = 10, color = ink) {
    const count = Math.max(
      1,
      Math.ceil(font.widthOfTextAtSize(clean(value), height) / 465),
    );
    gap(count * (height + 4) + 5);
    text(value, 46, y, height, color);
    y -= count * (height + 4) + 5;
  }
  function field(label: string, value: string) {
    line(label + '   ' + value);
  }
  function total(label: string, value: string) {
    gap(51);
    page.drawRectangle({
      x: 46,
      y: y - 24,
      width: 503,
      height: 42,
      color: pale,
    });
    text(label, 58, y - 7, 11);
    const width = font.widthOfTextAtSize(clean(value), 19);
    text(value, 537 - width, y - 8, 19);
    y -= 49;
  }
  function bandHeader() {
    page.drawRectangle({
      x: 46,
      y: y - 8,
      width: 503,
      height: 24,
      color: pale,
    });
    ['Band (kWh)', 'Units (kWh)', 'Rate (₹/kWh)', 'Charge'].forEach(
      (label, index) => text(label, [56, 223, 335, 453][index]!, y, 9),
    );
    y -= 27;
  }
  frame();
  field('Account holder', read(item, 'consumer'));
  if (isBill) {
    field('Meter', read(item, 'meter'));
    field('Billing period', read(item, 'period'));
    field('Due date', read(item, 'due'));
    if (bands[0]) {
      field(
        'Register readings',
        read(bands[0], 'opening_kwh') +
          ' to ' +
          read(bands[0], 'closing_kwh') +
          ' kWh',
      );
      field('Consumption', read(item, 'usage_kwh') + ' kWh');
      field('Tariff effective', read(bands[0], 'schedule'));
      y -= 7;
      line('Progressive tariff breakdown', 13);
      gap(57);
      bandHeader();
      for (const slab of bands) {
        if (gap(23)) bandHeader();
        [
          read(slab, 'lower_kwh') + ' – ' + String(slab.upper_kwh ?? 'open'),
          read(slab, 'allocated_kwh'),
          money(slab, 'rate_inr_per_kwh'),
          money(slab, 'slab_charge'),
        ].forEach((value, index) =>
          text(value, [56, 223, 335, 453][index]!, y, 10),
        );
        page.drawLine({
          start: { x: 46, y: y - 7 },
          end: { x: 549, y: y - 7 },
          thickness: 0.35,
          color: muted,
        });
        y -= 22;
      }
    }
    y -= 8;
    total('Total billed', money(item, 'billed'));
    field('Payments received', money(item, 'paid'));
    field('Outstanding balance', money(item, 'outstanding'));
  } else {
    field('Receipt reference', read(item, 'receipt'));
    field('Associated bill', '#' + read(item, 'bill_id'));
    field('Posted (UTC)', read(item, 'posted_utc'));
    field('Payment method', read(item, 'method'));
    y -= 10;
    total('Payment recorded', money(item, 'amount'));
    if (balance)
      field('Bill balance at reporting cutoff', money(balance, 'outstanding'));
  }
  return pdf.save();
}
