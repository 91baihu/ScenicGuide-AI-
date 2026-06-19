'use client'

import { usePathname, useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { Button, Tooltip } from '@heroui/react';
import {
    ChartBarIcon,
    BookOpenIcon,
    UserCircleIcon,
    ArrowLeftIcon,
    Bars3Icon,
    XMarkIcon,
} from '@heroicons/react/24/outline';
import clsx from 'clsx';
import { useAdminSidebarStore } from '@/lib/store/admin';

const NAV_ITEMS = [
    { key: 'dashboard', href: '/admin/dashboard', icon: ChartBarIcon, labelKey: 'sidebar.dashboard' },
    { key: 'knowledge', href: '/admin/knowledge', icon: BookOpenIcon, labelKey: 'sidebar.knowledge' },
    { key: 'digital-human', href: '/admin/digital-human', icon: UserCircleIcon, labelKey: 'sidebar.digitalHuman' },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
    const t = useTranslations('Admin');
    const router = useRouter();
    const pathname = usePathname();
    const { collapsed, toggleCollapsed } = useAdminSidebarStore();

    return (
        <div className="scenic-bg min-h-screen flex">
            {/* Sidebar */}
            <aside
                className={clsx(
                    'fixed left-0 top-0 h-full z-40 transition-all duration-300 flex flex-col',
                    'bg-gradient-to-b from-[#0f172a] to-[#020617] border-r border-white/5',
                    collapsed ? 'w-16' : 'w-60'
                )}
            >
                {/* Logo area */}
                <div className="h-16 flex items-center justify-between px-3 border-b border-white/5">
                    {!collapsed && (
                        <span className="text-lg font-bold bg-gradient-to-r from-emerald-400 to-sky-400 bg-clip-text text-transparent">
                            {t('title')}
                        </span>
                    )}
                    <Button
                        isIconOnly
                        size="sm"
                        variant="light"
                        onPress={toggleCollapsed}
                        className="text-gray-400 hover:text-white"
                    >
                        {collapsed ? <Bars3Icon className="size-5" /> : <XMarkIcon className="size-5" />}
                    </Button>
                </div>

                {/* Nav items */}
                <nav className="flex-1 py-4 space-y-1 px-2">
                    {NAV_ITEMS.map((item) => {
                        const isActive = pathname.startsWith(item.href);
                        const Icon = item.icon;
                        return (
                            <Tooltip
                                key={item.key}
                                content={t(item.labelKey as any)}
                                placement="right"
                                isDisabled={!collapsed}
                            >
                                <button
                                    onClick={() => router.push(item.href)}
                                    className={clsx(
                                        'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200',
                                        'hover:bg-white/5',
                                        isActive
                                            ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                                            : 'text-gray-400 hover:text-white'
                                    )}
                                >
                                    <Icon className="size-5 shrink-0" />
                                    {!collapsed && (
                                        <span className="text-sm font-medium">{t(item.labelKey as any)}</span>
                                    )}
                                </button>
                            </Tooltip>
                        );
                    })}
                </nav>

                {/* Back button */}
                <div className="p-3 border-t border-white/5">
                    <Tooltip content={t('backToSentio')} placement="right" isDisabled={!collapsed}>
                        <button
                            onClick={() => router.push('/sentio')}
                            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white hover:bg-white/5 transition-all"
                        >
                            <ArrowLeftIcon className="size-5 shrink-0" />
                            {!collapsed && <span className="text-sm">{t('backToSentio')}</span>}
                        </button>
                    </Tooltip>
                </div>
            </aside>

            {/* Main content */}
            <main
                className={clsx(
                    'flex-1 transition-all duration-300',
                    collapsed ? 'ml-16' : 'ml-60'
                )}
            >
                <div className="p-6">
                    {children}
                </div>
            </main>
        </div>
    );
}
