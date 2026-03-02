'use client';

import { useState } from 'react';
import Button from '@/components/Button';

export default function ContactPage() {
  const [submitted, setSubmitted] = useState(false);

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    // TODO: wire to /api/contact or email service
    setSubmitted(true);
  }

  return (
    <div className="mx-auto max-w-7xl px-6 pb-24 pt-32">

      {/* Header */}
      <div className="mb-14 text-center">
        <span
          className="mb-4 inline-block rounded-full px-4 py-1.5 text-sm font-semibold text-indigo-400"
          style={{ background: 'rgba(99,102,241,0.12)' }}
        >
          Contact Us
        </span>
        <h1 className="text-5xl font-extrabold tracking-tight" style={{ color: 'var(--text-primary)' }}>
          Let&apos;s <span className="gradient-text">talk</span>
        </h1>
        <p className="mx-auto mt-4 max-w-xl text-lg" style={{ color: 'var(--text-secondary)' }}>
          Have a question, partnership idea, or feedback? Drop us a message and we&apos;ll get back to you soon.
        </p>
      </div>

      {/* Form card */}
      <div className="mx-auto max-w-2xl">
        <div
          className="rounded-2xl border p-8 md:p-10"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border)' }}
        >
          {submitted ? (
            <div className="flex flex-col items-center gap-4 py-12 text-center">
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-indigo-600/20 text-indigo-400">
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="20 6 9 17 4 12"/>
                </svg>
              </div>
              <h2 className="text-2xl font-bold" style={{ color: 'var(--text-primary)' }}>Message sent!</h2>
              <p style={{ color: 'var(--text-secondary)' }}>We&apos;ll get back to you as soon as possible.</p>
              <Button href="/" variant="ghost">Back to Home</Button>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="flex flex-col gap-6">

              {/* Name + Email row */}
              <div className="grid gap-6 sm:grid-cols-2">
                <div className="flex flex-col gap-2">
                  <label className="text-sm font-medium" style={{ color: 'var(--text-primary)' }} htmlFor="name">
                    Name
                  </label>
                  <input
                    id="name"
                    name="name"
                    type="text"
                    required
                    placeholder="Your name"
                    className="rounded-lg border px-4 py-3 text-sm outline-none transition-all focus:ring-2 focus:ring-indigo-500"
                    style={{
                      background: 'var(--bg-secondary)',
                      borderColor: 'var(--border)',
                      color: 'var(--text-primary)',
                    }}
                  />
                </div>
                <div className="flex flex-col gap-2">
                  <label className="text-sm font-medium" style={{ color: 'var(--text-primary)' }} htmlFor="email">
                    Email
                  </label>
                  <input
                    id="email"
                    name="email"
                    type="email"
                    required
                    placeholder="you@example.com"
                    className="rounded-lg border px-4 py-3 text-sm outline-none transition-all focus:ring-2 focus:ring-indigo-500"
                    style={{
                      background: 'var(--bg-secondary)',
                      borderColor: 'var(--border)',
                      color: 'var(--text-primary)',
                    }}
                  />
                </div>
              </div>

              {/* Subject */}
              <div className="flex flex-col gap-2">
                <label className="text-sm font-medium" style={{ color: 'var(--text-primary)' }} htmlFor="subject">
                  Subject
                </label>
                <input
                  id="subject"
                  name="subject"
                  type="text"
                  required
                  placeholder="What's this about?"
                  className="rounded-lg border px-4 py-3 text-sm outline-none transition-all focus:ring-2 focus:ring-indigo-500"
                  style={{
                    background: 'var(--bg-secondary)',
                    borderColor: 'var(--border)',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              {/* Message */}
              <div className="flex flex-col gap-2">
                <label className="text-sm font-medium" style={{ color: 'var(--text-primary)' }} htmlFor="message">
                  Message
                </label>
                <textarea
                  id="message"
                  name="message"
                  required
                  rows={5}
                  placeholder="Tell us more..."
                  className="rounded-lg border px-4 py-3 text-sm outline-none transition-all focus:ring-2 focus:ring-indigo-500 resize-none"
                  style={{
                    background: 'var(--bg-secondary)',
                    borderColor: 'var(--border)',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              <Button type="submit" size="lg">
                Send Message
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
                </svg>
              </Button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
