'use client';

import { formatPrice } from '@/lib/utils';
import type { PriceDistribution } from '@/lib/api';

interface PriceHeatmapProps {
  distribution: PriceDistribution;
}

function getBucketColor(count: number, maxCount: number): string {
  if (maxCount === 0 || count === 0) return 'bg-gray-800/50';
  const ratio = count / maxCount;

  if (ratio < 0.15) return 'bg-emerald-900/40 border-emerald-800/30';
  if (ratio < 0.3) return 'bg-emerald-700/40 border-emerald-600/30';
  if (ratio < 0.45) return 'bg-emerald-500/30 border-emerald-500/30';
  if (ratio < 0.6) return 'bg-yellow-600/30 border-yellow-500/30';
  if (ratio < 0.75) return 'bg-orange-600/30 border-orange-500/30';
  if (ratio < 0.9) return 'bg-rose-600/30 border-rose-500/30';
  return 'bg-rose-500/40 border-rose-400/30';
}

function getTextColor(count: number, maxCount: number): string {
  if (maxCount === 0 || count === 0) return 'text-gray-600';
  const ratio = count / maxCount;

  if (ratio < 0.3) return 'text-emerald-400';
  if (ratio < 0.6) return 'text-yellow-400';
  if (ratio < 0.8) return 'text-orange-400';
  return 'text-rose-400';
}

export default function PriceHeatmap({ distribution }: PriceHeatmapProps) {
  const { buckets, percentiles } = distribution;

  if (!buckets || buckets.length === 0) {
    return (
      <div className="flex h-32 items-center justify-center text-sm text-gray-500">
        暂无分布数据
      </div>
    );
  }

  const maxCount = Math.max(...buckets.map((b) => b.count));

  return (
    <div className="space-y-4">
      {/* Grid of buckets */}
      <div className="grid grid-cols-4 gap-1.5 sm:grid-cols-6 md:grid-cols-8 lg:grid-cols-10">
        {buckets.map((bucket, i) => (
          <div
            key={i}
            className={`group relative flex flex-col items-center justify-center rounded-md border p-2 transition-transform hover:scale-105 ${getBucketColor(bucket.count, maxCount)}`}
          >
            <span className={`text-xs font-medium ${getTextColor(bucket.count, maxCount)}`}>
              {formatPrice(bucket.range_start)}
            </span>
            <span className="text-[10px] text-gray-500">{bucket.count}件</span>

            {/* Hover tooltip */}
            <div className="pointer-events-none absolute -top-12 left-1/2 z-10 hidden -translate-x-1/2 rounded-md border border-gray-700 bg-gray-900 px-2.5 py-1.5 text-xs whitespace-nowrap shadow-lg group-hover:block">
              <span className="text-gray-300">
                {formatPrice(bucket.range_start)} - {formatPrice(bucket.range_end)}
              </span>
              <br />
              <span className="text-gray-400">{bucket.count} 件在售</span>
            </div>
          </div>
        ))}
      </div>

      {/* Color legend */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-emerald-500/40" />
          <span>较少</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-yellow-500/40" />
          <span>适中</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-sm bg-rose-500/40" />
          <span>较多</span>
        </div>
      </div>

      {/* Percentile markers */}
      <div className="flex flex-wrap gap-3 rounded-lg border border-gray-800 bg-gray-900/50 px-4 py-3">
        <div className="text-xs">
          <span className="text-gray-500">P10</span>{' '}
          <span className="font-medium text-gray-300">{formatPrice(percentiles.p10)}</span>
        </div>
        <div className="text-xs">
          <span className="text-gray-500">P25</span>{' '}
          <span className="font-medium text-emerald-400">{formatPrice(percentiles.p25)}</span>
        </div>
        <div className="text-xs">
          <span className="text-gray-500">P50</span>{' '}
          <span className="font-medium text-blue-400">{formatPrice(percentiles.p50)}</span>
        </div>
        <div className="text-xs">
          <span className="text-gray-500">P75</span>{' '}
          <span className="font-medium text-yellow-400">{formatPrice(percentiles.p75)}</span>
        </div>
        <div className="text-xs">
          <span className="text-gray-500">P90</span>{' '}
          <span className="font-medium text-rose-400">{formatPrice(percentiles.p90)}</span>
        </div>
      </div>
    </div>
  );
}
