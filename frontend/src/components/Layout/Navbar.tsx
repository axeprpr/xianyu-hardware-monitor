'use client';

import { MagnifyingGlassIcon, Bars3Icon } from '@heroicons/react/24/outline';
import SearchBar from '@/components/SearchBar';

export default function Navbar() {
  return (
    <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center border-b border-gray-800 bg-gray-950/80 backdrop-blur-md px-4 md:px-6">
      {/* Mobile menu button */}
      <button
        className="mr-3 rounded-lg p-2 text-gray-400 hover:bg-gray-800 hover:text-gray-200 md:hidden"
        aria-label="Toggle sidebar"
      >
        <Bars3Icon className="h-5 w-5" />
      </button>

      {/* Logo - visible on mobile */}
      <div className="flex items-center gap-2 md:hidden">
        <span className="text-lg font-bold text-blue-400">闲鱼监控</span>
      </div>

      {/* Search bar */}
      <div className="ml-auto flex items-center gap-4">
        <div className="hidden w-80 sm:block lg:w-96">
          <SearchBar />
        </div>
        <button className="rounded-lg p-2 text-gray-400 hover:bg-gray-800 hover:text-gray-200 sm:hidden">
          <MagnifyingGlassIcon className="h-5 w-5" />
        </button>
      </div>
    </header>
  );
}
