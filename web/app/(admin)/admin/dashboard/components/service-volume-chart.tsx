'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    VictoryChart,
    VictoryLine,
    VictoryArea,
    VictoryAxis,
    VictoryTheme,
    VictoryTooltip,
    VictoryVoronoiContainer,
} from 'victory';

interface VolumeData {
    date: string;
    conversations: number;
    messages: number;
}

export function ServiceVolumeChart({ data }: { data: VolumeData[] }) {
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
        x: d.date.slice(5), // MM-DD
        y: d.messages,
    }));

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('serviceVolume')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <VictoryChart
                    standalone={true}
                    height={250}
                    containerComponent={<VictoryVoronoiContainer />}
                    padding={{ top: 20, bottom: 50, left: 50, right: 20 }}
                >
                    <VictoryAxis
                        style={{
                            tickLabels: { fill: '#94a3b8', fontSize: 10, angle: -45 },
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
                        style={{
                            data: {
                                fill: 'url(#volumeGradient)',
                                stroke: '#10b981',
                                strokeWidth: 2,
                            },
                        }}
                        interpolation="monotoneX"
                        labels={({ datum }) => `${datum.x}: ${datum.y}`}
                        labelComponent={<VictoryTooltip style={{ fontSize: 11, fill: '#fff' }} flyoutStyle={{ fill: '#1e293b', stroke: '#334155' }} />}
                    />
                    <defs>
                        <linearGradient id="volumeGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#10b981" stopOpacity={0.3} />
                            <stop offset="100%" stopColor="#10b981" stopOpacity={0.02} />
                        </linearGradient>
                    </defs>
                </VictoryChart>
            </CardBody>
        </Card>
    );
}
