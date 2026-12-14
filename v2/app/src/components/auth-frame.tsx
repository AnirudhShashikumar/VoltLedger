import type { ReactNode } from 'react';
import { ArrowUpRight, ShieldCheck, Zap } from 'lucide-react';
import Link from 'next/link';
import { Brand } from '@/components/brand';
import { ThemeMenu } from '@/components/preferences';

export function AuthFrame({
  title,
  introduction,
  children,
}: {
  title: string;
  introduction: string;
  children: ReactNode;
}) {
  return (
    <div className="auth-page">
      <header className="auth-header">
        <Brand />
        <div>
          <Link href="/">
            Product overview <ArrowUpRight size={15} aria-hidden="true" />
          </Link>
          <ThemeMenu />
        </div>
      </header>
      <main className="auth-grid">
        <div className="auth-story">
          <div className="auth-pattern" aria-hidden="true">
            <Zap size={180} strokeWidth={0.65} />
          </div>
          <div className="auth-story-copy">
            <ShieldCheck size={25} aria-hidden="true" />
            <p>Your electricity records, in one place.</p>
          </div>
        </div>
        <section className="auth-form">
          <div className="auth-content">
            <h1>{title}</h1>
            <p className="muted">{introduction}</p>
            {children}
          </div>
        </section>
      </main>
    </div>
  );
}
