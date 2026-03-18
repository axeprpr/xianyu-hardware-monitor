import ProductDetailPage from '@/components/ProductDetailPage';

export default function GpuDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="gpu" />;
}
