'use client';

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Area,
  ComposedChart,
  Legend,
} from 'recharts';
import { formatPrice, formatShortDate } from '@/lib/utils';
import type { PricePoint } from '@/lib/api';

interface PriceChartProps {
  data: PricePoint[];
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;

  const point = payload[0]?.payload;
  if (!point) return null;

  return (
    <div className="rounded-lg border border-gray-700 bg-gray-900 px-4 py-3 shadow-xl">
      <p className="mb-2 text-xs font-medium text-gray-300">{label}</p>
      <div className="space-y-1">
        <div className="flex items-center justify-between gap-4 text-sm">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-blue-500" />
            <span className="text-gray-400">均价</span>
          </span>
          <span className="font-medium text-gray-100">
            {formatPrice(point.avg_price)}
          </span>
        </div>
        <div className="flex items-center justify-between gap-4 text-sm">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            <span className="text-gray-400">中位数</span>
          </span>
          <span className="font-medium text-gray-100">
            {formatPrice(point.median_price)}
          </span>
        </div>
        <div className="flex items-center justify-between gap-4 text-sm">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-gray-500" />
            <span className="text-gray-400">最高价</span>
          </span>
          <span className="font-medium text-gray-100">
            {formatPrice(point.max_price)}
          </span>
        </div>
        <div className="flex items-center justify-between gap-4 text-sm">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-gray-600" />
            <span className="text-gray-400">最低价</span>
          </span>
          <span className="font-medium text-gray-100">
            {formatPrice(point.min_price)}
          </span>
        </div>
      </div>
      {point.sample_count !== undefined && (
        <p className="mt-2 border-t border-gray-700 pt-1.5 text-xs text-gray-500">
          样本数: {point.sample_count}
        </p>
      )}
    </div>
  );
}

export default function PriceChart({ data }: PriceChartProps) {
  if (!data || data.length === 0) {
    return (
      <div className="flex h-80 w-full items-center justify-center text-gray-500">
        暂无价格数据
      </div>
    );
  }

  const chartData = data.map((point) => ({
    ...point,
    dateLabel: formatShortDate(point.date),
  }));

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart
          data={chartData}
          margin={{ top: 5, right: 10, left: 10, bottom: 5 }}
        >
          <defs>
            <linearGradient id="rangeGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#1f2937" stopOpacity={0.8} />
              <stop offset="95%" stopColor="#1f2937" stopOpacity={0.2} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis
            dataKey="dateLabel"
            tick={{ fill: '#6b7280', fontSize: 12 }}
            tickLine={false}
            axisLine={{ stroke: '#374151' }}
          />
          <YAxis
            tick={{ fill: '#6b7280', fontSize: 12 }}
            tickLine={false}
            axisLine={{ stroke: '#374151' }}
            tickFormatter={(v) => `¥${(v / 100).toFixed(0)}`}
            width={65}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ paddingTop: '10px' }}
            formatter={(value: string) => (
              <span className="text-xs text-gray-400">{value}</span>
            )}
          />

          {/* Min-Max range as area */}
          <Area
            type="monotone"
            dataKey="max_price"
            stroke="none"
            fill="url(#rangeGradient)"
            name="最高价"
            fillOpacity={1}
          />
          <Area
            type="monotone"
            dataKey="min_price"
            stroke="none"
            fill="#030712"
            name="最低价"
            fillOpacity={1}
          />

          {/* Avg price line (blue-500) */}
          <Line
            type="monotone"
            dataKey="avg_price"
            stroke="#3b82f6"
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4, fill: '#3b82f6', stroke: '#1e3a5f', strokeWidth: 2 }}
            name="均价"
          />

          {/* Median price line (emerald-500) */}
          <Line
            type="monotone"
            dataKey="median_price"
            stroke="#10b981"
            strokeWidth={2}
            strokeDasharray="5 5"
            dot={false}
            activeDot={{ r: 4, fill: '#10b981', stroke: '#064e3b', strokeWidth: 2 }}
            name="中位数"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
