import Link from 'next/link';
import { Zap } from 'lucide-react';
import type { ReactNode } from 'react';
import { logout } from '@/app/actions';
import { requireActor } from '@/server/auth/session';

const adminLinks = [
  ['consumers', 'Consumers'],
  ['meters', 'Meters'],
  ['readings', 'Readings'],
  ['tariffs', 'Tariffs'],
  ['bills', 'Bills'],
  ['payments', 'Payments'],
  ['complaints', 'Complaints'],
  ['reports', 'Reports'],
  ['enrollment', 'Account invitations'],
];
const consumerLinks = [
  ['profile', 'My profile'],
  ['meters', 'My meters'],
  ['readings', 'My readings'],
  ['bills', 'My bills'],
  ['payments', 'My payments'],
  ['complaints', 'My complaints'],
];

export default async function WorkspaceLayout({
  children,
}: {
  children: ReactNode;
}) {
  const actor = await requireActor();
  const admin = actor.role === 'ADMIN';
  return (
    <div className="workspace">
      <a className="skip" href="#main-content">
        Skip to content
      </a>
      <aside className="workspace-nav">
        <Link href="/workspace" className="wordmark">
          <Zap aria-hidden="true" size={19} /> VoltLedger
        </Link>
        <p className="nav-label">
          {admin ? 'Utility operations' : 'Consumer portal'}
        </p>
        <nav aria-label="Workspace">
          <Link href="/workspace">Overview</Link>
          {(admin ? adminLinks : consumerLinks).map(([slug, label]) => (
            <Link key={slug} href={'/workspace/' + slug}>
              {label}
            </Link>
          ))}
        </nav>
      </aside>
      <div className="workspace-body">
        <header className="topbar">
          <span>{admin ? 'Administrator' : actor.consumerRef}</span>
          <form action={logout}>
            <button className="secondary">Sign out</button>
          </form>
        </header>
        <main id="main-content" className="workspace-main">
          {children}
        </main>
      </div>
    </div>
  );
}
