'use client';

export default function WorkspaceError({ reset }: { reset: () => void }) {
  return (
    <section className="card" role="alert">
      <h1>Records are temporarily unavailable</h1>
      <p>Check that the local database service is running, then retry.</p>
      <button className="action" onClick={reset}>
        Try again
      </button>
    </section>
  );
}
