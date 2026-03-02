'use client';

import Link from 'next/link';
import { useTheme } from '@/providers/ThemeProvider';
import { WavyBackground } from '@/components/ui/wavy-background';

const darkColors  = ['#6366f1', '#818cf8', '#a855f7', '#c084fc', '#38bdf8'];
const lightColors = ['#6366f1', '#818cf8', '#a855f7', '#c084fc', '#06b6d4'];

export default function Hero() {
  const { theme } = useTheme();

  return (
    <WavyBackground
      backgroundFill={theme === 'dark' ? '#050814' : '#f8fafc'}
      colors={theme === 'dark' ? darkColors : lightColors}
      waveOpacity={theme === 'dark' ? 0.35 : 0.25}
      blur={8}
      speed="slow"
      containerClassName="min-h-screen pt-20"
      className="mx-auto max-w-7xl px-6 py-24 text-center"
    >
      {/* Badge */}
      <div
        className="mb-8 inline-flex items-center gap-2 rounded-full border px-4 py-1.5 text-sm font-medium"
        style={{
          borderColor: 'rgba(99,102,241,0.4)',
          background: 'rgba(99,102,241,0.1)',
          color: '#818cf8',
        }}
      >
        <span className="h-1.5 w-1.5 rounded-full bg-indigo-400 animate-pulse" />
        AI-Powered Sports Intelligence
      </div>

      {/* Heading */}
      <h1 className="mx-auto max-w-4xl text-5xl font-extrabold leading-tight tracking-tight md:text-7xl">
        <span style={{ color: 'var(--text-primary)' }}>Predict Like</span>
        <br />
        <span className="gradient-text">A Pro</span>
      </h1>

      <p
        className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed md:text-xl"
        style={{ color: 'var(--text-secondary)' }}
      >
        Our machine-learning engine analyzes thousands of data points — team form, head-to-head
        history, injuries, and more — to deliver high-accuracy game predictions you can trust.
      </p>

      {/* CTA buttons */}
      <div className="mt-10 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
        <Link
          href="/predictions"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-8 py-3.5 text-base font-semibold text-white shadow-lg transition-all duration-200 hover:bg-indigo-500 hover:shadow-indigo-500/40 hover:shadow-xl active:scale-95 glow"
        >
          View Predictions
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M5 12h14M12 5l7 7-7 7"/>
          </svg>
        </Link>
        <Link
          href="/about"
          className="inline-flex items-center gap-2 rounded-xl border px-8 py-3.5 text-base font-semibold transition-all duration-200 hover:bg-white/5 active:scale-95"
          style={{ borderColor: 'var(--border)', color: 'var(--text-primary)' }}
        >
          How It Works
        </Link>
      </div>

      {/* Stats */}
      <div className="mx-auto mt-20 grid max-w-2xl grid-cols-3 gap-8">
        {[
          { value: '94%',   label: 'Prediction Accuracy' },
          { value: '10K+',  label: 'Games Analyzed'      },
          { value: 'Live',  label: 'Real-Time Updates'   },
        ].map(({ value, label }) => (
          <div key={label} className="flex flex-col items-center gap-1">
            <span className="text-3xl font-extrabold text-indigo-400">{value}</span>
            <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>{label}</span>
          </div>
        ))}
      </div>
    </WavyBackground>
  );
}
