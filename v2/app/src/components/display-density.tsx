'use client';

import { useState } from 'react';

export function DisplayDensity() {
  const [density, setDensity] = useState<string>(() =>
    typeof document === 'undefined'
      ? 'comfortable'
      : (document.documentElement.dataset.density ?? 'comfortable'),
  );
  return (
    <label>
      Table density
      <select
        value={density}
        onChange={(event) => {
          const value = event.target.value;
          setDensity(value);
          document.documentElement.dataset.density = value;
          try {
            localStorage.setItem('voltledger.density', value);
          } catch {}
        }}
      >
        <option value="comfortable">Comfortable</option>
        <option value="compact">Compact</option>
      </select>
    </label>
  );
}
