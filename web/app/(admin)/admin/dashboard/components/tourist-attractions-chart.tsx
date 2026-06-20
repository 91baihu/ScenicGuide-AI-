'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import { VictoryChart, VictoryBar, VictoryAxis, VictoryTooltip } from 'victory';

interface AttractionData {
    attraction: string;
    count: number;
}

export function TouristAttractionsChart({ data }: { data: AttractionData[] }) {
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
        x: d.attraction.length > 6 ? d.attraction.slice(0, 6) + '…' : d.attraction,
        y: d.count,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('attractionPopularity')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <VictoryChart
                    height={250}
                    domainPadding={20}
                    padding={{ top: 20, bottom: 60, left: 50, right: 20 }}
                >
                    <VictoryAxis
                        style={{
                            tickLabels: { fill: '#94a3b8', fontSize: 9, angle: -30 },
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
                                fill: '#0ea5e9',
                                rx: 4,
                            },
                        }}
                        labels={({ datum }) => `${datum.y}`}
                        labelComponent={
                            <VictoryTooltip
                                style={{ fontSize: 11, fill: '#fff' }}
                                flyoutStyle={{ fill: '#1e293b', stroke: '#334155' }}
                            />
                        }
                    />
                </VictoryChart>
            </CardBody>
        </Card>
    );
}
