import { formatPrice, getConditionLabel, getConditionColor, timeAgo } from '@/lib/utils';
import type { Listing } from '@/lib/api';

interface ListingCardProps {
  listing: Listing;
}

export default function ListingCard({ listing }: ListingCardProps) {
  const conditionLabel = getConditionLabel(listing.condition);
  const conditionColor = getConditionColor(listing.condition);

  return (
    <div className="rounded-xl border border-gray-800 bg-gray-900 p-4 transition-colors hover:border-gray-700">
      {/* Title */}
      <h4 className="mb-2 line-clamp-2 text-sm font-medium text-gray-200">
        {listing.url ? (
          <a
            href={listing.url}
            target="_blank"
            rel="noopener noreferrer"
            className="transition-colors hover:text-blue-400"
          >
            {listing.title}
          </a>
        ) : (
          listing.title
        )}
      </h4>

      {/* Price */}
      <div className="mb-3">
        <span className="text-2xl font-bold text-gray-100">
          {formatPrice(listing.price)}
        </span>
      </div>

      {/* Condition badge + meta */}
      <div className="flex flex-wrap items-center gap-2">
        <span
          className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${conditionColor}`}
        >
          {conditionLabel}
        </span>

        {listing.location && (
          <span className="text-xs text-gray-500">{listing.location}</span>
        )}
      </div>

      {/* Footer: seller + time */}
      <div className="mt-3 flex items-center justify-between border-t border-gray-800 pt-3">
        {listing.seller_name && (
          <span className="text-xs text-gray-500">{listing.seller_name}</span>
        )}
        <span className="text-xs text-gray-600">
          {timeAgo(listing.created_at)}
        </span>
      </div>
    </div>
  );
}
