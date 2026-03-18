import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function LaptopPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="laptop" searchParams={searchParams} />;
}
