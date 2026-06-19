'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';

interface SatisfactionData {
    avg_engagement_score: number;
    completion_rate: number;
    return_rate: number;
}

function GaugeMeter({ value, max, label, color }: { value: number; max: number; label: string; color: string }) {
    const pct = Math.min((value / max) * 100, 100);
    return (
        <div className="flex flex-col items-center gap-2">
            <div className="relative w-24 h-24">
                <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
                    <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(148,163,184,0.1)" strokeWidth="10" />
                    <circle
                        cx="50" cy="50" r="40"
                        fill="none"
                        stroke={color}
                        strokeWidth="10"
                        strokeLinecap="round"
                        strokeDasharray={`${pct * 2.51} 251`}
                    />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-lg font-bold text-white">
                        {max <= 1 ? `${(value * 100).toFixed(0)}%` : value.toFixed(1)}
                    </span>
                </div>
            </div>
            <span className="text-xs text-gray-400 text-center">{label}</span>
        </div>
    );
}

export function SatisfactionGauge({ data }: { data: SatisfactionData }) {
    const t = useTranslations('Admin.dashboard');

    if (!data || (!data.avg_engagement_score && !data.completion_rate && !data.return_rate)) {
        return (
            <Card className="scenic-card border border-white/5">
                <CardBody className="p-6 flex items-center justify-center h-64">
                    <p className="text-gray-500">{t('noData')}</p>
                </CardBody>
            </Card>
        );
    }

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('satisfaction')}</h3>
            </CardHeader>
            <CardBody className="p-6">
                <div className="flex justify-around items-center">
                    <GaugeMeter
                        value={data.avg_engagement_score}
                        max={10}
                        label="参与度评分"
                        color="#10b981"
                    />
                    <GaugeMeter
                        value={data.completion_rate}
                        max={1}
                        label="完成率"
                        color="#0ea5e9"
                    />
                    <GaugeMeter
                        value={data.return_rate}
                        max={1}
                        label="回访率"
                        color="#f59e0b"
                    />
                </div>
            </CardBody>
        </Card>
    );
}
