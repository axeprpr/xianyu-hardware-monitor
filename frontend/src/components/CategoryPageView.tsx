import { fetchCategoryProducts } from '@/lib/api';
import { getCategoryName, getCategoryIcon } from '@/lib/utils';
import ProductTable from '@/components/ProductTable';

interface CategoryPageProps {
  slug: string;
  searchParams?: { [key: string]: string | string[] | undefined };
}

export default async function CategoryPage({ slug, searchParams }: CategoryPageProps) {
  const brand = typeof searchParams?.brand === 'string' ? searchParams.brand : undefined;
  const page = typeof searchParams?.page === 'string' ? parseInt(searchParams.page, 10) : 1;

  let productsData = null;
  let error = false;

  try {
    productsData = await fetchCategoryProducts(slug, {
      page,
      page_size: 50,
      brand,
    });
  } catch {
    error = true;
  }

  const categoryName = getCategoryName(slug);
  const categoryIcon = getCategoryIcon(slug);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <span className="text-3xl">{categoryIcon}</span>
        <div>
          <h1 className="text-2xl font-bold text-gray-100">{categoryName}</h1>
          <p className="text-sm text-gray-500">
            {productsData ? `共 ${productsData.total} 款产品` : '加载中...'}
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-2">
        <FilterLink href={`/${slug}`} active={!brand} label="全部" />
        {slug === 'cpu' && (
          <>
            <FilterLink href={`/${slug}?brand=Intel`} active={brand === 'Intel'} label="Intel" />
            <FilterLink href={`/${slug}?brand=AMD`} active={brand === 'AMD'} label="AMD" />
          </>
        )}
        {slug === 'gpu' && (
          <>
            <FilterLink href={`/${slug}?brand=NVIDIA`} active={brand === 'NVIDIA'} label="NVIDIA" />
            <FilterLink href={`/${slug}?brand=AMD`} active={brand === 'AMD'} label="AMD" />
          </>
        )}
        {slug === 'motherboard' && (
          <>
            <FilterLink href={`/${slug}?brand=华硕`} active={brand === '华硕'} label="华硕" />
            <FilterLink href={`/${slug}?brand=微星`} active={brand === '微星'} label="微星" />
            <FilterLink href={`/${slug}?brand=技嘉`} active={brand === '技嘉'} label="技嘉" />
          </>
        )}
        {slug === 'ram' && (
          <>
            <FilterLink href={`/${slug}?brand=三星`} active={brand === '三星'} label="三星" />
            <FilterLink href={`/${slug}?brand=海力士`} active={brand === '海力士'} label="海力士" />
            <FilterLink href={`/${slug}?brand=金士顿`} active={brand === '金士顿'} label="金士顿" />
          </>
        )}
        {slug === 'storage' && (
          <>
            <FilterLink href={`/${slug}?brand=三星`} active={brand === '三星'} label="三星" />
            <FilterLink href={`/${slug}?brand=西部数据`} active={brand === '西部数据'} label="西部数据" />
            <FilterLink href={`/${slug}?brand=致钛`} active={brand === '致钛'} label="致钛" />
          </>
        )}
        {slug === 'laptop' && (
          <>
            <FilterLink href={`/${slug}?brand=联想`} active={brand === '联想'} label="联想" />
            <FilterLink href={`/${slug}?brand=苹果`} active={brand === '苹果'} label="苹果" />
            <FilterLink href={`/${slug}?brand=华为`} active={brand === '华为'} label="华为" />
            <FilterLink href={`/${slug}?brand=小米`} active={brand === '小米'} label="小米" />
          </>
        )}
      </div>

      {/* Table */}
      {error ? (
        <div className="flex items-center justify-center rounded-xl border border-gray-800 bg-gray-900 py-16">
          <div className="text-center">
            <p className="text-lg text-gray-400">数据加载失败</p>
            <p className="mt-1 text-sm text-gray-600">请检查后端服务是否正常运行</p>
          </div>
        </div>
      ) : productsData ? (
        <>
          <ProductTable products={productsData.items} categorySlug={slug} />

          {/* Pagination */}
          {productsData.total_pages > 1 && (
            <div className="flex items-center justify-center gap-2">
              {Array.from({ length: Math.min(productsData.total_pages, 10) }, (_, i) => i + 1).map(
                (p) => (
                  <a
                    key={p}
                    href={`/${slug}?page=${p}${brand ? `&brand=${brand}` : ''}`}
                    className={`flex h-9 w-9 items-center justify-center rounded-lg text-sm transition-colors ${
                      p === page
                        ? 'bg-blue-500 text-white'
                        : 'bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-gray-200'
                    }`}
                  >
                    {p}
                  </a>
                )
              )}
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}

function FilterLink({
  href,
  active,
  label,
}: {
  href: string;
  active: boolean;
  label: string;
}) {
  return (
    <a
      href={href}
      className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
        active
          ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
          : 'bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-gray-200 border border-transparent'
      }`}
    >
      {label}
    </a>
  );
}
