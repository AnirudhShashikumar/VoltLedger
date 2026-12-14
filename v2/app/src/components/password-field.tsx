'use client';

import { useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';

export function PasswordField({
  label,
  autoComplete,
  minLength,
  maxLength,
}: {
  label: string;
  autoComplete: string;
  minLength?: number;
  maxLength: number;
}) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="password-field">
      <label>
        {label}
        <input
          name="password"
          type={visible ? 'text' : 'password'}
          autoComplete={autoComplete}
          required
          minLength={minLength}
          maxLength={maxLength}
        />
      </label>
      <button
        type="button"
        className="icon-action"
        aria-label={visible ? 'Hide password' : 'Show password'}
        onClick={() => setVisible(!visible)}
      >
        {visible ? (
          <EyeOff aria-hidden="true" size={18} />
        ) : (
          <Eye aria-hidden="true" size={18} />
        )}
      </button>
    </div>
  );
}
