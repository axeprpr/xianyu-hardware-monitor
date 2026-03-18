import ProductDetailPage from '@/components/ProductDetailPage';

export default function LaptopDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="laptop" />;
}
