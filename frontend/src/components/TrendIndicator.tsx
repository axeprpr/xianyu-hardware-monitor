interface TrendIndicatorProps {
  change: number | null;
}

export default function TrendIndicator({ change }: TrendIndicatorProps) {
  if (change === null || change === undefined) {
    return <span className="text-xs text-gray-600">--</span>;
  }

  const isPositive = change > 0;
  const isNegative = change < 0;
  const isNeutral = change === 0;

  const sign = isPositive ? '+' : '';
  const text = `${sign}${change.toFixed(1)}%`;

  if (isNeutral) {
    return (
      <span className="inline-flex items-center gap-0.5 text-xs font-medium text-gray-400">
        <span>0.0%</span>
      </span>
    );
  }

  // Price drop = green (good for buyers), price increase = red (bad for buyers)
  const colorClass = isNegative ? 'text-emerald-400' : 'text-rose-400';

  return (
    <span className={`inline-flex items-center gap-0.5 text-xs font-medium ${colorClass}`}>
      {isPositive ? (
        <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 15.75l7.5-7.5 7.5 7.5" />
        </svg>
      ) : (
        <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
        </svg>
      )}
      <span>{text}</span>
    </span>
  );
}
