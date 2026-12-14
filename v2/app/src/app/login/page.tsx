import Link from 'next/link';
import { ActionForm } from '@/components/action-form';
import { AuthFrame } from '@/components/auth-frame';
import { PasswordField } from '@/components/password-field';
import { login } from '@/app/actions';

export default async function Login({
  searchParams,
}: {
  searchParams: Promise<{ activated?: string; portal?: string }>;
}) {
  const { activated, portal } = await searchParams;
  const introduction =
    portal === 'admin'
      ? 'Open your operations workspace.'
      : portal === 'consumer'
        ? 'View your electricity bills and usage.'
        : 'Access your electricity billing workspace.';
  return (
    <AuthFrame title="Sign in" introduction={introduction}>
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
        <PasswordField
          label="Password"
          autoComplete="current-password"
          maxLength={128}
        />
      </ActionForm>
      <p className="auth-switch">
        Have an invitation? <Link href="/activate">Activate your account</Link>
      </p>
    </AuthFrame>
  );
}
