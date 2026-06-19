import { memo, useState } from 'react';
import { useTranslations } from 'next-intl';
import { EngineParamDesc, PARAM_TYPE } from '@/lib/protocol';
import {
    Autocomplete,
    AutocompleteItem,
    Button,
    Input,
    Skeleton,
    Switch,
    addToast,
} from "@heroui/react";
import VoiceSelector from "../selector/voiceSelector";
import { ValueSlider } from "@/components/slider/valueSlider";
import { api_agent_save_config } from '@/lib/api/server';

export function ParamsLoading() {
    return (
        <div className="space-y-3">
            <Skeleton className="max-w-xs rounded-lg">
            <div className="h-8 max-w-xs rounded-lg bg-default-200" />
            </Skeleton>
            <Skeleton className="max-w-xs rounded-lg">
            <div className="h-8 max-w-xs rounded-lg bg-default-200" />
            </Skeleton>
            <Skeleton className="max-w-xs rounded-lg">
            <div className="h-8 max-w-xs rounded-lg bg-default-300" />
            </Skeleton>
        </div>
    )
}

export const ParamsList = memo(({
    params,
    settings,
    setSettings,
    showSave = false,
    onSave,
}: {
    params: EngineParamDesc[],
    settings: {[key: string]: any},
    setSettings: (settings: { [key: string]: any }) => void,
    showSave?: boolean,
    onSave?: () => void,
}) => {
    const [saving, setSaving] = useState(false);
    const t = useTranslations('Products.sentio.settings');

    const handleSave = async () => {
        setSaving(true);
        const apiKey = (settings['api_key'] as string) || '';

        const saveResult = await api_agent_save_config(apiKey);
        if (saveResult.status === 'ok') {
            addToast({ title: '✅ ' + saveResult.message, color: 'success' });
        } else {
            addToast({ title: '❌ ' + saveResult.message, color: 'danger' });
        }
        setSaving(false);
    };

    return (
        <>
            {
                params.map((config: EngineParamDesc) => {
                    switch (config.type) {
                        // 字符串类型
                        case PARAM_TYPE.STRING:
                            if (config.choices.length > 0) {
                                // 可选字符串类型
                                return (
                                    config.name == 'voice' ?
                                    <VoiceSelector
                                        name={config.name}
                                        key={config.name}
                                        description={config.description}
                                        required={config.required}
                                        choices={config.choices as string[]}
                                        default={config.default as string}
                                    />
                                    :
                                    <Autocomplete
                                        className="max-w-md"
                                        name={config.name}
                                        label={config.description || config.name}
                                        key={config.name}
                                        required={config.required}
                                        placeholder={config.description}
                                        selectedKey={settings[config.name] as string}
                                        onSelectionChange={
                                            (e: any) => {
                                                setSettings({ ...settings, [config.name]: e as string })
                                            }
                                        }
                                    >
                                        {
                                            config.choices.map((choice) => (
                                                <AutocompleteItem key={choice as string}>{choice}</AutocompleteItem>
                                            ))
                                        }
                                    </Autocomplete>
                                )
                            } else {
                                // 可输入字符串类型 (api_key类用password模式)
                                const isSecret = config.name.includes('key') || config.name.includes('token') || config.name.includes('secret')
                                return (
                                    <Input
                                        className="max-w-md"
                                        name={config.name}
                                        label={config.description || config.name}
                                        key={config.name}
                                        required={config.required}
                                        placeholder={config.description}
                                        type={isSecret ? 'password' : 'text'}
                                        value={settings[config.name] as string}
                                        onValueChange={
                                            (value) => {
                                                setSettings({ ...settings, [config.name]: value as string })
                                            }
                                        }
                                    />
                                )
                            }
                        // 整数类型
                        case PARAM_TYPE.INT:
                        case PARAM_TYPE.FLOAT:
                            // 范围选择
                            if (config.range.length > 0) {
                                return (
                                    <ValueSlider
                                        label={config.name}
                                        description={config.description}
                                        key={config.description}
                                        minValue={config.range[0] as number}
                                        maxValue={config.range[1] as number}
                                        defaultValue={config.default as number}
                                        step={config.type == PARAM_TYPE.INT ? 1 : 0.01}
                                        onChange={
                                            (value) => {
                                                setSettings({ ...settings, [config.name]: value as number })
                                            }
                                        }
                                    />
                                )
                            }
                            // 可选数值
                            if (config.choices.length > 0) {
                                return (
                                    <Autocomplete
                                        className="max-w-xs"
                                        name={config.name}
                                        label={config.description || config.name}
                                        key={config.name}
                                        required={config.required}
                                        placeholder={config.description}
                                        selectedKey={settings[config.name] as string}
                                        onSelectionChange={
                                            (e: any) => {
                                                setSettings({ ...settings, [config.name]: e as string })
                                            }
                                        }
                                    >
                                        {
                                            config.choices.map((choice) => (
                                                <AutocompleteItem key={choice as string}>{choice}</AutocompleteItem>
                                            ))
                                        }
                                    </Autocomplete>
                                )
                            }
                        // 布尔类型
                        case PARAM_TYPE.BOOL:
                            return (
                                <div key={config.name} className="flex flex-row items-center gap-3">
                                    <p className="text-sm text-gray-400">{config.description || config.name}</p>
                                    <Switch
                                        isSelected={settings[config.name] as boolean}
                                        color="primary"
                                        onValueChange={(on) => {
                                            setSettings({ ...settings, [config.name]: on })
                                        }}
                                    />
                                </div>
                            );
                    }
                })
            }
            {/* 保存按钮 */}
            {showSave && (
                <div className="flex flex-col gap-3 mt-4 pt-4 border-t border-gray-700">
                    <Button
                        color="primary"
                        variant="solid"
                        isLoading={saving}
                        onPress={handleSave}
                    >
                        {t('params.save')}
                    </Button>
                    <p className="text-xs text-gray-500">{t('params.saveTip')}</p>
                </div>
            )}
        </>
    )
});
