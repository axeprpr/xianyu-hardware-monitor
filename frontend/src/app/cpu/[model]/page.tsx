import ProductDetailPage from '@/components/ProductDetailPage';

export default function CpuDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="cpu" />;
}
