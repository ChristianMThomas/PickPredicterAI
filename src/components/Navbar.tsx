'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useTheme } from '@/providers/ThemeProvider';
import { useAuth } from '@/providers/AuthProvider';

const navLinks = [
  { href: '/',        label: 'Home'    },
  { href: '/picks',   label: 'Picks'   },
  { href: '/about',   label: 'About'   },
];

function SunIcon() {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="4"/>
      <line x1="12" y1="2"  x2="12" y2="6"/>
      <line x1="12" y1="18" x2="12" y2="22"/>
      <line x1="4.22" y1="4.22"   x2="7.05" y2="7.05"/>
      <line x1="16.95" y1="16.95" x2="19.78" y2="19.78"/>
      <line x1="2"  y1="12" x2="6"  y2="12"/>
      <line x1="18" y1="12" x2="22" y2="12"/>
      <line x1="4.22" y1="19.78"  x2="7.05" y2="16.95"/>
      <line x1="16.95" y1="7.05" x2="19.78" y2="4.22"/>
    </svg>
  );
}

function MoonIcon() {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
  );
}

export default function Navbar() {
  const { theme, toggle } = useTheme();
  const { isAuthenticated, isLoading, logout } = useAuth();
  const pathname = usePathname();

  return (
    <header className="glass fixed top-0 left-0 right-0 z-50">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">

        {/* Logo */}
        <Link href="/" className="flex items-center gap-2 group">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white text-sm font-bold shadow-lg group-hover:bg-indigo-500 transition-colors">
            PP
          </span>
          <span className="text-lg font-bold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            Pick<span className="text-indigo-500">Predict</span>
            <span className="text-xs font-medium text-indigo-400 ml-0.5">AI</span>
          </span>
        </Link>

        {/* Nav links */}
        <ul className="hidden md:flex items-center gap-1">
          {navLinks.map(({ href, label }) => {
            const active = pathname === href;
            return (
              <li key={href}>
                <Link
                  href={href}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                    active
                      ? 'bg-indigo-600 text-white shadow-md'
                      : 'text-slate-400 hover:text-white hover:bg-white/10'
                  }`}
                  style={active ? {} : { color: 'var(--text-secondary)' }}
                >
                  {label}
                </Link>
              </li>
            );
          })}
        </ul>

        {/* Right side: theme toggle + CTA */}
        <div className="flex items-center gap-3">
          {/* Day / Night toggle */}
          <button
            onClick={toggle}
            aria-label={theme === 'dark' ? 'Switch to day mode' : 'Switch to night mode'}
            title={theme === 'dark' ? 'Day Mode' : 'Night Mode'}
            className="relative flex h-9 w-9 items-center justify-center rounded-full border transition-all duration-300 hover:scale-110 active:scale-95"
            style={{
              borderColor: 'var(--border)',
              background: 'var(--bg-secondary)',
              color: theme === 'dark' ? '#fbbf24' : '#6366f1',
            }}
          >
            {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
          </button>

          {/* Auth CTA */}
          {!isLoading && (
            isAuthenticated ? (
              <button
                onClick={() => logout()}
                className="hidden md:inline-flex items-center gap-2 rounded-lg border px-4 py-2 text-sm font-semibold transition-all duration-200 hover:bg-white/5 active:scale-95"
                style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}
              >
                Log Out
              </button>
            ) : (
              <div className="hidden md:flex items-center gap-2">
                <Link
                  href="/login"
                  className="rounded-lg px-4 py-2 text-sm font-semibold transition-all duration-200 hover:bg-white/5 active:scale-95"
                  style={{ color: 'var(--text-secondary)' }}
                >
                  Log In
                </Link>
                <Link
                  href="/register"
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition-all duration-200 hover:bg-indigo-500 hover:shadow-lg hover:shadow-indigo-500/30 active:scale-95"
                >
                  Get Started
                </Link>
              </div>
            )
          )}

          {/* Mobile menu placeholder */}
          <button
            className="flex md:hidden h-9 w-9 items-center justify-center rounded-lg transition-colors hover:bg-white/10"
            style={{ color: 'var(--text-secondary)' }}
            aria-label="Open menu"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <line x1="3" y1="6"  x2="21" y2="6"/>
              <line x1="3" y1="12" x2="21" y2="12"/>
              <line x1="3" y1="18" x2="21" y2="18"/>
            </svg>
          </button>
        </div>
      </nav>
    </header>
  );
}
