'use client'

import { useEffect, useState, useCallback } from 'react';
import {
    Card, CardBody, Button, Input, Textarea, Select, SelectItem, Slider, Spinner, addToast,
} from '@heroui/react';
import { useTranslations } from 'next-intl';
import { api_dh_get_config, api_dh_save_config, api_tts_get_list, api_tts_get_voice } from '@/lib/api/server';
import { SENTIO_CHARACTER_FREE_MODELS } from '@/lib/constants';

interface DHConfig {
    appearance: {
        model: string;
        scale: number;
        position_x: number;
        position_y: number;
        lip_factor: number;
    };
    voice: {
        engine: string;
        speed: number;
        pitch: number;
        volume: number;
        voice_name: string;
    };
    clothing: {
        style: string;
        color_primary: string;
        color_secondary: string;
    };
    personality: {
        name: string;
        greeting: string;
        system_prompt_suffix: string;
    };
}

const DEFAULT_CONFIG: DHConfig = {
    appearance: { model: 'HaruGreeter', scale: 1.0, position_x: 0, position_y: 0, lip_factor: 5.0 },
    voice: { engine: 'default', speed: 1.0, pitch: 1.0, volume: 1.0, voice_name: '' },
    clothing: { style: 'default', color_primary: '#10b981', color_secondary: '#0ea5e9' },
    personality: { name: '景小游', greeting: '你好！我是景小游，很高兴为你服务！', system_prompt_suffix: '' },
};

const CLOTHING_STYLES = [
    { key: 'default', label: '默认' },
    { key: 'formal', label: '正式' },
    { key: 'casual', label: '休闲' },
    { key: 'traditional', label: '传统' },
];

export default function DigitalHumanPage() {
    const t = useTranslations('Admin.digitalHuman');
    const [config, setConfig] = useState<DHConfig>(DEFAULT_CONFIG);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [voices, setVoices] = useState<any[]>([]);
    const [engines, setEngines] = useState<any[]>([]);

    useEffect(() => {
        const load = async () => {
            try {
                const [cfg, engineList] = await Promise.all([
                    api_dh_get_config(),
                    api_tts_get_list(),
                ]);
                if (cfg && cfg.appearance) setConfig(cfg as unknown as DHConfig);
                setEngines(engineList || []);
            } finally {
                setLoading(false);
            }
        };
        load();
    }, []);

    useEffect(() => {
        if (config.voice.engine && config.voice.engine !== 'default') {
            api_tts_get_voice(config.voice.engine, {}).then(setVoices);
        }
    }, [config.voice.engine]);

    const updateAppearance = (key: keyof DHConfig['appearance'], value: any) => {
        setConfig((prev) => ({ ...prev, appearance: { ...prev.appearance, [key]: value } }));
    };
    const updateVoice = (key: keyof DHConfig['voice'], value: any) => {
        setConfig((prev) => ({ ...prev, voice: { ...prev.voice, [key]: value } }));
    };
    const updateClothing = (key: keyof DHConfig['clothing'], value: any) => {
        setConfig((prev) => ({ ...prev, clothing: { ...prev.clothing, [key]: value } }));
    };
    const updatePersonality = (key: keyof DHConfig['personality'], value: any) => {
        setConfig((prev) => ({ ...prev, personality: { ...prev.personality, [key]: value } }));
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            await api_dh_save_config(config as unknown as Record<string, unknown>);
            addToast({ title: t('saveSuccess'), color: 'success' });
        } catch {
            addToast({ title: 'Save failed', color: 'danger' });
        } finally {
            setSaving(false);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-[60vh]">
                <Spinner size="lg" color="primary" />
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-white">{t('title')}</h1>
                <Button color="primary" isLoading={saving} onPress={handleSave}>
                    {t('save')}
                </Button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Appearance */}
                <Card className="scenic-card border border-white/5">
                    <CardBody className="p-6 space-y-5">
                        <h3 className="text-base font-semibold text-white">{t('appearance.title')}</h3>
                        <Select
                            label={t('appearance.model')}
                            selectedKeys={[config.appearance.model]}
                            onSelectionChange={(keys) => updateAppearance('model', Array.from(keys)[0])}
                        >
                            {SENTIO_CHARACTER_FREE_MODELS.map((m) => (
                                <SelectItem key={m}>{m}</SelectItem>
                            ))}
                        </Select>
                        <Slider
                            label={t('appearance.scale')}
                            minValue={0.5} maxValue={2} step={0.1}
                            value={config.appearance.scale}
                            onChange={(v) => updateAppearance('scale', v)}
                            color="primary"
                        />
                        <Slider
                            label={t('appearance.lipFactor')}
                            minValue={0} maxValue={10} step={0.1}
                            value={config.appearance.lip_factor}
                            onChange={(v) => updateAppearance('lip_factor', v)}
                            color="primary"
                        />
                    </CardBody>
                </Card>

                {/* Voice */}
                <Card className="scenic-card border border-white/5">
                    <CardBody className="p-6 space-y-5">
                        <h3 className="text-base font-semibold text-white">{t('voice.title')}</h3>
                        <Select
                            label={t('voice.engine')}
                            selectedKeys={[config.voice.engine]}
                            onSelectionChange={(keys) => updateVoice('engine', Array.from(keys)[0])}
                            items={[{ name: 'default' }, ...engines]}
                        >
                            {(item: any) => (
                                <SelectItem key={item.name}>{item.name}</SelectItem>
                            )}
                        </Select>
                        <Slider
                            label={t('voice.speed')}
                            minValue={0.5} maxValue={2} step={0.1}
                            value={config.voice.speed}
                            onChange={(v) => updateVoice('speed', v)}
                            color="primary"
                        />
                        <Slider
                            label={t('voice.pitch')}
                            minValue={0.5} maxValue={2} step={0.1}
                            value={config.voice.pitch}
                            onChange={(v) => updateVoice('pitch', v)}
                            color="primary"
                        />
                        <Slider
                            label={t('voice.volume')}
                            minValue={0} maxValue={1} step={0.05}
                            value={config.voice.volume}
                            onChange={(v) => updateVoice('volume', v)}
                            color="primary"
                        />
                        {voices.length > 0 && (
                            <Select
                                label={t('voice.voiceName')}
                                selectedKeys={config.voice.voice_name ? [config.voice.voice_name] : []}
                                onSelectionChange={(keys) => updateVoice('voice_name', Array.from(keys)[0])}
                                items={voices.map((v: any) => ({ name: v.name || v }))}
                            >
                                {(item: any) => (
                                    <SelectItem key={item.name}>{item.name}</SelectItem>
                                )}
                            </Select>
                        )}
                    </CardBody>
                </Card>

                {/* Clothing */}
                <Card className="scenic-card border border-white/5">
                    <CardBody className="p-6 space-y-5">
                        <h3 className="text-base font-semibold text-white">{t('clothing.title')}</h3>
                        <Select
                            label={t('clothing.style')}
                            selectedKeys={[config.clothing.style]}
                            onSelectionChange={(keys) => updateClothing('style', Array.from(keys)[0])}
                        >
                            {CLOTHING_STYLES.map((s) => (
                                <SelectItem key={s.key}>{s.label}</SelectItem>
                            ))}
                        </Select>
                        <div className="flex gap-4">
                            <div className="flex-1">
                                <label className="text-sm text-gray-400 mb-1 block">{t('clothing.primaryColor')}</label>
                                <input
                                    type="color"
                                    value={config.clothing.color_primary}
                                    onChange={(e) => updateClothing('color_primary', e.target.value)}
                                    className="w-full h-10 rounded-lg cursor-pointer bg-transparent"
                                />
                            </div>
                            <div className="flex-1">
                                <label className="text-sm text-gray-400 mb-1 block">{t('clothing.secondaryColor')}</label>
                                <input
                                    type="color"
                                    value={config.clothing.color_secondary}
                                    onChange={(e) => updateClothing('color_secondary', e.target.value)}
                                    className="w-full h-10 rounded-lg cursor-pointer bg-transparent"
                                />
                            </div>
                        </div>
                    </CardBody>
                </Card>

                {/* Personality */}
                <Card className="scenic-card border border-white/5">
                    <CardBody className="p-6 space-y-5">
                        <h3 className="text-base font-semibold text-white">{t('personality.title')}</h3>
                        <Input
                            label={t('personality.name')}
                            value={config.personality.name}
                            onChange={(e) => updatePersonality('name', e.target.value)}
                        />
                        <Textarea
                            label={t('personality.greeting')}
                            value={config.personality.greeting}
                            onChange={(e) => updatePersonality('greeting', e.target.value)}
                            minRows={3}
                        />
                        <Textarea
                            label={t('personality.systemPromptSuffix')}
                            value={config.personality.system_prompt_suffix}
                            onChange={(e) => updatePersonality('system_prompt_suffix', e.target.value)}
                            minRows={3}
                            placeholder="可选：附加到系统提示词的额外指令"
                        />
                    </CardBody>
                </Card>
            </div>
        </div>
    );
}
