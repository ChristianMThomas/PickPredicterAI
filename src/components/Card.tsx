interface CardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  badge?: string;
}

export default function Card({ icon, title, description, badge }: CardProps) {
  return (
    <div
      className="card-hover relative flex flex-col gap-5 rounded-2xl border p-7"
      style={{
        background: 'var(--bg-card)',
        borderColor: 'var(--border)',
      }}
    >
      {/* Icon */}
      <div
        className="flex h-12 w-12 items-center justify-center rounded-xl text-indigo-400"
        style={{ background: 'rgba(99,102,241,0.12)' }}
      >
        {icon}
      </div>

      {/* Badge */}
      {badge && (
        <span
          className="absolute right-5 top-5 rounded-full px-2.5 py-0.5 text-xs font-semibold text-indigo-300"
          style={{ background: 'rgba(99,102,241,0.15)' }}
        >
          {badge}
        </span>
      )}

      {/* Content */}
      <div className="flex flex-col gap-2">
        <h3 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
          {title}
        </h3>
        <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          {description}
        </p>
      </div>

      {/* Bottom accent line */}
      <div
        className="absolute bottom-0 left-6 right-6 h-px rounded-full opacity-0 transition-opacity duration-300 group-hover:opacity-100"
        style={{ background: 'linear-gradient(90deg, transparent, #6366f1, transparent)' }}
      />
    </div>
  );
}
