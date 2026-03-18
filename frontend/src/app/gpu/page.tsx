import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function GpuPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="gpu" searchParams={searchParams} />;
}
