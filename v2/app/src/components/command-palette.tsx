'use client';

import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowUpRight, Command, Search, X } from 'lucide-react';
import { setTheme, themes } from '@/components/preferences';

type Hit = { area: string; id: string; title: string; subtitle: string };
const general = [
  ['Overview', ''],
  ['Attention', 'attention'],
  ['Meters', 'meters'],
  ['Readings', 'readings'],
  ['Bills', 'bills'],
  ['Payments', 'payments'],
  ['Complaints', 'complaints'],
] as const;
const operator = [
  ['Consumers', 'consumers'],
  ['Tariffs', 'tariffs'],
  ['Reports', 'reports'],
  ['Account invitations', 'enrollment'],
] as const;

export function CommandPalette({ admin }: { admin: boolean }) {
  const router = useRouter();
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [opened, setOpened] = useState(false);
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState<{
    term: string;
    hits: Hit[];
    error?: boolean;
  }>({ term: '', hits: [] });
  const term = query.trim();
  function show() {
    if (!dialog.current?.open) {
      dialog.current?.showModal();
      setOpened(true);
    }
    input.current?.focus();
  }
  useEffect(() => {
    function keyboard(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        if (dialog.current?.open) dialog.current.close();
        else show();
      }
    }
    window.addEventListener('keydown', keyboard);
    return () => window.removeEventListener('keydown', keyboard);
  }, []);
  useEffect(() => {
    if (!opened || term.length < 2) return;
    const control = new AbortController();
    const timer = window.setTimeout(async () => {
      try {
        const response = await fetch(
          '/api/search?q=' + encodeURIComponent(term),
          { signal: control.signal },
        );
        if (!response.ok) throw new Error('Search unavailable');
        const data = (await response.json()) as { results: Hit[] };
        setSearch({ term, hits: data.results });
      } catch {
        if (!control.signal.aborted) setSearch({ term, hits: [], error: true });
      }
    }, 240);
    return () => {
      window.clearTimeout(timer);
      control.abort();
    };
  }, [opened, term]);
  const pages = [
    ...general,
    ...(admin ? operator : ([['My profile', 'profile']] as const)),
  ].filter(([label]) => label.toLowerCase().includes(term.toLowerCase()));
  const modes = themes.filter((theme) =>
    ('theme ' + theme).includes(term.toLowerCase()),
  );
  const hits = search.term === term && term.length >= 2 ? search.hits : [];
  const busy = term.length >= 2 && search.term !== term;
  function navigate(href: string) {
    dialog.current?.close();
    router.push(href);
  }
  return (
    <>
      <button
        ref={trigger}
        type="button"
        className="command-trigger secondary"
        aria-label="Search and commands"
        onClick={show}
      >
        <Search size={16} aria-hidden="true" />
        <span>Search anything</span>
        <kbd>
          <Command size={12} aria-hidden="true" /> K
        </kbd>
      </button>
      <dialog
        className="command-dialog"
        ref={dialog}
        aria-labelledby="commands-title"
        onClose={() => {
          setOpened(false);
          setQuery('');
          trigger.current?.focus();
        }}
        onKeyDown={(event) => {
          if (event.key === 'Escape') {
            event.preventDefault();
            dialog.current?.close();
            return;
          }
          if (!['ArrowDown', 'ArrowUp', 'Enter'].includes(event.key)) return;
          const options = Array.from(
            dialog.current?.querySelectorAll<HTMLButtonElement>(
              '.command-item',
            ) ?? [],
          );
          if (!options.length) return;
          if (event.key === 'Enter') {
            if (document.activeElement === input.current) {
              event.preventDefault();
              options[0]?.click();
            }
            return;
          }
          event.preventDefault();
          const index = options.indexOf(
            document.activeElement as HTMLButtonElement,
          );
          const next =
            event.key === 'ArrowDown'
              ? index + 1
              : index === -1
                ? options.length - 1
                : index - 1;
          if (next < 0) input.current?.focus();
          else options[next % options.length]?.focus();
        }}
      >
        <div className="command-top">
          <h2 id="commands-title">Search and commands</h2>
          <button
            type="button"
            className="icon-action"
            aria-label="Close search"
            onClick={() => dialog.current?.close()}
          >
            <X size={18} />
          </button>
        </div>
        <label className="command-input">
          Search pages and recent records
          <input
            ref={input}
            type="search"
            value={query}
            maxLength={64}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Name, reference or ID"
          />
        </label>
        <div className="command-results">
          {hits.length > 0 && (
            <section aria-label="Records">
              <h3>Records</h3>
              {hits.map((item) => (
                <button
                  type="button"
                  className="command-item"
                  key={item.area + item.id}
                  onClick={() =>
                    navigate('/workspace/' + item.area + '?id=' + item.id)
                  }
                >
                  <span>
                    {item.title} <small>{item.subtitle}</small>
                  </span>
                  <span>
                    {item.area} #{item.id}
                  </span>
                </button>
              ))}
            </section>
          )}
          {pages.length > 0 && (
            <section aria-label="Pages">
              <h3>Pages</h3>
              {pages.map(([label, slug]) => (
                <button
                  type="button"
                  className="command-item"
                  key={slug}
                  onClick={() =>
                    navigate('/workspace' + (slug ? '/' + slug : ''))
                  }
                >
                  {label}
                  <ArrowUpRight size={14} aria-hidden="true" />
                </button>
              ))}
            </section>
          )}
          {modes.length > 0 && (
            <section aria-label="Theme commands">
              <h3>Appearance</h3>
              {modes.map((mode) => (
                <button
                  type="button"
                  className="command-item"
                  key={mode}
                  onClick={() => {
                    setTheme(mode);
                    dialog.current?.close();
                  }}
                >
                  Use {mode} theme
                </button>
              ))}
            </section>
          )}
          <div role="status" className="command-status">
            {busy
              ? 'Searching records…'
              : search.term === term && search.error
                ? 'Record search is unavailable.'
                : term.length >= 2 && !hits.length
                  ? 'No matching recent records.'
                  : ''}
          </div>
        </div>
        <p className="command-help">
          <kbd>↑</kbd> <kbd>↓</kbd> navigate <kbd>Enter</kbd> select{' '}
          <kbd>Esc</kbd> close
        </p>
      </dialog>
    </>
  );
}
