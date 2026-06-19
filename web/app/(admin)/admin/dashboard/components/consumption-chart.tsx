'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import { VictoryChart, VictoryBar, VictoryAxis, VictoryTooltip } from 'victory';

interface ConsumptionData {
    category: string;
    mentions: number;
}

const COLORS = ['#10b981', '#0ea5e9', '#f59e0b', '#8b5cf6', '#ef4444'];

export function ConsumptionChart({ data }: { data: ConsumptionData[] }) {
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

    const chartData = data.map((d) => ({
        x: d.category,
        y: d.mentions,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('consumption')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <VictoryChart
                    standalone={true}
                    height={250}
                    domainPadding={30}
                    padding={{ top: 20, bottom: 60, left: 50, right: 20 }}
                >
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
                    <VictoryBar
                        data={chartData}
                        style={{
                            data: {
                                // eslint-disable-next-line @typescript-eslint/no-explicit-any
                                fill: ({ index }: any) => COLORS[(index || 0) % COLORS.length],
                                rx: 4,
                            },
                        }}
                        labels={({ datum }) => `${datum.y}`}
                        labelComponent={<VictoryTooltip style={{ fontSize: 11, fill: '#fff' }} flyoutStyle={{ fill: '#1e293b', stroke: '#334155' }} />}
                    />
                </VictoryChart>
            </CardBody>
        </Card>
    );
}
