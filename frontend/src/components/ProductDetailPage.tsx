'use client';

import { useEffect, useState, useCallback } from 'react';
import {
  fetchProduct,
  fetchPriceHistory,
  fetchProductListings,
  fetchPriceDistribution,
} from '@/lib/api';
import type { Product, PricePoint, Listing, PriceDistribution, PaginatedResponse } from '@/lib/api';
import { formatPrice, formatPriceChange, getCategoryName } from '@/lib/utils';
import PriceChart from '@/components/PriceChart';
import PriceHeatmap from '@/components/PriceHeatmap';
import PriceRangeBar from '@/components/PriceRangeBar';
import ListingCard from '@/components/ListingCard';
import TrendIndicator from '@/components/TrendIndicator';
import Link from 'next/link';

interface ProductDetailPageProps {
  productId: string;
  categorySlug: string;
}

type TimeRange = 7 | 30 | 90 | 365;

const TIME_RANGES: { label: string; value: TimeRange }[] = [
  { label: '7天', value: 7 },
  { label: '30天', value: 30 },
  { label: '90天', value: 90 },
  { label: '全部', value: 365 },
];

export default function ProductDetailPage({ productId, categorySlug }: ProductDetailPageProps) {
  const [product, setProduct] = useState<Product | null>(null);
  const [priceHistory, setPriceHistory] = useState<PricePoint[]>([]);
  const [listings, setListings] = useState<Listing[]>([]);
  const [listingTotal, setListingTotal] = useState(0);
  const [distribution, setDistribution] = useState<PriceDistribution | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [timeRange, setTimeRange] = useState<TimeRange>(30);

  const numId = parseInt(productId, 10);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(false);
    try {
      const [productData, historyData, listingsData, distData] = await Promise.all([
        fetchProduct(numId),
        fetchPriceHistory(numId, timeRange),
        fetchProductListings(numId, { page: 1, page_size: 12 }),
        fetchPriceDistribution(numId),
      ]);
      setProduct(productData);
      setPriceHistory(historyData);
      setListings(listingsData.items);
      setListingTotal(listingsData.total);
      setDistribution(distData);
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }, [numId, timeRange]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleTimeRangeChange = async (range: TimeRange) => {
    setTimeRange(range);
    try {
      const historyData = await fetchPriceHistory(numId, range);
      setPriceHistory(historyData);
    } catch {
      // Keep existing data on error
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="space-y-4 text-center">
          <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
          <p className="text-gray-400">加载产品数据...</p>
        </div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="space-y-4 text-center">
          <div className="text-5xl">📦</div>
          <h2 className="text-xl font-bold text-gray-200">产品数据加载失败</h2>
          <p className="text-sm text-gray-500">请检查产品是否存在或稍后重试</p>
          <Link
            href={`/${categorySlug}`}
            className="mt-4 inline-block rounded-lg bg-blue-500/20 px-4 py-2 text-sm text-blue-400 transition-colors hover:bg-blue-500/30"
          >
            返回{getCategoryName(categorySlug)}
          </Link>
        </div>
      </div>
    );
  }

  const categoryName = getCategoryName(categorySlug);
  const priceChange7d = formatPriceChange(product.price_change_7d);
  const priceChange30d = formatPriceChange(product.price_change_30d);

  return (
    <div className="space-y-8">
      {/* Breadcrumb */}
      <nav className="flex items-center gap-2 text-sm text-gray-500">
        <Link href="/" className="transition-colors hover:text-gray-300">首页</Link>
        <span>/</span>
        <Link href={`/${categorySlug}`} className="transition-colors hover:text-gray-300">
          {categoryName}
        </Link>
        <span>/</span>
        <span className="text-gray-300">{product.name}</span>
      </nav>

      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm font-medium text-blue-400">{product.brand}</p>
          <h1 className="mt-1 text-2xl font-bold text-gray-100">{product.name}</h1>
        </div>
        <div className="flex items-center gap-4">
          <TrendIndicator change={product.price_change_7d} />
        </div>
      </div>

      {/* Price stats cards */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-4">
          <p className="text-xs text-gray-500">均价</p>
          <p className="mt-1 text-2xl font-bold text-blue-400">
            {formatPrice(product.avg_price)}
          </p>
          <div className="mt-1">
            <span className="text-xs text-gray-500">7日 </span>
            <span className={`text-xs font-medium ${priceChange7d.className}`}>
              {priceChange7d.text}
            </span>
          </div>
        </div>
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-4">
          <p className="text-xs text-gray-500">中位数</p>
          <p className="mt-1 text-2xl font-bold text-emerald-400">
            {formatPrice(product.median_price)}
          </p>
          <div className="mt-1">
            <span className="text-xs text-gray-500">30日 </span>
            <span className={`text-xs font-medium ${priceChange30d.className}`}>
              {priceChange30d.text}
            </span>
          </div>
        </div>
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-4">
          <p className="text-xs text-gray-500">最低价</p>
          <p className="mt-1 text-2xl font-bold text-yellow-400">
            {formatPrice(product.min_price)}
          </p>
          {product.reference_price && (
            <p className="mt-1 text-xs text-gray-500">
              参考价 {formatPrice(product.reference_price)}
            </p>
          )}
        </div>
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-4">
          <p className="text-xs text-gray-500">在售数量</p>
          <p className="mt-1 text-2xl font-bold text-gray-200">
            {product.listing_count} 件
          </p>
          {product.retention_rate !== null && (
            <p className="mt-1 text-xs text-gray-500">
              保值率 {product.retention_rate!.toFixed(1)}%
            </p>
          )}
        </div>
      </div>

      {/* Price chart */}
      <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-200">价格走势</h2>
          <div className="flex items-center gap-1">
            {TIME_RANGES.map((range) => (
              <button
                key={range.value}
                onClick={() => handleTimeRangeChange(range.value)}
                className={`rounded-lg px-3 py-1 text-xs font-medium transition-colors ${
                  timeRange === range.value
                    ? 'bg-blue-500/20 text-blue-400'
                    : 'text-gray-500 hover:bg-gray-800 hover:text-gray-300'
                }`}
              >
                {range.label}
              </button>
            ))}
          </div>
        </div>
        <PriceChart data={priceHistory} />
      </section>

      {/* Price distribution + range bar */}
      {distribution && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
            <h2 className="mb-6 text-lg font-semibold text-gray-200">价格区间</h2>
            <PriceRangeBar
              min={product.min_price}
              max={product.max_price}
              p25={distribution.percentiles.p25}
              median={distribution.percentiles.p50}
              p75={distribution.percentiles.p75}
              avg={product.avg_price}
            />
          </section>

          <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
            <h2 className="mb-4 text-lg font-semibold text-gray-200">价格分布</h2>
            <PriceHeatmap distribution={distribution} />
          </section>
        </div>
      )}

      {/* Specs */}
      {product.specs && Object.keys(product.specs).length > 0 && (
        <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <h2 className="mb-4 text-lg font-semibold text-gray-200">产品规格</h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {Object.entries(product.specs).map(([key, value]) => (
              <div
                key={key}
                className="flex items-center justify-between rounded-lg bg-gray-800/50 px-4 py-2.5"
              >
                <span className="text-sm text-gray-400">{key}</span>
                <span className="text-sm font-medium text-gray-200">{value}</span>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Listings */}
      <section>
        <h2 className="mb-4 text-lg font-semibold text-gray-200">
          在售商品{' '}
          <span className="text-sm font-normal text-gray-500">({listingTotal}件)</span>
        </h2>
        {listings.length === 0 ? (
          <div className="rounded-xl border border-gray-800 bg-gray-900 p-12 text-center">
            <p className="text-gray-500">暂无在售商品</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {listings.map((listing) => (
              <ListingCard key={listing.id} listing={listing} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
