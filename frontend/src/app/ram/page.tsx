import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function RamPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="ram" searchParams={searchParams} />;
}
