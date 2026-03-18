import Link from 'next/link';
import { formatPrice, getCategoryIcon } from '@/lib/utils';
import type { Category } from '@/lib/api';

interface CategoryCardProps {
  category: Category;
}

export default function CategoryCard({ category }: CategoryCardProps) {
  const icon = getCategoryIcon(category.slug);
  const topProducts = category.top_products || [];

  return (
    <Link
      href={`/${category.slug}`}
      className="group block rounded-xl border border-gray-800 bg-gray-900 p-5 transition-all hover:bg-gray-800 hover:border-gray-700"
    >
      {/* Header */}
      <div className="mb-4 flex items-center gap-3">
        <span className="text-2xl">{icon}</span>
        <div>
          <h3 className="font-semibold text-gray-100 transition-colors group-hover:text-blue-400">
            {category.name}
          </h3>
          <p className="text-xs text-gray-500">
            {category.product_count} 款产品
          </p>
        </div>
      </div>

      {/* Top 3 products */}
      <div className="space-y-2.5">
        {topProducts.slice(0, 3).map((product) => (
          <div
            key={product.id}
            className="flex items-center justify-between text-sm"
          >
            <span className="max-w-[140px] truncate text-gray-400">
              {product.name}
            </span>
            <span className="font-medium text-gray-200">
              {formatPrice(product.avg_price)}
            </span>
          </div>
        ))}

        {topProducts.length === 0 && (
          <p className="py-4 text-center text-xs text-gray-600">暂无数据</p>
        )}
      </div>

      {/* View more hint */}
      <div className="mt-4 text-center text-xs text-gray-600 transition-colors group-hover:text-blue-400/60">
        查看全部 &rarr;
      </div>
    </Link>
  );
}
