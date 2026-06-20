'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import { VictoryChart, VictoryArea, VictoryAxis, VictoryTooltip, VictoryVoronoiContainer } from 'victory';

interface MonthlyData {
    month: string;
    count: number;
}

export function TouristMonthlyChart({ data }: { data: MonthlyData[] }) {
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
        x: d.month.slice(5),
        y: d.count,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('monthlyTrend')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <VictoryChart
                    height={250}
                    domainPadding={20}
                    padding={{ top: 20, bottom: 50, left: 55, right: 20 }}
                    containerComponent={
                        <VictoryVoronoiContainer
                            labels={({ datum }) => `${datum.x}: ${datum.y}`}
                            labelComponent={
                                <VictoryTooltip
                                    style={{ fontSize: 11, fill: '#fff' }}
                                    flyoutStyle={{ fill: '#1e293b', stroke: '#334155' }}
                                />
                            }
                        />
                    }
                >
                    <defs>
                        <linearGradient id="touristGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#10b981" stopOpacity={0.4} />
                            <stop offset="100%" stopColor="#10b981" stopOpacity={0.02} />
                        </linearGradient>
                    </defs>
                    <VictoryAxis
                        style={{
                            tickLabels: { fill: '#94a3b8', fontSize: 10 },
                            grid: { stroke: 'rgba(148,163,184,0.08)' },
                            axis: { stroke: 'rgba(148,163,184,0.2)' },
                        }}
                    />
                    <VictoryAxis
                        dependentAxis
                        style={{
                            tickLabels: { fill: '#94a3b8', fontSize: 10 },
                            grid: { stroke: 'rgba(148,163,184,0.08)' },
                            axis: { stroke: 'rgba(148,163,184,0.2)' },
                        }}
                    />
                    <VictoryArea
                        data={chartData}
                        interpolation="monotoneX"
                        style={{
                            data: {
                                fill: 'url(#touristGradient)',
                                stroke: '#10b981',
                                strokeWidth: 2,
                            },
                        }}
                    />
                </VictoryChart>
            </CardBody>
        </Card>
    );
}
