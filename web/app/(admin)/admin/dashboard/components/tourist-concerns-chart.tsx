'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import { VictoryPie, VictoryLabel } from 'victory';

interface ConcernData {
    category: string;
    count: number;
    percentage: number;
}

const COLORS = ['#10b981', '#0ea5e9', '#f59e0b', '#8b5cf6', '#ef4444', '#06b6d4', '#ec4899', '#14b8a6', '#f97316', '#6366f1'];

export function TouristConcernsChart({ data }: { data: ConcernData[] }) {
    const t = useTranslations('Admin.dashboard');

    if (!data || data.length === 0) {
        return (
            <Card className="scenic-card border border-white/5">
                <CardBody className="p-6 flex items-center justify-center h-64">
                    <p className="text-gray-500">{t('noData')}</p>
                </CardBody>
            </Card>
        );
    }

    const chartData = data.slice(0, 8).map((d) => ({
        x: d.category,
        y: d.count,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('touristConcerns')}</h3>
            </CardHeader>
            <CardBody className="p-4 flex flex-col items-center">
                <VictoryPie
                    standalone={true}
                    data={chartData}
                    height={250}
                    width={350}
                    colorScale={COLORS}
                    innerRadius={50}
                    padAngle={2}
                    style={{
                        labels: { fill: '#e2e8f0', fontSize: 10 },
                    }}
                    labelComponent={<VictoryLabel style={{ fontSize: 10 }} />}
                />
                {/* Legend */}
                <div className="flex flex-wrap gap-x-4 gap-y-1 justify-center mt-2">
                    {data.slice(0, 8).map((d, i) => (
                        <div key={d.category} className="flex items-center gap-1.5">
                            <div className="w-2.5 h-2.5 rounded-full" style={{ background: COLORS[i % COLORS.length] }} />
                            <span className="text-xs text-gray-400">{d.category}</span>
                        </div>
                    ))}
                </div>
            </CardBody>
        </Card>
    );
}
