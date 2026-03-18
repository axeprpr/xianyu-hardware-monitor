import {
  fetchDashboardOverview,
  fetchTopDrops,
  fetchTrending,
  fetchCategories,
} from '@/lib/api';
import { formatPrice, formatPriceChange, formatNumber } from '@/lib/utils';
import CategoryCard from '@/components/CategoryCard';
import TrendIndicator from '@/components/TrendIndicator';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

export default async function HomePage() {
  let overview = null;
  let topDrops: any[] = [];
  let trending: any[] = [];
  let categories: any[] = [];
  let error = false;

  try {
    [overview, topDrops, trending, categories] = await Promise.all([
      fetchDashboardOverview(),
      fetchTopDrops(),
      fetchTrending(),
      fetchCategories(),
    ]);
  } catch {
    error = true;
  }

  if (error || !overview) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="space-y-4 text-center">
          <div className="text-5xl">📡</div>
          <h2 className="text-xl font-bold text-gray-200">数据加载失败</h2>
          <p className="text-sm text-gray-500">无法连接到后端服务，请稍后重试</p>
        </div>
      </div>
    );
  }

  const displayCategories = categories.length > 0 ? categories : (overview as any).categories || [];

  return (
    <div className="space-y-8">
      {/* Page header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-100">数据概览</h1>
        <p className="mt-1 text-sm text-gray-500">闲鱼二手硬件实时价格监控</p>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <p className="text-sm text-gray-500">监控型号数</p>
          <p className="mt-1 text-3xl font-bold text-gray-100">
            {formatNumber(overview.total_products)}
          </p>
        </div>
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <p className="text-sm text-gray-500">今日采集商品数</p>
          <p className="mt-1 text-3xl font-bold text-blue-400">
            {formatNumber(overview.total_listings_today)}
          </p>
        </div>
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <p className="text-sm text-gray-500">平均价格变动</p>
          <div className="mt-1 flex items-baseline gap-2">
            <p className={`text-3xl font-bold ${(overview.avg_price_change ?? 0) <= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
              {(overview.avg_price_change ?? 0) > 0 ? '+' : ''}{(overview.avg_price_change ?? 0).toFixed(1)}%
            </p>
            <span className="text-sm text-gray-500">7日</span>
          </div>
        </div>
      </div>

      {/* Category cards */}
      {displayCategories.length > 0 && (
        <section>
          <h2 className="mb-4 text-lg font-semibold text-gray-200">硬件分类</h2>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {displayCategories.map((cat: any) => (
              <CategoryCard key={cat.slug || cat.id} category={cat} />
            ))}
          </div>
        </section>
      )}

      {/* Two columns: Top drops + Trending */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Top drops */}
        <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-emerald-400">
            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6L9 12.75l4.286-4.286a11.948 11.948 0 014.306 6.43l.776 2.898m0 0l3.182-5.511m-3.182 5.51l-5.511-3.181" />
            </svg>
            今日降价排行
          </h2>
          {topDrops.length === 0 ? (
            <p className="py-6 text-center text-sm text-gray-600">暂无数据</p>
          ) : (
            <div className="space-y-1">
              {topDrops.map((item, i) => (
                <Link
                  key={item.id}
                  href={`/${item.category_slug}/${item.id}`}
                  className="flex items-center justify-between rounded-lg px-3 py-2.5 transition-colors hover:bg-gray-800/60"
                >
                  <div className="flex items-center gap-3">
                    <span className={`flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold ${
                      i < 3 ? 'bg-emerald-500/20 text-emerald-400' : 'bg-gray-800 text-gray-500'
                    }`}>
                      {i + 1}
                    </span>
                    <div>
                      <span className="text-sm font-medium text-gray-200">{item.name}</span>
                      <span className="ml-2 text-xs text-gray-500">{item.brand}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-sm text-gray-400">{formatPrice(item.avg_price)}</span>
                    <TrendIndicator change={item.price_change_7d} />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </section>

        {/* Trending */}
        <section className="rounded-xl border border-gray-800 bg-gray-900 p-5">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-blue-400">
            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15.362 5.214A8.252 8.252 0 0112 21 8.25 8.25 0 016.038 7.048 8.287 8.287 0 009 9.6a8.983 8.983 0 013.361-6.867 8.21 8.21 0 003 2.48z" />
            </svg>
            今日热门
          </h2>
          {trending.length === 0 ? (
            <p className="py-6 text-center text-sm text-gray-600">暂无数据</p>
          ) : (
            <div className="space-y-1">
              {trending.map((item, i) => (
                <Link
                  key={item.id}
                  href={`/${item.category_slug}/${item.id}`}
                  className="flex items-center justify-between rounded-lg px-3 py-2.5 transition-colors hover:bg-gray-800/60"
                >
                  <div className="flex items-center gap-3">
                    <span className={`flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold ${
                      i < 3 ? 'bg-blue-500/20 text-blue-400' : 'bg-gray-800 text-gray-500'
                    }`}>
                      {i + 1}
                    </span>
                    <div>
                      <span className="text-sm font-medium text-gray-200">{item.name}</span>
                      <span className="ml-2 text-xs text-gray-500">{item.brand}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-sm text-gray-400">{formatPrice(item.avg_price)}</span>
                    <span className="text-xs text-gray-500">{item.listing_count}件</span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
