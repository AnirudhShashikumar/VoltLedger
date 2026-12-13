import Link from 'next/link';
import { ActionForm } from '@/components/action-form';
import { login } from '@/app/actions';

export default async function Login({
  searchParams,
}: {
  searchParams: Promise<{ activated?: string }>;
}) {
  const { activated } = await searchParams;
  return (
    <main className="entry">
      <section className="panel">
        <Link href="/" className="wordmark">
          VoltLedger
        </Link>
        <h1>Sign in</h1>
        <p className="muted">Access your electricity billing workspace.</p>
        {activated === '1' && (
          <p className="notice success" role="status">
            Account activated. Sign in to continue.
          </p>
        )}
        <ActionForm action={login} label="Sign in">
          <label>
            Username
            <input
              name="username"
              autoComplete="username"
              required
              maxLength={40}
            />
          </label>
          <label>
            Password
            <input
              name="password"
              type="password"
              autoComplete="current-password"
              required
              maxLength={128}
            />
          </label>
        </ActionForm>
        <p>
          <Link href="/activate">Activate an invited account</Link>
        </p>
      </section>
    </main>
  );
}
