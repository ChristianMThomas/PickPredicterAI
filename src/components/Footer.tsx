import Link from 'next/link';

const footerLinks = {
  Product: [
    { label: 'Home',        href: '/'        },
    { label: 'Predictions', href: '/predictions' },
    { label: 'About',       href: '/about'   },
  ],
  Company: [
    { label: 'Contact', href: '/contact' },
    { label: 'Privacy', href: '#'        },
    { label: 'Terms',   href: '#'        },
  ],
};

export default function Footer() {
  return (
    <footer
      className="border-t mt-24"
      style={{ borderColor: 'var(--border)', background: 'var(--bg-secondary)' }}
    >
      <div className="mx-auto max-w-7xl px-6 py-14">
        <div className="grid grid-cols-1 gap-12 md:grid-cols-3">

          {/* Brand */}
          <div className="flex flex-col gap-4">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white text-sm font-bold">
                PP
              </span>
              <span className="text-lg font-bold" style={{ color: 'var(--text-primary)' }}>
                Pick<span className="text-indigo-500">Predict</span>
                <span className="text-xs font-medium text-indigo-400 ml-0.5">AI</span>
              </span>
            </div>
            <p className="text-sm leading-relaxed max-w-xs" style={{ color: 'var(--text-secondary)' }}>
              AI-powered sports predictions. Smarter picks, better outcomes — built for fans who play to win.
            </p>
          </div>

          {/* Link columns */}
          {Object.entries(footerLinks).map(([group, links]) => (
            <div key={group} className="flex flex-col gap-4">
              <h3 className="text-sm font-semibold uppercase tracking-widest text-indigo-500">
                {group}
              </h3>
              <ul className="flex flex-col gap-3">
                {links.map(({ label, href }) => (
                  <li key={label}>
                    <Link
                      href={href}
                      className="text-sm transition-colors hover:text-indigo-400"
                      style={{ color: 'var(--text-secondary)' }}
                    >
                      {label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom bar */}
        <div
          className="mt-12 flex flex-col items-center justify-between gap-4 border-t pt-8 text-sm md:flex-row"
          style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}
        >
          <p>&copy; {new Date().getFullYear()} PickPredictAI. All rights reserved.</p>
          <p>Built with Next.js + FastAPI + Spring Boot</p>
        </div>
      </div>
    </footer>
  );
}
