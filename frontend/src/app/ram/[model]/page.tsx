import ProductDetailPage from '@/components/ProductDetailPage';

export default function RamDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="ram" />;
}
