import Link from 'next/link';
import { ActionForm } from '@/components/action-form';
import { AuthFrame } from '@/components/auth-frame';
import { PasswordField } from '@/components/password-field';
import { activate } from '@/app/actions';

export default function Activate() {
  return (
    <AuthFrame
      title="Activate account"
      introduction="Use the one-time invitation supplied by your administrator."
    >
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
        <PasswordField
          label="New password"
          autoComplete="new-password"
          minLength={12}
          maxLength={128}
        />
      </ActionForm>
      <p className="auth-switch">
        <Link href="/login">Return to sign in</Link>
      </p>
    </AuthFrame>
  );
}
