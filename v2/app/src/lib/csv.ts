export function csvCell(value: unknown) {
  const raw = String(value ?? '');
  const escaped =
    /^[\s\u0000-\u001f]*[=+@-]|^[\t\r\n]/u.test(raw) &&
    !(typeof value === 'number')
      ? "'" + raw
      : raw;
  return '"' + escaped.replaceAll('"', '""') + '"';
}

export function toCsv(columns: string[], values: unknown[][]) {
  return (
    [columns, ...values].map((row) => row.map(csvCell).join(',')).join('\r\n') +
    '\r\n'
  );
}
