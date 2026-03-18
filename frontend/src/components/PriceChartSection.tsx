'use client';

import { useState, useEffect } from 'react';
import { fetchPriceHistory } from '@/lib/api';
import PriceChart from '@/components/PriceChart';
import type { PricePoint } from '@/lib/api';

interface PriceChartSectionProps {
  productId: number;
  initialData: PricePoint[];
}

export default function PriceChartSection({ productId, initialData }: PriceChartSectionProps) {
  const [days, setDays] = useState(30);
  const [data, setData] = useState<PricePoint[]>(initialData);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (days === 30 && initialData.length > 0) {
      setData(initialData);
      return;
    }

    setLoading(true);
    fetchPriceHistory(productId, days)
      .then(setData)
      .catch(() => setData([]))
      .finally(() => setLoading(false));
  }, [days, productId, initialData]);

  const periods = [
    { label: '7天', value: 7 },
    { label: '30天', value: 30 },
    { label: '90天', value: 90 },
    { label: '全部', value: 365 },
  ];

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-200">价格走势</h2>
        <div className="flex gap-1">
          {periods.map((p) => (
            <button
              key={p.value}
              onClick={() => setDays(p.value)}
              className={`rounded-lg px-3 py-1 text-xs font-medium transition-colors ${
                days === p.value
                  ? 'bg-blue-500/20 text-blue-400'
                  : 'text-gray-500 hover:bg-gray-800 hover:text-gray-300'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="flex h-80 items-center justify-center text-gray-500">
          加载中...
        </div>
      ) : (
        <PriceChart data={data} />
      )}
    </div>
  );
}
