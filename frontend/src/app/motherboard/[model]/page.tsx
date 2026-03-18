import ProductDetailPage from '@/components/ProductDetailPage';

export default function MotherboardDetailPage({ params }: { params: { model: string } }) {
  return <ProductDetailPage productId={params.model} categorySlug="motherboard" />;
}
