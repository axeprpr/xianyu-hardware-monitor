'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { getCategoryIcon, getCategoryName } from '@/lib/utils';

const navItems = [
  { name: '首页', slug: '', path: '/' },
  { name: 'CPU 处理器', slug: 'cpu', path: '/cpu' },
  { name: 'GPU 显卡', slug: 'gpu', path: '/gpu' },
  { name: '主板', slug: 'motherboard', path: '/motherboard' },
  { name: '内存', slug: 'ram', path: '/ram' },
  { name: '硬盘/SSD', slug: 'storage', path: '/storage' },
  { name: '笔记本电脑', slug: 'laptop', path: '/laptop' },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navContent = (
    <nav className="flex-1 overflow-y-auto px-3 py-4">
      <ul className="space-y-1">
        {navItems.map((item) => {
          const icon = item.slug ? getCategoryIcon(item.slug) : '🏠';
          const isActive =
            item.slug === ''
              ? pathname === '/'
              : pathname.startsWith(`/${item.slug}`);

          return (
            <li key={item.path}>
              <Link
                href={item.path}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                    : 'text-gray-400 hover:bg-gray-800/50 hover:text-gray-200 border border-transparent'
                }`}
              >
                <span className="text-lg">{icon}</span>
                <span>{item.name}</span>
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );

  return (
    <>
      {/* Mobile toggle button */}
      <button
        type="button"
        onClick={() => setMobileOpen(!mobileOpen)}
        className="fixed left-4 top-4 z-50 flex h-10 w-10 items-center justify-center rounded-lg border border-gray-700 bg-gray-900 text-gray-300 shadow-lg md:hidden"
        aria-label="Toggle sidebar"
      >
        {mobileOpen ? (
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        ) : (
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" />
          </svg>
        )}
      </button>

      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/60 md:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Mobile sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-60 transform border-r border-gray-800 bg-gray-900 transition-transform duration-200 ease-in-out md:hidden ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Logo */}
        <div className="flex h-16 items-center gap-2 border-b border-gray-800 px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-500/20 text-blue-400 text-lg">
            🔲
          </div>
          <div>
            <h1 className="text-sm font-bold text-gray-100">闲鱼硬件监控</h1>
            <p className="text-xs text-gray-500">Hardware Monitor</p>
          </div>
        </div>
        {navContent}
        <div className="border-t border-gray-800 p-4">
          <p className="text-center text-xs text-gray-600">数据仅供参考</p>
        </div>
      </aside>

      {/* Desktop sidebar */}
      <aside className="hidden w-60 shrink-0 border-r border-gray-800 bg-gray-900 md:flex md:flex-col">
        {/* Logo */}
        <div className="flex h-16 items-center gap-2 border-b border-gray-800 px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-500/20 text-blue-400 text-lg">
            🔲
          </div>
          <div>
            <h1 className="text-sm font-bold text-gray-100">闲鱼硬件监控</h1>
            <p className="text-xs text-gray-500">Hardware Monitor</p>
          </div>
        </div>
        {navContent}
        <div className="border-t border-gray-800 p-4">
          <p className="text-center text-xs text-gray-600">数据仅供参考</p>
        </div>
      </aside>
    </>
  );
}
