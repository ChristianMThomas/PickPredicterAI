import Hero from '@/components/Hero';
import Card from '@/components/Card';
import Link from 'next/link';

const features = [
  {
    badge: 'Core',
    title: 'AI Game Predictions',
    description:
      'Our trained ML model evaluates team statistics, recent form, and historical match-ups to generate high-confidence win probability scores.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83"/>
      </svg>
    ),
  },
  {
    badge: 'Live',
    title: 'Real-Time Game Feed',
    description:
      'Browse upcoming and in-progress games synced from our data pipeline. Filter by sport, date, or confidence tier.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    ),
  },
  {
    badge: 'Auth',
    title: 'Secure Accounts',
    description:
      'JWT-based authentication with rotating refresh tokens. Your picks and history are private and tied to your profile.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      </svg>
    ),
  },
  {
    badge: 'Stats',
    title: 'Track Your Record',
    description:
      'Log your picks against AI recommendations and watch your win rate improve over time with detailed breakdowns.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>
      </svg>
    ),
  },
  {
    title: 'Multi-Sport Coverage',
    description:
      'NFL, NBA, MLB, NHL, and more. One platform for all your prediction needs across every major professional league.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
      </svg>
    ),
  },
  {
    title: 'Model Transparency',
    description:
      'Every prediction comes with a confidence score and the key factors the model weighted — no black box, full explainability.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>
      </svg>
    ),
  },
];

export default function HomePage() {
  return (
    <>
      <Hero />

      {/* Features section */}
      <section className="mx-auto max-w-7xl px-6 py-24">
        <div className="mb-14 text-center">
          <h2 className="text-4xl font-extrabold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            Everything you need to pick smarter
          </h2>
          <p className="mt-4 text-lg" style={{ color: 'var(--text-secondary)' }}>
            Powered by ML, designed for every type of sports fan.
          </p>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <Card key={f.title} {...f} />
          ))}
        </div>
      </section>

      {/* CTA banner */}
      <section className="mx-auto max-w-7xl px-6 pb-24">
        <div
          className="relative overflow-hidden rounded-3xl p-12 text-center"
          style={{
            background: 'linear-gradient(135deg, rgba(99,102,241,0.2) 0%, rgba(168,85,247,0.15) 100%)',
            border: '1px solid rgba(99,102,241,0.3)',
          }}
        >
          <div className="pointer-events-none absolute inset-0 hero-grid opacity-40" />
          <h2 className="relative text-3xl font-extrabold md:text-4xl" style={{ color: 'var(--text-primary)' }}>
            Ready to beat the odds?
          </h2>
          <p className="relative mt-4 text-lg" style={{ color: 'var(--text-secondary)' }}>
            Create a free account and get your first AI predictions today.
          </p>
          <div className="relative mt-8 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
            <Link
              href="/register"
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-8 py-3.5 text-base font-semibold text-white hover:bg-indigo-500 hover:shadow-xl hover:shadow-indigo-500/30 transition-all duration-200 active:scale-95"
            >
              Get Started Free
            </Link>
            <Link
              href="/about"
              className="text-base font-medium hover:text-indigo-400 transition-colors"
              style={{ color: 'var(--text-secondary)' }}
            >
              Learn more &rarr;
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
