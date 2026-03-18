import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function CpuPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="cpu" searchParams={searchParams} />;
}
