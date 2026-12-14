const groups = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });

export function rupees(value: unknown) {
  const raw = String(value ?? '0.00');
  const match = /^(-?)(\d+)(?:\.(\d+))?$/.exec(raw);
  if (!match) return '₹' + raw;
  const [, sign, whole, fraction] = match;
  return (
    sign +
    '₹' +
    groups.format(BigInt(whole ?? '0')) +
    '.' +
    (fraction ?? '').padEnd(2, '0')
  );
}
