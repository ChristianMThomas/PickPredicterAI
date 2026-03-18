'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/providers/AuthProvider';
import { useRedirectIfAuth } from '@/hooks/useRedirectIfAuth';
import { LoginSchema, type LoginInput } from '@/lib/schemas';

export default function LoginPage() {
  useRedirectIfAuth('/picks');

  const { login } = useAuth();
  const router = useRouter();

  const [values, setValues] = useState<LoginInput>({ email: '', password: '' });
  const [fieldErrors, setFieldErrors] = useState<Partial<LoginInput>>({});
  const [serverError, setServerError] = useState('');
  const [loading, setLoading] = useState(false);

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    setValues((prev) => ({ ...prev, [e.target.name]: e.target.value }));
    setFieldErrors((prev) => ({ ...prev, [e.target.name]: '' }));
    setServerError('');
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    const result = LoginSchema.safeParse(values);
    if (!result.success) {
      const errs: Partial<LoginInput> = {};
      result.error.issues.forEach((i) => {
        const key = i.path[0] as keyof LoginInput;
        errs[key] = i.message;
      });
      setFieldErrors(errs);
      return;
    }

    setLoading(true);
    try {
      await login(result.data);
      router.push('/picks');
    } catch (err: unknown) {
      const code = (err as { code?: string })?.code ?? '';
      if (code === 'auth/user-not-found' || code === 'auth/wrong-password' || code === 'auth/invalid-credential') {
        setServerError('Invalid email or password.');
      } else if (code === 'auth/too-many-requests') {
        setServerError('Too many attempts. Please try again later.');
      } else {
        setServerError('Sign in failed. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      className="flex min-h-screen items-center justify-center px-4 py-24"
      style={{ background: 'var(--bg-primary)' }}
    >
      {/* Subtle grid backdrop */}
      <div className="pointer-events-none fixed inset-0 hero-grid opacity-30" />

      <div
        className="relative w-full max-w-md rounded-2xl p-8 shadow-xl"
        style={{
          background: 'var(--bg-card)',
          border: '1px solid var(--border)',
        }}
      >
        {/* Logo mark */}
        <div className="mb-8 text-center">
          <span
            className="inline-flex items-center gap-2 text-2xl font-extrabold tracking-tight"
            style={{ color: 'var(--text-primary)' }}
          >
            <span className="gradient-text">PickPredict</span>
            <span
              className="rounded-md px-1.5 py-0.5 text-xs font-bold text-white"
              style={{ background: 'var(--accent)' }}
            >
              AI
            </span>
          </span>
          <p className="mt-2 text-sm" style={{ color: 'var(--text-secondary)' }}>
            Sign in to your account
          </p>
        </div>

        <form onSubmit={handleSubmit} noValidate className="space-y-5">
          {/* Email */}
          <div>
            <label
              htmlFor="email"
              className="mb-1.5 block text-sm font-medium"
              style={{ color: 'var(--text-primary)' }}
            >
              Email
            </label>
            <input
              id="email"
              name="email"
              type="email"
              autoComplete="email"
              value={values.email}
              onChange={handleChange}
              placeholder="you@example.com"
              className="w-full rounded-xl px-4 py-3 text-sm outline-none transition-all duration-200"
              style={{
                background: 'var(--bg-secondary)',
                border: `1px solid ${fieldErrors.email ? '#ef4444' : 'var(--border)'}`,
                color: 'var(--text-primary)',
              }}
              onFocus={(e) => (e.currentTarget.style.borderColor = 'var(--accent)')}
              onBlur={(e) =>
                (e.currentTarget.style.borderColor = fieldErrors.email ? '#ef4444' : 'var(--border)')
              }
            />
            {fieldErrors.email && (
              <p className="mt-1 text-xs text-red-500">{fieldErrors.email}</p>
            )}
          </div>

          {/* Password */}
          <div>
            <div className="mb-1.5 flex items-center justify-between">
              <label
                htmlFor="password"
                className="text-sm font-medium"
                style={{ color: 'var(--text-primary)' }}
              >
                Password
              </label>
              {/* Placeholder for future forgot-password flow */}
            </div>
            <input
              id="password"
              name="password"
              type="password"
              autoComplete="current-password"
              value={values.password}
              onChange={handleChange}
              placeholder="••••••••"
              className="w-full rounded-xl px-4 py-3 text-sm outline-none transition-all duration-200"
              style={{
                background: 'var(--bg-secondary)',
                border: `1px solid ${fieldErrors.password ? '#ef4444' : 'var(--border)'}`,
                color: 'var(--text-primary)',
              }}
              onFocus={(e) => (e.currentTarget.style.borderColor = 'var(--accent)')}
              onBlur={(e) =>
                (e.currentTarget.style.borderColor = fieldErrors.password ? '#ef4444' : 'var(--border)')
              }
            />
            {fieldErrors.password && (
              <p className="mt-1 text-xs text-red-500">{fieldErrors.password}</p>
            )}
          </div>

          {/* Server error */}
          {serverError && (
            <div
              className="rounded-xl px-4 py-3 text-sm text-red-400"
              style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)' }}
            >
              {serverError}
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl py-3 text-sm font-semibold text-white transition-all duration-200 hover:opacity-90 active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
            style={{ background: 'linear-gradient(135deg, #6366f1, #a855f7)' }}
          >
            {loading ? 'Signing in…' : 'Sign In'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
          Don&apos;t have an account?{' '}
          <Link href="/register" className="font-semibold text-indigo-400 hover:text-indigo-300">
            Create one free
          </Link>
        </p>
      </div>
    </div>
  );
}
