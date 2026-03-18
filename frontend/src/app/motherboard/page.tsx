import CategoryPage from '@/components/CategoryPageView';

export const dynamic = 'force-dynamic';

export default async function MotherboardPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  return <CategoryPage slug="motherboard" searchParams={searchParams} />;
}
