import Link from 'next/link';

export default function WorkspaceNotFound() {
  return (
    <section className="card">
      <h1>Page unavailable</h1>
      <p className="muted">Try opening a record from your workspace.</p>
      <div className="button-row">
        <Link href="/workspace" className="secondary">
          Back to overview
        </Link>
      </div>
    </section>
  );
}
