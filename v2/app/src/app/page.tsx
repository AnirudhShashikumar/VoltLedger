import { Check, Zap } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

export default function Home() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-3xl items-center px-5 py-12 sm:px-8">
      <section
        aria-labelledby="workspace-title"
        className="w-full rounded-2xl border border-border bg-card p-7 shadow-sm sm:p-10"
      >
        <div className="mb-6 flex items-center gap-3 text-base font-semibold">
          <span className="flex size-9 items-center justify-center rounded-lg bg-accent text-white">
            <Zap aria-hidden="true" className="size-5" />
          </span>
          VoltLedger
        </div>
        <h1
          id="workspace-title"
          className="max-w-xl text-3xl leading-tight font-semibold tracking-tight sm:text-4xl"
        >
          Electricity Bill Management System
        </h1>
        <div className="mt-6 flex flex-wrap items-center gap-x-4 gap-y-3 border-t border-border pt-5">
          {process.env.VOLTLEDGER_MODE === 'smoke' ? (
            <>
              <Badge>
                <Check aria-hidden="true" className="size-4 text-accent" />
                Application workspace ready
              </Badge>
              <p className="text-sm text-muted-foreground">
                Database integration is pending.
              </p>
            </>
          ) : (
            <div className="entry-actions">
              <p>
                Manage readings, bills and payments in one electricity ledger.
              </p>
              <div className="button-row">
                <Link href="/login" className="action">
                  Sign in
                </Link>
                <Link href="/activate" className="secondary">
                  Activate account
                </Link>
              </div>
            </div>
          )}
        </div>
      </section>
    </main>
  );
}
