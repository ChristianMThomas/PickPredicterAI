'use client';

import { useState } from 'react';
import { api } from '@/lib/api';

const NBA_TEAMS = [
  { abbr: 'ATL', name: 'Atlanta Hawks' },
  { abbr: 'BOS', name: 'Boston Celtics' },
  { abbr: 'BKN', name: 'Brooklyn Nets' },
  { abbr: 'CHA', name: 'Charlotte Hornets' },
  { abbr: 'CHI', name: 'Chicago Bulls' },
  { abbr: 'CLE', name: 'Cleveland Cavaliers' },
  { abbr: 'DAL', name: 'Dallas Mavericks' },
  { abbr: 'DEN', name: 'Denver Nuggets' },
  { abbr: 'DET', name: 'Detroit Pistons' },
  { abbr: 'GSW', name: 'Golden State Warriors' },
  { abbr: 'HOU', name: 'Houston Rockets' },
  { abbr: 'IND', name: 'Indiana Pacers' },
  { abbr: 'LAC', name: 'LA Clippers' },
  { abbr: 'LAL', name: 'Los Angeles Lakers' },
  { abbr: 'MEM', name: 'Memphis Grizzlies' },
  { abbr: 'MIA', name: 'Miami Heat' },
  { abbr: 'MIL', name: 'Milwaukee Bucks' },
  { abbr: 'MIN', name: 'Minnesota Timberwolves' },
  { abbr: 'NOP', name: 'New Orleans Pelicans' },
  { abbr: 'NYK', name: 'New York Knicks' },
  { abbr: 'OKC', name: 'Oklahoma City Thunder' },
  { abbr: 'ORL', name: 'Orlando Magic' },
  { abbr: 'PHI', name: 'Philadelphia 76ers' },
  { abbr: 'PHX', name: 'Phoenix Suns' },
  { abbr: 'POR', name: 'Portland Trail Blazers' },
  { abbr: 'SAC', name: 'Sacramento Kings' },
  { abbr: 'SAS', name: 'San Antonio Spurs' },
  { abbr: 'TOR', name: 'Toronto Raptors' },
  { abbr: 'UTA', name: 'Utah Jazz' },
  { abbr: 'WAS', name: 'Washington Wizards' },
];

interface PredictionResult {
  player: string;
  prop_type: string;
  line: number;
  over_probability: number;
  under_probability: number;
  recommendation: string;
  confidence: number;
  disclaimer: string;
}

export default function PicksPage() {
  const [playerName, setPlayerName] = useState('');
  const [propType, setPropType]     = useState('points');
  const [line, setLine]             = useState('');
  const [isHome, setIsHome]         = useState('1');
  const [restDays, setRestDays]     = useState('1');
  const [opp, setOpp]               = useState('');
  const [result, setResult]         = useState<PredictionResult | null>(null);
  const [loading, setLoading]       = useState(false);
  const [error, setError]           = useState('');

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError('');
    setResult(null);
    setLoading(true);
    try {
      const { data } = await api.post<PredictionResult>('/predictions/predict-live', {
        player_name: playerName.trim(),
        prop_type:   propType,
        line:        parseFloat(line),
        is_home:     parseInt(isHome),
        rest_days:   parseInt(restDays),
        opp:         opp,
      });
      setResult(data);
    } catch (err: unknown) {
      const e = err as { response?: { data?: { detail?: unknown }; status?: number }; message?: string };
      const detail = e?.response?.data?.detail;
      const msg = typeof detail === 'string'
        ? detail
        : detail != null
        ? JSON.stringify(detail)
        : e?.message ?? 'Something went wrong. Check the player name and try again.';
      setError(`[${e?.response?.status ?? 'network'}] ${msg}`);
    } finally {
      setLoading(false);
    }
  }

  const overPct  = result ? Math.round(result.over_probability  * 100) : 0;
  const underPct = result ? Math.round(result.under_probability * 100) : 0;
  const isOver   = result?.recommendation === 'OVER';
  const noEdge   = result ? result.confidence < 0.55 : false;

  return (
    <main className="mx-auto max-w-2xl px-6 py-16">
      <h1 className="text-4xl font-extrabold tracking-tight mb-2" style={{ color: 'var(--text-primary)' }}>
        Prop Predictor
      </h1>
      <p className="mb-10 text-base" style={{ color: 'var(--text-secondary)' }}>
        Enter a PrizePicks prop and our model will predict OVER or UNDER based on recent performance.
      </p>

      <form
        onSubmit={handleSubmit}
        className="rounded-2xl p-8 flex flex-col gap-6"
        style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}
      >
        {/* Player name */}
        <div className="flex flex-col gap-1.5">
          <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
            Player Name
          </label>
          <input
            type="text"
            required
            placeholder="e.g. LeBron James"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
            className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
            style={{
              background: 'rgba(255,255,255,0.07)',
              border: '1px solid rgba(255,255,255,0.12)',
              color: 'var(--text-primary)',
            }}
          />
        </div>

        {/* Prop type */}
        <div className="flex flex-col gap-1.5">
          <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
            Stat
          </label>
          <select
            value={propType}
            onChange={(e) => setPropType(e.target.value)}
            className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
            style={{
              background: 'rgba(255,255,255,0.07)',
              border: '1px solid rgba(255,255,255,0.12)',
              color: 'var(--text-primary)',
            }}
          >
            <option value="points">Points</option>
            <option value="rebounds">Rebounds</option>
            <option value="assists">Assists</option>
          </select>
        </div>

        {/* Line */}
        <div className="flex flex-col gap-1.5">
          <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
            Line (PrizePicks number)
          </label>
          <input
            type="number"
            required
            step="0.5"
            min="0"
            placeholder="e.g. 21.5"
            value={line}
            onChange={(e) => setLine(e.target.value)}
            className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
            style={{
              background: 'rgba(255,255,255,0.07)',
              border: '1px solid rgba(255,255,255,0.12)',
              color: 'var(--text-primary)',
            }}
          />
        </div>

        {/* 3-column row: is_home, rest_days, opp */}
        <div className="grid grid-cols-3 gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
              Location
            </label>
            <select
              value={isHome}
              onChange={(e) => setIsHome(e.target.value)}
              className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
              style={{
                background: 'rgba(255,255,255,0.07)',
                border: '1px solid rgba(255,255,255,0.12)',
                color: 'var(--text-primary)',
              }}
            >
              <option value="1">Home</option>
              <option value="0">Away</option>
            </select>
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
              Rest Days
            </label>
            <input
              type="number"
              required
              min="1"
              max="10"
              value={restDays}
              onChange={(e) => setRestDays(e.target.value)}
              className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
              style={{
                background: 'rgba(255,255,255,0.07)',
                border: '1px solid rgba(255,255,255,0.12)',
                color: 'var(--text-primary)',
              }}
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
              Opponent
            </label>
            <select
              required
              value={opp}
              onChange={(e) => setOpp(e.target.value)}
              className="rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-indigo-500"
              style={{
                background: 'rgba(255,255,255,0.07)',
                border: '1px solid rgba(255,255,255,0.12)',
                color: 'var(--text-primary)',
              }}
            >
              <option value="" disabled>Select</option>
              {NBA_TEAMS.map((t) => (
                <option key={t.abbr} value={t.abbr}>
                  {t.abbr} — {t.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="mt-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-semibold text-white hover:bg-indigo-500 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Analyzing...' : 'Predict'}
        </button>
      </form>

      {/* Error */}
      {error && (
        <div
          className="mt-6 rounded-xl px-5 py-4 text-sm"
          style={{ background: 'rgba(239,68,68,0.12)', border: '1px solid rgba(239,68,68,0.3)', color: '#f87171' }}
        >
          {error}
        </div>
      )}

      {/* Result card */}
      {result && (
        <div
          className="mt-8 rounded-2xl p-8"
          style={{
            background: noEdge
              ? 'rgba(255,255,255,0.04)'
              : isOver
              ? 'rgba(34,197,94,0.08)'
              : 'rgba(239,68,68,0.08)',
            border: `1px solid ${noEdge ? 'rgba(255,255,255,0.1)' : isOver ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)'}`,
          }}
        >
          <div className="flex items-start justify-between gap-4 mb-6">
            <div>
              <p className="text-xl font-bold" style={{ color: 'var(--text-primary)' }}>
                {result.player}
              </p>
              <p className="text-sm capitalize mt-0.5" style={{ color: 'var(--text-secondary)' }}>
                {result.prop_type} — line {result.line}
              </p>
            </div>
            <span
              className="rounded-full px-4 py-1.5 text-sm font-bold"
              style={{
                background: noEdge
                  ? 'rgba(255,255,255,0.1)'
                  : isOver
                  ? 'rgba(34,197,94,0.2)'
                  : 'rgba(239,68,68,0.2)',
                color: noEdge ? 'var(--text-secondary)' : isOver ? '#4ade80' : '#f87171',
              }}
            >
              {noEdge ? 'NO EDGE' : result.recommendation}
            </span>
          </div>

          {/* Probability bars */}
          <div className="flex flex-col gap-3 mb-6">
            {/* OVER bar */}
            <div>
              <div className="flex justify-between text-xs mb-1" style={{ color: 'var(--text-secondary)' }}>
                <span>OVER {result.line}</span>
                <span className="font-semibold" style={{ color: '#4ade80' }}>{overPct}%</span>
              </div>
              <div className="h-2 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.08)' }}>
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{ width: `${overPct}%`, background: '#22c55e' }}
                />
              </div>
            </div>
            {/* UNDER bar */}
            <div>
              <div className="flex justify-between text-xs mb-1" style={{ color: 'var(--text-secondary)' }}>
                <span>UNDER {result.line}</span>
                <span className="font-semibold" style={{ color: '#f87171' }}>{underPct}%</span>
              </div>
              <div className="h-2 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.08)' }}>
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{ width: `${underPct}%`, background: '#ef4444' }}
                />
              </div>
            </div>
          </div>

          <p className="text-xs" style={{ color: 'var(--text-secondary)', opacity: 0.6 }}>
            {result.disclaimer}
          </p>
        </div>
      )}
    </main>
  );
}
