'use client'

import { Card, CardBody } from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    UserGroupIcon,
    BanknotesIcon,
    ClockIcon,
    FaceSmileIcon,
} from '@heroicons/react/24/outline';

interface TouristOverviewData {
    total_tourists: number;
    avg_cost: number;
    avg_stay: number;
    avg_satisfaction: number;
}

const CARDS = [
    { key: 'totalTourists', field: 'total_tourists', icon: UserGroupIcon, color: '#10b981' },
    { key: 'avgCost', field: 'avg_cost', icon: BanknotesIcon, color: '#0ea5e9' },
    { key: 'avgStay', field: 'avg_stay', icon: ClockIcon, color: '#f59e0b' },
    { key: 'avgSatisfaction', field: 'avg_satisfaction', icon: FaceSmileIcon, color: '#8b5cf6' },
];

export function TouristOverviewCards({ data }: { data: TouristOverviewData }) {
    const t = useTranslations('Admin.dashboard.tourist');

    return (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {CARDS.map((card) => {
                const Icon = card.icon;
                const value = data[card.field as keyof TouristOverviewData] ?? 0;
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
