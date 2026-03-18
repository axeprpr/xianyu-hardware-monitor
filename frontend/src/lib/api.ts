const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ─── TypeScript Interfaces (matching backend API responses) ──────────────────

export interface Category {
  id: number;
  name: string;
  slug: string;
  icon: string | null;
  sort_order: number;
  product_count: number;
}

export interface LatestPriceInfo {
  avg_price: number | null;
  median_price: number | null;
  min_price: number | null;
  max_price: number | null;
  listing_count: number;
  snapshot_time: string | null;
}

export interface ProductSummary {
  id: number;
  name: string;
  brand: string;
  model: string;
  series: string | null;
  reference_price: number | null;
  is_active: boolean;
  latest_price: LatestPriceInfo | null;
  // computed fields for display
  avg_price: number;
  median_price: number;
  min_price: number;
  max_price: number;
  listing_count: number;
  retention_rate: number | null;
  price_change_7d: number | null;
  sparkline?: number[];
}

export interface Product {
  id: number;
  name: string;
  brand: string;
  model: string;
  category: string;
  category_slug: string;
  series: string | null;
  specs: Record<string, string>;
  avg_price: number;
  median_price: number;
  min_price: number;
  max_price: number;
  listing_count: number;
  reference_price: number | null;
  retention_rate: number | null;
  price_change_7d: number | null;
  price_change_30d: number | null;
  created_at: string;
}

export interface PricePoint {
  time: string;
  date: string;
  avg_price: number;
  median_price: number;
  min_price: number;
  max_price: number;
  listing_count: number;
  sample_count: number;
}

export interface Listing {
  id: number;
  xianyu_id: string;
  title: string;
  price: number;
  condition: string;
  description: string | null;
  location: string | null;
  seller_id: string | null;
  is_sold: boolean;
  first_seen_at: string;
  last_seen_at: string;
}

export interface PriceDistribution {
  buckets: { range_start: number; range_end: number; count: number }[];
  percentiles: {
    p10: number;
    p25: number;
    p50: number;
    p75: number;
    p90: number;
  };
}

export interface DashboardOverview {
  total_products: number;
  active_products: number;
  total_listings_today: number;
  avg_price_change: number | null;
}

export interface TopDrop {
  product_id: number;
  id: number;
  brand: string;
  model: string;
  name: string;
  series: string | null;
  previous_avg_price: number;
  current_avg_price: number;
  drop_yuan: number;
  drop_pct: number;
  avg_price: number;
  price_change_7d: number;
  category_slug?: string;
}

export interface TrendingProduct {
  product_id: number;
  id: number;
  brand: string;
  model: string;
  name: string;
  series: string | null;
  avg_price: number;
  listing_count: number;
  price_change_7d: number | null;
  category_slug?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface SearchResult {
  id: number;
  name: string;
  brand: string;
  model: string;
  category: string;
  category_slug: string;
  avg_price: number;
  listing_count: number;
  price_change_7d: number | null;
}

// ─── API Helpers ─────────────────────────────────────────────────────────────

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    next: { revalidate: 60 },
  });

  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${res.statusText} for ${url}`);
  }

  return res.json();
}

/** Transform backend ProductBrief into our ProductSummary with flat fields */
function transformProduct(raw: any): ProductSummary {
  const lp = raw.latest_price;
  return {
    ...raw,
    name: raw.model || raw.name,
    avg_price: lp?.avg_price ?? 0,
    median_price: lp?.median_price ?? 0,
    min_price: lp?.min_price ?? 0,
    max_price: lp?.max_price ?? 0,
    listing_count: lp?.listing_count ?? 0,
    retention_rate: (raw.reference_price && lp?.avg_price)
      ? Math.round((lp.avg_price / raw.reference_price) * 100 * 10) / 10
      : null,
    price_change_7d: null,
    sparkline: undefined,
  };
}

// ─── API Functions ───────────────────────────────────────────────────────────

export async function fetchCategories(): Promise<Category[]> {
  return apiFetch<Category[]>('/api/categories');
}

export async function fetchCategoryProducts(
  slug: string,
  params?: {
    page?: number;
    page_size?: number;
    sort_by?: string;
    sort_order?: string;
    brand?: string;
    series?: string;
  }
): Promise<PaginatedResponse<ProductSummary>> {
  const searchParams = new URLSearchParams();
  if (params?.page) searchParams.set('page', String(params.page));
  if (params?.page_size) searchParams.set('page_size', String(params.page_size));
  if (params?.sort_by) searchParams.set('sort_by', params.sort_by);
  if (params?.sort_order) searchParams.set('sort_order', params.sort_order);
  if (params?.brand) searchParams.set('brand', params.brand);
  if (params?.series) searchParams.set('series', params.series);

  const qs = searchParams.toString();
  const raw = await apiFetch<any>(
    `/api/categories/${slug}/products${qs ? `?${qs}` : ''}`
  );

  return {
    ...raw,
    total_pages: Math.ceil((raw.total || 0) / (raw.page_size || 20)),
    items: (raw.items || []).map(transformProduct),
  };
}

export async function fetchProduct(id: number): Promise<Product> {
  const raw = await apiFetch<any>(`/api/products/${id}`);
  // The product detail route may return data in various shapes; normalize
  return {
    ...raw,
    name: raw.model || raw.name,
    category: raw.category_name || raw.category || '',
    category_slug: raw.category_slug || '',
    specs: raw.spec_json || raw.specs || {},
    avg_price: raw.avg_price ?? raw.latest_price?.avg_price ?? 0,
    median_price: raw.median_price ?? raw.latest_price?.median_price ?? 0,
    min_price: raw.min_price ?? raw.latest_price?.min_price ?? 0,
    max_price: raw.max_price ?? raw.latest_price?.max_price ?? 0,
    listing_count: raw.listing_count ?? raw.latest_price?.listing_count ?? 0,
    retention_rate: raw.retention_rate ?? null,
    price_change_7d: raw.price_change_7d ?? null,
    price_change_30d: raw.price_change_30d ?? null,
  };
}

export async function fetchPriceHistory(
  id: number,
  days: number = 30
): Promise<PricePoint[]> {
  const raw = await apiFetch<any[]>(`/api/products/${id}/price-history?days=${days}`);
  return raw.map((p: any) => ({
    ...p,
    date: p.time || p.date,
    sample_count: p.listing_count || p.sample_count || 0,
  }));
}

export async function fetchProductListings(
  id: number,
  params?: { page?: number; page_size?: number; sort_by?: string }
): Promise<PaginatedResponse<Listing>> {
  const searchParams = new URLSearchParams();
  if (params?.page) searchParams.set('page', String(params.page));
  if (params?.page_size) searchParams.set('page_size', String(params.page_size));
  if (params?.sort_by) searchParams.set('sort_by', params.sort_by);

  const qs = searchParams.toString();
  const raw = await apiFetch<any>(
    `/api/products/${id}/listings${qs ? `?${qs}` : ''}`
  );
  return {
    ...raw,
    total_pages: Math.ceil((raw.total || 0) / (raw.page_size || 20)),
  };
}

export async function fetchPriceDistribution(
  id: number
): Promise<PriceDistribution> {
  return apiFetch<PriceDistribution>(`/api/products/${id}/distribution`);
}

export async function fetchDashboardOverview(): Promise<DashboardOverview> {
  const raw = await apiFetch<any>('/api/dashboard/overview');
  return {
    total_products: raw.total_products || 0,
    active_products: raw.active_products || 0,
    total_listings_today: raw.today_listings || raw.total_listings_today || 0,
    avg_price_change: raw.avg_price_change_pct ?? raw.avg_price_change ?? 0,
  };
}

export async function fetchTopDrops(): Promise<TopDrop[]> {
  const raw = await apiFetch<any>('/api/dashboard/top-drops');
  const items = raw.items || raw || [];
  return items.map((item: any) => ({
    ...item,
    id: item.product_id || item.id,
    name: item.model || item.name,
    avg_price: item.current_avg_price ?? item.avg_price ?? 0,
    price_change_7d: -(item.drop_pct || 0),
  }));
}

export async function fetchTrending(): Promise<TrendingProduct[]> {
  const raw = await apiFetch<any>('/api/dashboard/trending');
  const items = raw.items || raw || [];
  return items.map((item: any) => ({
    ...item,
    id: item.product_id || item.id,
    name: item.model || item.name,
  }));
}

export async function searchProducts(
  query: string,
  params?: { page?: number; page_size?: number }
): Promise<PaginatedResponse<SearchResult>> {
  const searchParams = new URLSearchParams({ q: query });
  if (params?.page) searchParams.set('page', String(params.page));
  if (params?.page_size) searchParams.set('page_size', String(params.page_size));

  const raw = await apiFetch<any>(`/api/search?${searchParams.toString()}`);
  const items = (raw.items || raw || []).map((item: any) => ({
    ...item,
    name: item.model || item.name,
  }));
  return {
    ...raw,
    items,
    total_pages: Math.ceil((raw.total || 0) / (raw.page_size || 20)),
  };
}
