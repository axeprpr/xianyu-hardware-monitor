'use client';

import { Suspense, useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { searchProducts, type SearchResult, type PaginatedResponse } from '@/lib/api';
import { formatPrice } from '@/lib/utils';
import TrendIndicator from '@/components/TrendIndicator';

function SearchResults() {
  const searchParams = useSearchParams();
  const query = searchParams.get('q') || '';
  const [results, setResults] = useState<PaginatedResponse<SearchResult> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!query.trim()) {
      setResults(null);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    searchProducts(query)
      .then((data) => {
        if (!cancelled) setResults(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, [query]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">搜索结果</h1>
        {query && (
          <p className="mt-1 text-gray-400">
            关键词: &quot;{query}&quot;
            {results && ` \u2014 共 ${results.total} 条结果`}
          </p>
        )}
      </div>

      {!query.trim() && (
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-12 text-center">
          <p className="text-lg text-gray-400">请输入搜索关键词</p>
          <p className="mt-2 text-sm text-gray-500">例如: i5-13600K、RTX 4070、DDR5</p>
        </div>
      )}

      {loading && (
        <div className="flex items-center justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
          <span className="ml-3 text-gray-400">搜索中...</span>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-500/20 bg-red-500/10 p-6 text-center">
          <p className="text-red-400">搜索失败: {error}</p>
        </div>
      )}

      {results && results.items.length === 0 && (
        <div className="rounded-xl border border-gray-800 bg-gray-900 p-12 text-center">
          <p className="text-lg text-gray-400">未找到相关型号</p>
          <p className="mt-2 text-sm text-gray-500">试试其他关键词，如品牌名、型号名</p>
        </div>
      )}

      {results && results.items.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {results.items.map((item) => (
            <Link
              key={item.id}
              href={`/${item.category_slug}/${item.id}`}
              className="group rounded-xl border border-gray-800 bg-gray-900 p-5 transition-colors hover:border-gray-700 hover:bg-gray-800"
            >
              <div className="flex items-start justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-sm text-gray-500">{item.brand}</p>
                  <h3 className="mt-1 truncate text-lg font-semibold text-white transition-colors group-hover:text-blue-400">
                    {item.name}
                  </h3>
                  <p className="mt-1 text-xs text-gray-600">{item.category}</p>
                </div>
              </div>
              <div className="mt-4 flex items-end justify-between">
                <div>
                  <p className="text-xs text-gray-500">当前均价</p>
                  <p className="text-xl font-bold text-white">{formatPrice(item.avg_price)}</p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-gray-500">在售 {item.listing_count} 件</p>
                  <TrendIndicator change={item.price_change_7d} />
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center py-20">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
        </div>
      }
    >
      <SearchResults />
    </Suspense>
  );
}
