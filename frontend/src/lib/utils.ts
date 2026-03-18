/**
 * Format price from cents (分) to yuan (元) with ¥ symbol.
 */
export function formatPrice(cents: number): string {
  const yuan = cents / 100;
  return `¥${yuan.toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
}

/**
 * Format price change percentage with sign and color class.
 */
export function formatPriceChange(percent: number | null): {
  text: string;
  className: string;
} {
  if (percent === null || percent === undefined) {
    return { text: '--', className: 'text-gray-500' };
  }

  const sign = percent > 0 ? '+' : '';
  const text = `${sign}${percent.toFixed(1)}%`;

  if (percent < 0) {
    // Price drop - good for buyers, show green
    return { text, className: 'text-emerald-400' };
  } else if (percent > 0) {
    // Price increase - bad for buyers, show red
    return { text, className: 'text-rose-400' };
  }
  return { text: '0.0%', className: 'text-gray-400' };
}

/**
 * Format ISO date string to a readable Chinese date.
 */
export function formatDate(iso: string): string {
  const date = new Date(iso);
  const month = date.getMonth() + 1;
  const day = date.getDate();
  const hours = date.getHours().toString().padStart(2, '0');
  const minutes = date.getMinutes().toString().padStart(2, '0');
  return `${month}月${day}日 ${hours}:${minutes}`;
}

/**
 * Format a short date (no time) for charts.
 */
export function formatShortDate(iso: string): string {
  const date = new Date(iso);
  const month = date.getMonth() + 1;
  const day = date.getDate();
  return `${month}/${day}`;
}

/**
 * Format number with K/M abbreviations.
 */
export function formatNumber(n: number): string {
  if (n >= 1_000_000) {
    return `${(n / 1_000_000).toFixed(1)}M`;
  }
  if (n >= 1_000) {
    return `${(n / 1_000).toFixed(1)}k`;
  }
  return n.toString();
}

/**
 * Get category icon (emoji) by slug.
 */
export function getCategoryIcon(slug: string): string {
  const icons: Record<string, string> = {
    cpu: '🔲',
    gpu: '🎮',
    motherboard: '🖥️',
    ram: '💾',
    storage: '💿',
    laptop: '💻',
  };
  return icons[slug] || '📦';
}

/**
 * Get Chinese label for item condition.
 */
export function getConditionLabel(condition: string): string {
  const labels: Record<string, string> = {
    new: '全新',
    like_new: '几乎全新',
    good: '成色较好',
    fair: '有使用痕迹',
    poor: '成色较差',
    for_parts: '故障/配件',
    unknown: '未标注',
  };
  return labels[condition] || condition;
}

/**
 * Get condition badge color class.
 */
export function getConditionColor(condition: string): string {
  const colors: Record<string, string> = {
    new: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    like_new: 'bg-green-500/20 text-green-400 border-green-500/30',
    good: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    fair: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
    poor: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
    for_parts: 'bg-red-500/20 text-red-400 border-red-500/30',
    unknown: 'bg-gray-500/20 text-gray-400 border-gray-500/30',
  };
  return colors[condition] || colors.unknown;
}

/**
 * Compute relative time string in Chinese.
 */
export function timeAgo(iso: string): string {
  const now = Date.now();
  const then = new Date(iso).getTime();
  const diff = now - then;

  const minutes = Math.floor(diff / 60_000);
  if (minutes < 1) return '刚刚';
  if (minutes < 60) return `${minutes}分钟前`;

  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}小时前`;

  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}天前`;

  const months = Math.floor(days / 30);
  return `${months}个月前`;
}

/**
 * Category slug to Chinese name.
 */
export function getCategoryName(slug: string): string {
  const names: Record<string, string> = {
    cpu: 'CPU 处理器',
    gpu: 'GPU 显卡',
    motherboard: '主板',
    ram: '内存',
    storage: '硬盘/SSD',
    laptop: '笔记本电脑',
  };
  return names[slug] || slug;
}
