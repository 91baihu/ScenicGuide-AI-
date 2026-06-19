'use client'

import { Card, CardBody } from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    ChatBubbleLeftRightIcon,
    ChatBubbleOvalLeftEllipsisIcon,
    ChartBarIcon,
    CalendarDaysIcon,
} from '@heroicons/react/24/outline';

interface OverviewData {
    total_conversations: number;
    total_messages: number;
    avg_messages_per_conversation: number;
    today_conversations: number;
}

const CARDS = [
    { key: 'totalConversations', field: 'total_conversations', icon: ChatBubbleLeftRightIcon, color: '#10b981' },
    { key: 'totalMessages', field: 'total_messages', icon: ChatBubbleOvalLeftEllipsisIcon, color: '#0ea5e9' },
    { key: 'avgMessages', field: 'avg_messages_per_conversation', icon: ChartBarIcon, color: '#f59e0b' },
    { key: 'todayConversations', field: 'today_conversations', icon: CalendarDaysIcon, color: '#8b5cf6' },
];

export function OverviewCards({ data }: { data: OverviewData }) {
    const t = useTranslations('Admin.dashboard.overview');

    return (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {CARDS.map((card) => {
                const Icon = card.icon;
                const value = data[card.field as keyof OverviewData] ?? 0;
                return (
                    <Card key={card.key} className="scenic-card border border-white/5">
                        <CardBody className="p-5">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-sm text-gray-400">{t(card.key as any)}</p>
                                    <p className="text-3xl font-bold text-white mt-1">
                                        {typeof value === 'number' ? (Number.isInteger(value) ? value : value.toFixed(1)) : value}
                                    </p>
                                </div>
                                <div
                                    className="p-3 rounded-full"
                                    style={{ background: `${card.color}20` }}
                                >
                                    <Icon className="size-6" style={{ color: card.color }} />
                                </div>
                            </div>
                        </CardBody>
                    </Card>
                );
            })}
        </div>
    );
}
