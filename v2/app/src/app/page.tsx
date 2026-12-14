import {
  ArrowDown,
  ArrowRight,
  ChartNoAxesCombined,
  Check,
  Gauge,
  Layers3,
  LockKeyhole,
  Zap,
} from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Brand } from '@/components/brand';
import { ThemeMenu } from '@/components/preferences';
import Image from 'next/image';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

const features = [
  {
    id: 'billing',
    label: 'Billing transparency',
    icon: Layers3,
    text: 'See how every rupee was calculated. Each bill connects its opening and closing readings to the tariff in force for that billing period.',
  },
  {
    id: 'operations',
    label: 'Operational intelligence',
    icon: ChartNoAxesCombined,
    text: 'Track collections, meter activity and open complaints. Move from a dashboard total to the records that explain it.',
  },
  {
    id: 'consumer',
    label: 'Consumer self-service',
    icon: Gauge,
    text: 'Find your next due date, compare usage, download bills and receipts, and follow up on a service request.',
  },
  {
    id: 'integrity',
    label: 'Data integrity',
    icon: LockKeyhole,
    text: 'Role-based access protects consumer records. MySQL enforces relationships, calculates charges and guards payment balances.',
  },
];

export default function Home() {
  if (process.env.VOLTLEDGER_MODE === 'smoke')
    return (
      <main className="mx-auto flex min-h-dvh max-w-3xl items-center px-5 py-12 sm:px-8">
        <section className="card w-full">
          <div className="flex items-center gap-3">
            <Zap size={19} aria-hidden="true" />
            VoltLedger
          </div>
          <h1 className="my-5 text-3xl font-semibold">
            Electricity Bill Management System
          </h1>
          <Badge>
            <Check aria-hidden="true" className="size-4 text-accent" />
            Application workspace ready
          </Badge>
          <p className="muted mt-3">Database integration is pending.</p>
        </section>
      </main>
    );

  return (
    <div className="public-site">
      <header className="public-header">
        <div className="public-width masthead">
          <Brand />
          <nav aria-label="Product">
            <a href="#capabilities">Capabilities</a>
            <a href="#integrity">Data integrity</a>
          </nav>
          <div className="public-actions">
            <ThemeMenu />
            <Link href="/login" className="secondary">
              Sign in <ArrowRight size={16} aria-hidden="true" />
            </Link>
          </div>
        </div>
      </header>
      <main>
        <section className="hero public-width">
          <div className="hero-copy">
            <span className="hero-kicker">
              <Zap size={15} aria-hidden="true" /> Electricity Bill Management
              System
            </span>
            <h1>
              Electricity billing,
              <br />
              down to the <em>last unit.</em>
            </h1>
            <p>
              Follow the meter reading, check the tariff and reconcile the
              payment in one electricity ledger.
            </p>
            <div className="button-row">
              <Link href="/login?portal=admin" className="action">
                Administrator sign-in{' '}
                <ArrowRight size={17} aria-hidden="true" />
              </Link>
              <Link href="/login?portal=consumer" className="secondary">
                Consumer sign-in
              </Link>
            </div>
            <a className="hero-scroll" href="#capabilities">
              <ArrowDown size={16} aria-hidden="true" /> Explore the platform
            </a>
          </div>
          <figure className="hero-showcase">
            <div className="preview-bar">
              <span className="preview-signal" />
              VoltLedger <span>Operations workspace</span>
            </div>
            <Image
              src="/apex-workspace.webp"
              width={1360}
              height={895}
              alt="VoltLedger operations dashboard showing billed amounts, collections and monthly consumption"
              preload
            />
            <figcaption>
              Captured from VoltLedger using synthetic demonstration records.
            </figcaption>
          </figure>
        </section>
        <section
          className="capabilities public-width"
          id="capabilities"
          aria-labelledby="capability-title"
        >
          <h2 id="capability-title">From the meter to the account</h2>
          <div className="feature-grid">
            {features.map(({ id, label, icon: Icon, text }) => (
              <article id={id} key={id}>
                <Icon aria-hidden="true" size={23} />
                <h3>{label}</h3>
                <p>{text}</p>
              </article>
            ))}
          </div>
        </section>
      </main>
      <footer className="public-footer">
        <div className="public-width">
          <Brand />
          <p>DBMS mini-project · BMS Institute of Technology and Management</p>
          <Link href="/activate">
            Activate an invited account{' '}
            <ArrowRight aria-hidden="true" size={14} />
          </Link>
        </div>
      </footer>
    </div>
  );
}
