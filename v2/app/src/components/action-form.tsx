'use client';

import { useActionState, type ReactNode } from 'react';
import type { Feedback } from '@/app/actions';

export function ActionForm({
  action,
  children,
  label,
  command,
  confirm,
}: {
  action: (state: Feedback, data: FormData) => Promise<Feedback>;
  children: ReactNode;
  label: string;
  command?: string;
  confirm?: string;
}) {
  const [state, dispatch, pending] = useActionState(action, {});
  return (
    <form
      action={dispatch}
      className="form"
      onSubmit={(event) => {
        if (confirm && !window.confirm(confirm)) event.preventDefault();
      }}
    >
      {command && <input name="command" value={command} type="hidden" />}
      {children}
      <button className="action" disabled={pending}>
        {pending ? 'Saving…' : label}
      </button>
      {state.error && (
        <p className="notice error" role="alert">
          {state.error}
        </p>
      )}
      {state.success && (
        <p className="notice success" role="status">
          {state.success}
        </p>
      )}
      {state.activation && (
        <label>
          One-time activation code
          <input readOnly value={state.activation} />
        </label>
      )}
    </form>
  );
}
