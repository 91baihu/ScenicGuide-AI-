'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import { VictoryPie, VictoryLabel } from 'victory';

interface SatisfactionData {
    score: number;
    count: number;
    percentage: number;
}

const COLORS = ['#ef4444', '#f97316', '#f59e0b', '#10b981', '#0ea5e9'];

const SCORE_LABELS: Record<number, string> = {
    1: '1⭐ 非常不满意',
    2: '2⭐ 不满意',
    3: '3⭐ 一般',
    4: '4⭐ 满意',
    5: '5⭐ 非常满意',
};

export function TouristSatisfactionChart({ data }: { data: SatisfactionData[] }) {
    const t = useTranslations('Admin.dashboard.tourist');

    if (!data || data.length === 0) {
        return (
            <Card className="scenic-card border border-white/5">
                <CardBody className="p-6 flex items-center justify-center h-64">
                    <p className="text-gray-500">{t('noData')}</p>
                </CardBody>
            </Card>
        );
    }

    const chartData = data.map((d) => ({
        x: `${d.score}⭐ (${d.percentage}%)`,
        y: d.count,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('satisfactionDistribution')}</h3>
            </CardHeader>
            <CardBody className="p-4 flex flex-col items-center">
                <VictoryPie
                    data={chartData}
                    innerRadius={50}
                    height={250}
                    width={350}
                    colorScale={COLORS}
                    style={{
                        labels: { fontSize: 9, fill: '#e2e8f0' },
                    }}
                    labelComponent={
                        <VictoryLabel style={{ fontSize: 9, fill: '#e2e8f0' }} />
                    }
                />
                <div className="flex flex-wrap justify-center gap-3 mt-2 px-4">
                    {data.map((d, i) => (
                        <div key={d.score} className="flex items-center gap-1.5">
                            <span
                                className="w-2.5 h-2.5 rounded-full inline-block"
                                style={{ background: COLORS[i % COLORS.length] }}
                            />
                            <span className="text-xs text-gray-400">
                                {SCORE_LABELS[d.score] || `${d.score}分`} · {d.count.toLocaleString()}
                            </span>
                        </div>
                    ))}
                </div>
            </CardBody>
        </Card>
    );
}
