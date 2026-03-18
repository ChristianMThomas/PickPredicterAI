'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/providers/AuthProvider';
import { useRedirectIfAuth } from '@/hooks/useRedirectIfAuth';
import { RegisterSchema, type RegisterInput } from '@/lib/schemas';

type FieldErrors = Partial<Record<keyof RegisterInput, string>>;

export default function RegisterPage() {
  useRedirectIfAuth('/picks');

  const { register } = useAuth();
  const router = useRouter();

  const [values, setValues] = useState<RegisterInput>({
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [serverError, setServerError] = useState('');
  const [loading, setLoading] = useState(false);

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    setValues((prev) => ({ ...prev, [e.target.name]: e.target.value }));
    setFieldErrors((prev) => ({ ...prev, [e.target.name]: '' }));
    setServerError('');
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    const result = RegisterSchema.safeParse(values);
    if (!result.success) {
      const errs: FieldErrors = {};
      result.error.issues.forEach((i) => {
        const key = i.path[0] as keyof RegisterInput;
        if (!errs[key]) errs[key] = i.message;
      });
      setFieldErrors(errs);
      return;
    }

    setLoading(true);
    try {
      await register(result.data);
      router.push('/picks');
    } catch (err: unknown) {
      const code = (err as { code?: string })?.code ?? '';
      if (code === 'auth/email-already-in-use') {
        setServerError('An account with this email already exists.');
      } else if (code === 'auth/weak-password') {
        setServerError('Password is too weak. Choose a stronger one.');
      } else {
        setServerError('Registration failed. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  }

  const fields: { id: keyof RegisterInput; label: string; type: string; placeholder: string; autoComplete: string }[] = [
    { id: 'email',           label: 'Email',            type: 'email',    placeholder: 'you@example.com', autoComplete: 'email' },
    { id: 'password',        label: 'Password',         type: 'password', placeholder: '••••••••',        autoComplete: 'new-password' },
    { id: 'confirmPassword', label: 'Confirm Password', type: 'password', placeholder: '••••••••',        autoComplete: 'new-password' },
  ];

  return (
    <div
      className="flex min-h-screen items-center justify-center px-4 py-24"
      style={{ background: 'var(--bg-primary)' }}
    >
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
            Create your free account
          </p>
        </div>

        <form onSubmit={handleSubmit} noValidate className="space-y-5">
          {fields.map(({ id, label, type, placeholder, autoComplete }) => (
            <div key={id}>
              <label
                htmlFor={id}
                className="mb-1.5 block text-sm font-medium"
                style={{ color: 'var(--text-primary)' }}
              >
                {label}
              </label>
              <input
                id={id}
                name={id}
                type={type}
                autoComplete={autoComplete}
                value={values[id]}
                onChange={handleChange}
                placeholder={placeholder}
                className="w-full rounded-xl px-4 py-3 text-sm outline-none transition-all duration-200"
                style={{
                  background: 'var(--bg-secondary)',
                  border: `1px solid ${fieldErrors[id] ? '#ef4444' : 'var(--border)'}`,
                  color: 'var(--text-primary)',
                }}
                onFocus={(e) => (e.currentTarget.style.borderColor = 'var(--accent)')}
                onBlur={(e) =>
                  (e.currentTarget.style.borderColor = fieldErrors[id] ? '#ef4444' : 'var(--border)')
                }
              />
              {fieldErrors[id] && (
                <p className="mt-1 text-xs text-red-500">{fieldErrors[id]}</p>
              )}
            </div>
          ))}

          {/* Password strength hint */}
          <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
            Password must be at least 8 characters.
          </p>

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
            {loading ? 'Creating account…' : 'Create Account'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
          Already have an account?{' '}
          <Link href="/login" className="font-semibold text-indigo-400 hover:text-indigo-300">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
