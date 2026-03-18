import ProductDetailPage from '@/components/ProductDetailPage';

export default function StorageDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="storage" />;
}
