import { fetchCategoryProducts } from '@/lib/api';
import { getCategoryName } from '@/lib/utils';
import ProductTable from '@/components/ProductTable';
import Link from 'next/link';

interface CategoryPageProps {
  slug: string;
}

export default async function CategoryPage({ slug }: CategoryPageProps) {
  const categoryName = getCategoryName(slug);
  let products: any[] = [];
  let error = false;

  try {
    products = await fetchCategoryProducts(slug);
  } catch (e) {
    error = true;
  }

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Breadcrumb */}
        <nav className="flex items-center gap-2 text-sm text-gray-400">
          <Link href="/" className="hover:text-gray-200 transition-colors">
            首页
          </Link>
          <span>/</span>
          <span className="text-gray-200">{categoryName}</span>
        </nav>

        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-white">{categoryName}</h1>
          <p className="mt-2 text-gray-400">
            追踪闲鱼平台二手{categoryName}的价格走势，覆盖主流及旗舰型号
          </p>
        </div>

        {/* Filter Buttons */}
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-400 mr-2">品牌筛选:</span>
          <button className="px-4 py-1.5 text-sm rounded-lg border bg-blue-600 border-blue-500 text-white transition-colors">
            全部
          </button>
          {/* Additional brand filters can be dynamically populated */}
        </div>

        {/* Content */}
        {error ? (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-12 text-center">
            <p className="text-gray-400">数据加载失败，请稍后重试</p>
          </div>
        ) : products.length === 0 ? (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-12 text-center">
            <p className="text-gray-400">暂无{categoryName}数据</p>
          </div>
        ) : (
          <ProductTable products={products} categorySlug={slug} />
        )}
      </div>
    </div>
  );
}
