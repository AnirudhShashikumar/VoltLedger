import Link from 'next/link';
import { ActionForm } from '@/components/action-form';
import { activate } from '@/app/actions';

export default function Activate() {
  return (
    <main className="entry">
      <section className="panel">
        <Link href="/" className="wordmark">
          VoltLedger
        </Link>
        <h1>Activate account</h1>
        <p className="muted">
          Use the one-time invitation supplied by your administrator.
        </p>
        <ActionForm action={activate} label="Activate account">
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
            Activation code
            <input
              name="token"
              type="password"
              required
              minLength={43}
              maxLength={43}
            />
          </label>
          <label>
            New password
            <input
              name="password"
              type="password"
              autoComplete="new-password"
              minLength={12}
              maxLength={128}
              required
            />
          </label>
        </ActionForm>
        <p>
          <Link href="/login">Return to sign in</Link>
        </p>
      </section>
    </main>
  );
}
