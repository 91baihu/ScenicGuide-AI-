'use client'

import { useEffect, useState } from 'react';
import { Divider, Spinner } from '@heroui/react';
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
    api_tourist_overview,
    api_tourist_monthly_trend,
    api_tourist_attractions,
    api_tourist_consumption,
    api_tourist_age_distribution,
    api_tourist_satisfaction,
} from '@/lib/api/server';
import { OverviewCards } from './components/overview-cards';
import { ServiceVolumeChart } from './components/service-volume-chart';
import { TouristConcernsChart } from './components/tourist-concerns-chart';
import { HotQuestionsList } from './components/hot-questions-list';
import { RoutePreferencesChart } from './components/route-preferences-chart';
import { ConsumptionChart } from './components/consumption-chart';
import { SatisfactionGauge } from './components/satisfaction-gauge';
import { PeakHoursChart } from './components/peak-hours-chart';
import { TouristOverviewCards } from './components/tourist-overview-cards';
import { TouristMonthlyChart } from './components/tourist-monthly-chart';
import { TouristAttractionsChart } from './components/tourist-attractions-chart';
import { TouristConsumptionChart } from './components/tourist-consumption-chart';
import { TouristAgeChart } from './components/tourist-age-chart';
import { TouristSatisfactionChart } from './components/tourist-satisfaction-chart';

export default function DashboardPage() {
    const t = useTranslations('Admin.dashboard');
    const [loading, setLoading] = useState(true);

    // 对话分析数据
    const [overview, setOverview] = useState<any>({});
    const [volume, setVolume] = useState<any[]>([]);
    const [concerns, setConcerns] = useState<any[]>([]);
    const [questions, setQuestions] = useState<any[]>([]);
    const [routes, setRoutes] = useState<any[]>([]);
    const [consumption, setConsumption] = useState<any[]>([]);
    const [satisfaction, setSatisfaction] = useState<any>({});
    const [peakHours, setPeakHours] = useState<any[]>([]);

    // 游客行为数据
    const [touristOverview, setTouristOverview] = useState<any>({});
    const [touristMonthly, setTouristMonthly] = useState<any[]>([]);
    const [touristAttractions, setTouristAttractions] = useState<any[]>([]);
    const [touristConsumption, setTouristConsumption] = useState<any[]>([]);
    const [touristAge, setTouristAge] = useState<any[]>([]);
    const [touristSatisfaction, setTouristSatisfaction] = useState<any[]>([]);

    useEffect(() => {
        const fetchAll = async () => {
            try {
                const results = await Promise.allSettled([
                    api_analytics_overview(),          // 0
                    api_analytics_service_volume(30),  // 1
                    api_analytics_tourist_concerns(),  // 2
                    api_analytics_hot_questions(10),   // 3
                    api_analytics_route_preferences(), // 4
                    api_analytics_consumption(),       // 5
                    api_analytics_satisfaction(),      // 6
                    api_analytics_peak_hours(),        // 7
                    api_tourist_overview(),            // 8
                    api_tourist_monthly_trend(),       // 9
                    api_tourist_attractions(),         // 10
                    api_tourist_consumption(),         // 11
                    api_tourist_age_distribution(),    // 12
                    api_tourist_satisfaction(),        // 13
                ]);

                const val = (r: PromiseSettledResult<any>, fallback: any) =>
                    r.status === 'fulfilled' ? r.value : fallback;

                setOverview(val(results[0], {}));
                setVolume(val(results[1], []));
                setConcerns(val(results[2], []));
                setQuestions(val(results[3], []));
                setRoutes(val(results[4], []));
                setConsumption(val(results[5], []));
                setSatisfaction(val(results[6], {}));
                setPeakHours(val(results[7], []));
                setTouristOverview(val(results[8], {}));
                setTouristMonthly(val(results[9], []));
                setTouristAttractions(val(results[10], []));
                setTouristConsumption(val(results[11], []));
                setTouristAge(val(results[12], []));
                setTouristSatisfaction(val(results[13], []));

                // 记录失败的请求以便排查
                const failed = results
                    .map((r, i) => r.status === 'rejected' ? i : -1)
                    .filter(i => i >= 0);
                if (failed.length > 0) {
                    console.error('[Dashboard] 部分数据加载失败，索引:', failed);
                }
            } catch (err) {
                console.error('[Dashboard] 数据加载异常:', err);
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

            {/* ==================== 游客行为分析 ==================== */}
            <Divider className="my-8 bg-white/10" />
            <h2 className="text-xl font-bold text-white">{t('tourist.title')}</h2>

            {/* 游客 KPI */}
            <TouristOverviewCards data={touristOverview} />

            {/* 月度趋势 + 景点热度 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <TouristMonthlyChart data={touristMonthly} />
                <TouristAttractionsChart data={touristAttractions} />
            </div>

            {/* 消费结构 + 年龄分布 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <TouristConsumptionChart data={touristConsumption} />
                <TouristAgeChart data={touristAge} />
            </div>

            {/* 满意度分布 */}
            <TouristSatisfactionChart data={touristSatisfaction} />
        </div>
    );
}
