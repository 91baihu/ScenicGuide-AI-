'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    VictoryChart,
    VictoryArea,
    VictoryAxis,
    VictoryTooltip,
} from 'victory';

interface PeakHourData {
    hour: string;
    count: number;
}

export function PeakHoursChart({ data }: { data: PeakHourData[] }) {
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

    // 填充 24 小时数据
    const hourMap = new Map(data.map((d) => [d.hour, d.count]));
    const fullData = Array.from({ length: 24 }, (_, i) => {
        const h = String(i).padStart(2, '0');
        return { x: `${h}:00`, y: hourMap.get(h) || 0 };
    });

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('peakHours')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <VictoryChart
                    standalone={true}
                    height={250}
                    padding={{ top: 20, bottom: 50, left: 50, right: 20 }}
                >
                    <VictoryAxis
                        style={{
                            tickLabels: { fill: '#94a3b8', fontSize: 9 },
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
                        data={fullData}
                        style={{
                            data: {
                                fill: 'url(#peakGradient)',
                                stroke: '#f59e0b',
                                strokeWidth: 2,
                            },
                        }}
                        interpolation="monotoneX"
                        labels={({ datum }) => datum.y > 0 ? `${datum.x}: ${datum.y}` : ''}
                        labelComponent={<VictoryTooltip style={{ fontSize: 11, fill: '#fff' }} flyoutStyle={{ fill: '#1e293b', stroke: '#334155' }} />}
                    />
                    <defs>
                        <linearGradient id="peakGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#f59e0b" stopOpacity={0.3} />
                            <stop offset="100%" stopColor="#f59e0b" stopOpacity={0.02} />
                        </linearGradient>
                    </defs>
                </VictoryChart>
            </CardBody>
        </Card>
    );
}
