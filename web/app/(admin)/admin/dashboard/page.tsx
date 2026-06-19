'use client'

import { useEffect, useState } from 'react';
import { Spinner } from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    api_analytics_overview,
    api_analytics_service_volume,
    api_analytics_tourist_concerns,
    api_analytics_hot_questions,
    api_analytics_route_preferences,
    api_analytics_consumption,
    api_analytics_satisfaction,
    api_analytics_peak_hours,
} from '@/lib/api/server';
import { OverviewCards } from './components/overview-cards';
import { ServiceVolumeChart } from './components/service-volume-chart';
import { TouristConcernsChart } from './components/tourist-concerns-chart';
import { HotQuestionsList } from './components/hot-questions-list';
import { RoutePreferencesChart } from './components/route-preferences-chart';
import { ConsumptionChart } from './components/consumption-chart';
import { SatisfactionGauge } from './components/satisfaction-gauge';
import { PeakHoursChart } from './components/peak-hours-chart';

export default function DashboardPage() {
    const t = useTranslations('Admin.dashboard');
    const [loading, setLoading] = useState(true);
    const [overview, setOverview] = useState<any>({});
    const [volume, setVolume] = useState<any[]>([]);
    const [concerns, setConcerns] = useState<any[]>([]);
    const [questions, setQuestions] = useState<any[]>([]);
    const [routes, setRoutes] = useState<any[]>([]);
    const [consumption, setConsumption] = useState<any[]>([]);
    const [satisfaction, setSatisfaction] = useState<any>({});
    const [peakHours, setPeakHours] = useState<any[]>([]);

    useEffect(() => {
        const fetchAll = async () => {
            try {
                const [ov, vol, con, q, r, c, s, ph] = await Promise.all([
                    api_analytics_overview(),
                    api_analytics_service_volume(30),
                    api_analytics_tourist_concerns(),
                    api_analytics_hot_questions(10),
                    api_analytics_route_preferences(),
                    api_analytics_consumption(),
                    api_analytics_satisfaction(),
                    api_analytics_peak_hours(),
                ]);
                setOverview(ov);
                setVolume(vol);
                setConcerns(con);
                setQuestions(q);
                setRoutes(r);
                setConsumption(c);
                setSatisfaction(s);
                setPeakHours(ph);
            } finally {
                setLoading(false);
            }
        };
        fetchAll();
    }, []);

    if (loading) {
        return (
            <div className="flex items-center justify-center h-[60vh]">
                <Spinner size="lg" color="primary" />
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <h1 className="text-2xl font-bold text-white">{t('title')}</h1>

            {/* KPI Cards */}
            <OverviewCards data={overview} />

            {/* Charts Row 1 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <ServiceVolumeChart data={volume} />
                <TouristConcernsChart data={concerns} />
            </div>

            {/* Charts Row 2 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <HotQuestionsList data={questions} />
                <SatisfactionGauge data={satisfaction} />
            </div>

            {/* Charts Row 3 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <RoutePreferencesChart data={routes} />
                <ConsumptionChart data={consumption} />
            </div>

            {/* Full width */}
            <PeakHoursChart data={peakHours} />
        </div>
    );
}
