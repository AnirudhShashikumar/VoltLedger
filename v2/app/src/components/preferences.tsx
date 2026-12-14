'use client';

import { Monitor, Moon, Sun } from 'lucide-react';
import { useSyncExternalStore } from 'react';

export const themes = ['light', 'dark', 'system'] as const;
export type Theme = (typeof themes)[number];

function readTheme(): Theme {
  try {
    const value = localStorage.getItem('voltledger.theme');
    return value === 'light' || value === 'dark' ? value : 'system';
  } catch {
    return 'system';
  }
}
function subscribe(listener: () => void) {
  window.addEventListener('storage', listener);
  window.addEventListener('voltledger-theme', listener);
  return () => {
    window.removeEventListener('storage', listener);
    window.removeEventListener('voltledger-theme', listener);
  };
}
export function setTheme(theme: Theme) {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem('voltledger.theme', theme);
  } catch {}
  window.dispatchEvent(new Event('voltledger-theme'));
}
export function ThemeOptions() {
  const theme = useSyncExternalStore(
    subscribe,
    readTheme,
    () => 'system' as const,
  );
  const icons = { light: Sun, dark: Moon, system: Monitor };
  return (
    <div className="theme-options" role="group" aria-label="Colour theme">
      {themes.map((item) => {
        const Icon = icons[item];
        return (
          <button
            key={item}
            type="button"
            aria-pressed={item === theme}
            onClick={() => setTheme(item)}
          >
            <Icon aria-hidden="true" size={15} />
            {item[0]!.toUpperCase() + item.slice(1)}
          </button>
        );
      })}
    </div>
  );
}

export function ThemeMenu() {
  return (
    <details className="popover theme-menu">
      <summary aria-label="Appearance">
        <Sun size={18} aria-hidden="true" />
      </summary>
      <div className="popover-panel">
        <ThemeOptions />
      </div>
    </details>
  );
}
