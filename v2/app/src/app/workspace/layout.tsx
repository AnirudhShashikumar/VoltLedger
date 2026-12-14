import Link from 'next/link';
import { ChevronDown, CircleUserRound } from 'lucide-react';
import type { ReactNode } from 'react';
import { logout } from '@/app/actions';
import { requireActor } from '@/server/auth/session';
import { ThemeMenu } from '@/components/preferences';
import { DisplayDensity } from '@/components/display-density';
import { CommandPalette } from '@/components/command-palette';
import { WorkspaceNav } from '@/components/workspace-nav';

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
      <WorkspaceNav admin={admin} />
      <div className="workspace-body">
        <header className="topbar">
          <Link href="/workspace" className="topbar-home">
            {admin ? 'Operations centre' : 'My electricity account'}
          </Link>
          <div className="topbar-tools">
            <CommandPalette admin={admin} />
            <ThemeMenu />
            <details className="popover account-menu">
              <summary>
                <CircleUserRound size={18} aria-hidden="true" />
                <span>{admin ? 'Administrator' : actor.consumerRef}</span>
                <ChevronDown size={14} aria-hidden="true" />
              </summary>
              <div className="popover-panel">
                <p>
                  {admin ? 'Administrator workspace' : 'Consumer workspace'}
                </p>
                <DisplayDensity />
              </div>
            </details>
            <form className="quick-signout" action={logout}>
              <button className="text-action">Sign out</button>
            </form>
          </div>
        </header>
        <main id="main-content" className="workspace-main">
          {children}
        </main>
      </div>
    </div>
  );
}
