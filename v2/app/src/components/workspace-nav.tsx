'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useRef, useState } from 'react';
import {
  BellRing,
  ChartNoAxesCombined,
  ChevronLeft,
  ChevronsUpDown,
  CircleHelp,
  Gauge,
  LayoutGrid,
  ListChecks,
  Menu,
  ReceiptText,
  ScanLine,
  SlidersHorizontal,
  Ticket,
  UserRound,
  Users,
  Wallet,
  X,
} from 'lucide-react';
import { Brand } from '@/components/brand';

const entries = {
  '': ['Overview', LayoutGrid],
  attention: ['Attention', BellRing],
  consumers: ['Consumers', Users],
  meters: ['Meters', Gauge],
  readings: ['Readings', ScanLine],
  tariffs: ['Tariffs', SlidersHorizontal],
  bills: ['Bills', ReceiptText],
  payments: ['Payments', Wallet],
  complaints: ['Complaints', CircleHelp],
  reports: ['Reports', ChartNoAxesCombined],
  enrollment: ['Account invitations', Ticket],
  profile: ['My profile', UserRound],
} as const;
type Slug = keyof typeof entries;
const office: [string, Slug[]][] = [
  ['Workspace', ['', 'attention', 'reports']],
  ['Operations', ['consumers', 'meters', 'readings', 'tariffs']],
  ['Ledger & service', ['bills', 'payments', 'complaints']],
  ['Administration', ['enrollment']],
];
const consumer: [string, Slug[]][] = [
  ['Workspace', ['', 'profile', 'attention']],
  ['Electricity', ['bills', 'payments', 'meters', 'readings']],
  ['Support', ['complaints']],
];

export function WorkspaceNav({ admin }: { admin: boolean }) {
  const path = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  function content(mobile: boolean) {
    return (
      <>
        <div className="rail-head">
          <Brand href="/workspace" />
          {mobile ? (
            <button
              className="icon-action"
              type="button"
              aria-label="Close navigation"
              onClick={() => dialog.current?.close()}
            >
              <X size={18} />
            </button>
          ) : (
            <button
              className="icon-action rail-collapse"
              type="button"
              aria-label={
                collapsed ? 'Expand navigation' : 'Collapse navigation'
              }
              aria-expanded={!collapsed}
              onClick={() => setCollapsed(!collapsed)}
            >
              <ChevronLeft size={16} />
            </button>
          )}
        </div>
        <div className="rail-identity">
          <ListChecks size={16} aria-hidden="true" />
          <span>{admin ? 'Utility operations' : 'Consumer portal'}</span>
          <ChevronsUpDown size={13} aria-hidden="true" />
        </div>
        <nav aria-label={mobile ? 'Mobile workspace' : 'Workspace'}>
          {(admin ? office : consumer).map(([group, slugs]) => (
            <div className="nav-group" key={group}>
              <p>{group}</p>
              {slugs.map((slug) => {
                const [label, Icon] = entries[slug];
                const href = slug ? '/workspace/' + slug : '/workspace';
                return (
                  <Link
                    aria-label={label}
                    key={slug}
                    href={href}
                    aria-current={path === href ? 'page' : undefined}
                    title={collapsed ? label : undefined}
                    onClick={() => {
                      if (mobile) dialog.current?.close();
                    }}
                  >
                    <Icon size={17} aria-hidden="true" />
                    <span>{label}</span>
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>
      </>
    );
  }
  return (
    <>
      <aside className="workspace-nav" data-collapsed={collapsed}>
        {content(false)}
      </aside>
      <button
        className="icon-action mobile-nav-trigger"
        type="button"
        aria-label="Open navigation"
        onClick={() => dialog.current?.showModal()}
      >
        <Menu size={21} />
      </button>
      <dialog
        className="mobile-nav-dialog"
        ref={dialog}
        aria-label="Workspace navigation"
      >
        {content(true)}
      </dialog>
    </>
  );
}
