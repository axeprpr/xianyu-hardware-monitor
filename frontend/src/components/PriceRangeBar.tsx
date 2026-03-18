import { formatPrice } from '@/lib/utils';

interface PriceRangeBarProps {
  min: number;
  max: number;
  p25: number;
  median: number;
  p75: number;
  avg: number;
}

export default function PriceRangeBar({
  min,
  max,
  p25,
  median,
  p75,
  avg,
}: PriceRangeBarProps) {
  const range = max - min;
  if (range <= 0) {
    return (
      <div className="text-sm text-gray-500">
        {formatPrice(min)}
      </div>
    );
  }

  const toPercent = (value: number) =>
    Math.max(0, Math.min(100, ((value - min) / range) * 100));

  const p25Pct = toPercent(p25);
  const medianPct = toPercent(median);
  const p75Pct = toPercent(p75);
  const avgPct = toPercent(avg);

  return (
    <div className="space-y-3">
      {/* Bar container */}
      <div className="relative h-8 w-full rounded-full bg-gray-800">
        {/* Full range gradient */}
        <div
          className="absolute inset-y-0 rounded-full"
          style={{
            left: '0%',
            right: '0%',
            background:
              'linear-gradient(to right, #10b981, #3b82f6, #f59e0b, #f43f5e)',
            opacity: 0.15,
          }}
        />

        {/* IQR range (P25-P75) */}
        <div
          className="absolute inset-y-1 rounded-full bg-blue-500/30 border border-blue-500/20"
          style={{
            left: `${p25Pct}%`,
            width: `${p75Pct - p25Pct}%`,
          }}
        />

        {/* P25 marker */}
        <div
          className="absolute top-0 h-full w-0.5 bg-emerald-400/60"
          style={{ left: `${p25Pct}%` }}
          title={`P25: ${formatPrice(p25)}`}
        />

        {/* Median marker */}
        <div
          className="absolute top-0 h-full w-1 bg-blue-400"
          style={{ left: `${medianPct}%` }}
          title={`中位数: ${formatPrice(median)}`}
        />

        {/* P75 marker */}
        <div
          className="absolute top-0 h-full w-0.5 bg-yellow-400/60"
          style={{ left: `${p75Pct}%` }}
          title={`P75: ${formatPrice(p75)}`}
        />

        {/* Avg marker (diamond) */}
        <div
          className="absolute top-1/2 -translate-x-1/2 -translate-y-1/2"
          style={{ left: `${avgPct}%` }}
          title={`均价: ${formatPrice(avg)}`}
        >
          <div className="h-3 w-3 rotate-45 rounded-sm border-2 border-rose-400 bg-rose-400/30" />
        </div>
      </div>

      {/* Labels */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        <span>{formatPrice(min)}</span>
        <span>{formatPrice(max)}</span>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs">
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2 w-2 rounded-full bg-emerald-400/60" />
          <span className="text-gray-500">P25</span>
          <span className="text-gray-300">{formatPrice(p25)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2 w-3 rounded-full bg-blue-400" />
          <span className="text-gray-500">中位数</span>
          <span className="text-gray-300">{formatPrice(median)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2 w-2 rounded-full bg-yellow-400/60" />
          <span className="text-gray-500">P75</span>
          <span className="text-gray-300">{formatPrice(p75)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-3 w-3 rotate-45 rounded-sm border border-rose-400 bg-rose-400/30" />
          <span className="text-gray-500">均价</span>
          <span className="text-gray-300">{formatPrice(avg)}</span>
        </div>
      </div>
    </div>
  );
}
