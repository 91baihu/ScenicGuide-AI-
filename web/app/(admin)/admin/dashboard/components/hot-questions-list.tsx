'use client'

import { Card, CardBody, CardHeader } from '@heroui/react';
import { useTranslations } from 'next-intl';

interface QuestionData {
    question: string;
    count: number;
}

export function HotQuestionsList({ data }: { data: QuestionData[] }) {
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

    return (
        <Card className="scenic-card border border-white/5">
            <CardHeader className="px-6 pt-4 pb-0">
                <h3 className="text-base font-semibold text-white">{t('hotQuestions')}</h3>
            </CardHeader>
            <CardBody className="p-4">
                <div className="space-y-2 max-h-[280px] overflow-y-auto no-scrollbar">
                    {data.map((q, i) => (
                        <div
                            key={i}
                            className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.03] hover:bg-white/[0.06] transition-colors"
                        >
                            <span
                                className="shrink-0 w-6 h-6 flex items-center justify-center rounded-full text-xs font-bold"
                                style={{
                                    background: i < 3 ? '#10b981' : 'rgba(148,163,184,0.15)',
                                    color: i < 3 ? '#fff' : '#94a3b8',
                                }}
                            >
                                {i + 1}
                            </span>
                            <span className="flex-1 text-sm text-gray-300 truncate">{q.question}</span>
                            <span className="shrink-0 text-xs text-gray-500">{q.count}次</span>
                        </div>
                    ))}
                </div>
            </CardBody>
        </Card>
    );
}
