import Link from 'next/link';
import { Zap } from 'lucide-react';

export function Brand({ href = '/' }: { href?: string }) {
  return (
    <Link href={href} className="brand">
      <span className="brand-mark">
        <Zap aria-hidden="true" size={19} strokeWidth={2.5} />
      </span>
      <span>
        VoltLedger<span className="brand-period">.</span>
      </span>
    </Link>
  );
}
