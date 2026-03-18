'use client';

import { useState } from 'react';
import Link from 'next/link';
import { LineChart, Line, ResponsiveContainer } from 'recharts';
import { formatPrice, formatPriceChange, formatNumber } from '@/lib/utils';
import type { ProductSummary } from '@/lib/api';
import TrendIndicator from './TrendIndicator';

interface ProductTableProps {
  products: ProductSummary[];
  categorySlug: string;
}

type SortKey =
  | 'name'
  | 'brand'
  | 'avg_price'
  | 'price_change_7d'
  | 'listing_count'
  | 'reference_price'
  | 'retention_rate';

function MiniSparkline({ data }: { data: number[] }) {
  const chartData = data.map((v, i) => ({ v, i }));
  const isUp = data.length >= 2 && data[data.length - 1] > data[0];
  const color = isUp ? '#f43f5e' : '#10b981';

  return (
    <div className="h-8 w-20">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <Line
            type="monotone"
            dataKey="v"
            stroke={color}
            strokeWidth={1.5}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function SortIcon({ active, asc }: { active: boolean; asc: boolean }) {
  if (!active) {
    return <span className="ml-1 text-gray-600">&#8597;</span>;
  }
  return (
    <span className="ml-1 text-blue-400">
      {asc ? (
        <svg className="inline h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 15.75l7.5-7.5 7.5 7.5" />
        </svg>
      ) : (
        <svg className="inline h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
        </svg>
      )}
    </span>
  );
}

export default function ProductTable({ products, categorySlug }: ProductTableProps) {
  const [sortKey, setSortKey] = useState<SortKey>('avg_price');
  const [sortAsc, setSortAsc] = useState(true);

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortKey(key);
      setSortAsc(true);
    }
  };

  const sorted = [...products].sort((a, b) => {
    const av = a[sortKey] ?? 0;
    const bv = b[sortKey] ?? 0;
    if (typeof av === 'string' && typeof bv === 'string') {
      return sortAsc ? av.localeCompare(bv) : bv.localeCompare(av);
    }
    return sortAsc ? (av as number) - (bv as number) : (bv as number) - (av as number);
  });

  const columns: { key: SortKey; label: string; align: string }[] = [
    { key: 'name', label: '型号', align: 'text-left' },
    { key: 'brand', label: '品牌', align: 'text-left' },
    { key: 'avg_price', label: '当前均价', align: 'text-right' },
    { key: 'price_change_7d', label: '7日涨跌', align: 'text-center' },
    { key: 'listing_count', label: '在售数量', align: 'text-right' },
    { key: 'reference_price', label: '参考价', align: 'text-right' },
    { key: 'retention_rate', label: '保值率', align: 'text-right' },
  ];

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-800">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-800 bg-gray-900/50">
            {columns.map((col) => (
              <th
                key={col.key}
                className={`cursor-pointer px-4 py-3 font-medium text-gray-400 hover:text-gray-200 ${col.align}`}
                onClick={() => handleSort(col.key)}
              >
                {col.label}
                <SortIcon active={sortKey === col.key} asc={sortAsc} />
              </th>
            ))}
            <th className="px-4 py-3 text-center font-medium text-gray-400">趋势</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((product) => {
            const priceChange = formatPriceChange(product.price_change_7d);

            return (
              <tr
                key={product.id}
                className="border-b border-gray-800/50 transition-colors hover:bg-gray-800/30"
              >
                {/* 型号 */}
                <td className="px-4 py-3">
                  <Link
                    href={`/${categorySlug}/${product.id}`}
                    className="font-medium text-gray-200 transition-colors hover:text-blue-400"
                  >
                    {product.name}
                  </Link>
                </td>

                {/* 品牌 */}
                <td className="px-4 py-3 text-gray-400">{product.brand}</td>

                {/* 当前均价 */}
                <td className="px-4 py-3 text-right">
                  <span className="font-semibold text-gray-100">
                    {formatPrice(product.avg_price)}
                  </span>
                </td>

                {/* 7日涨跌 */}
                <td className="px-4 py-3 text-center">
                  <TrendIndicator change={product.price_change_7d} />
                </td>

                {/* 在售数量 */}
                <td className="px-4 py-3 text-right text-gray-300">
                  {formatNumber(product.listing_count)}
                </td>

                {/* 参考价 */}
                <td className="px-4 py-3 text-right text-gray-400">
                  {product.reference_price
                    ? formatPrice(product.reference_price)
                    : '--'}
                </td>

                {/* 保值率 */}
                <td className="px-4 py-3 text-right">
                  {product.retention_rate !== null ? (
                    <span
                      className={`font-medium ${
                        product.retention_rate! > 80
                          ? 'text-rose-400'
                          : product.retention_rate! > 60
                            ? 'text-yellow-400'
                            : 'text-emerald-400'
                      }`}
                    >
                      {product.retention_rate!.toFixed(1)}%
                    </span>
                  ) : (
                    <span className="text-gray-600">--</span>
                  )}
                </td>

                {/* Mini sparkline */}
                <td className="px-4 py-3">
                  <div className="flex justify-center">
                    {product.sparkline && product.sparkline.length > 1 ? (
                      <MiniSparkline data={product.sparkline} />
                    ) : (
                      <span className="text-gray-600">--</span>
                    )}
                  </div>
                </td>
              </tr>
            );
          })}

          {sorted.length === 0 && (
            <tr>
              <td colSpan={8} className="px-4 py-12 text-center text-gray-500">
                暂无数据
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
