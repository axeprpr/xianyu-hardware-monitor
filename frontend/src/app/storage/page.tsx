import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function StoragePage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="storage" searchParams={searchParams} />;
}
