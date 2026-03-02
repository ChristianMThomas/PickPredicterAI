import Card from '@/components/Card';
import Link from 'next/link';

const stack = [
  {
    title: 'Next.js Frontend',
    description: 'Static export deployed to S3, served globally. React Query for data fetching, Zod for schema validation.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polygon points="12 2 22 8.5 22 15.5 12 22 2 15.5 2 8.5 12 2"/>
      </svg>
    ),
  },
  {
    title: 'Spring Boot Auth',
    description: 'Java 21 service issuing HS256 JWT access tokens and rotating refresh tokens stored as BCrypt hashes.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
      </svg>
    ),
  },
  {
    title: 'FastAPI ML Service',
    description: 'Python 3.11 inference engine. Loads sklearn model from S3 at startup; falls back to home-advantage heuristic.',
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83"/>
      </svg>
    ),
  },
];

const timeline = [
  { phase: 'Phase 1', title: 'Infrastructure',   desc: 'EC2, RDS, S3, Docker Compose, Nginx TLS — production-ready backend.' },
  { phase: 'Phase 2', title: 'Auth System',       desc: 'JWT login/register flow, refresh tokens, secure cookie strategy.'    },
  { phase: 'Phase 3', title: 'ML Pipeline',       desc: 'Game sync, model training on historical results, prediction scoring.' },
  { phase: 'Phase 4', title: 'Frontend Launch',   desc: 'Immersive UI, live game feed, pick tracking dashboard.'              },
];

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-7xl px-6 pb-24 pt-32">

      {/* Hero */}
      <div className="mb-20 text-center">
        <span
          className="mb-4 inline-block rounded-full px-4 py-1.5 text-sm font-semibold text-indigo-400"
          style={{ background: 'rgba(99,102,241,0.12)' }}
        >
          About PickPredictAI
        </span>
        <h1 className="text-5xl font-extrabold tracking-tight md:text-6xl" style={{ color: 'var(--text-primary)' }}>
          Built for fans who{' '}
          <span className="gradient-text">play to win</span>
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          PickPredictAI combines sports data engineering with machine learning to give everyday
          fans the same analytical edge that professional analysts rely on.
        </p>
      </div>

      {/* Tech stack cards */}
      <section className="mb-24">
        <h2 className="mb-10 text-center text-2xl font-bold" style={{ color: 'var(--text-primary)' }}>
          The tech behind the predictions
        </h2>
        <div className="grid gap-6 md:grid-cols-3">
          {stack.map((s) => <Card key={s.title} {...s} />)}
        </div>
      </section>

      {/* Roadmap */}
      <section className="mb-24">
        <h2 className="mb-10 text-center text-2xl font-bold" style={{ color: 'var(--text-primary)' }}>
          Roadmap
        </h2>
        <div className="relative flex flex-col gap-0">
          {timeline.map(({ phase, title, desc }, i) => (
            <div key={phase} className="flex gap-6">
              {/* Timeline spine */}
              <div className="flex flex-col items-center">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white shadow-lg shadow-indigo-500/30">
                  {i + 1}
                </div>
                {i < timeline.length - 1 && (
                  <div className="w-px flex-1 mt-1 mb-1" style={{ background: 'var(--border)' }} />
                )}
              </div>
              {/* Content */}
              <div className="pb-10">
                <p className="text-xs font-semibold uppercase tracking-widest text-indigo-400 mb-1">{phase}</p>
                <h3 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>{title}</h3>
                <p className="mt-1 text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>{desc}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <div className="text-center">
        <Link
          href="/contact"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-8 py-3.5 text-base font-semibold text-white hover:bg-indigo-500 transition-all duration-200 hover:shadow-xl hover:shadow-indigo-500/30 active:scale-95"
        >
          Get in Touch
        </Link>
      </div>
    </div>
  );
}
