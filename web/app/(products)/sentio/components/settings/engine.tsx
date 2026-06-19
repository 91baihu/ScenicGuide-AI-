'use client'

import React, { useState, useEffect, memo, useRef } from "react";
import { useTranslations } from 'next-intl';
import {
    Divider,
    Switch,
    Autocomplete,
    AutocompleteItem,
    Link,
    Skeleton,
    Input,
    Button,
    addToast
} from "@heroui/react";
import { Card, CardBody } from "@heroui/react";
import {
    api_get_engine_list,
    api_get_engine_default,
    api_get_engine_config,
    api_tts_get_voice,
    api_agent_save_config,
    api_agent_load_config,
    api_agent_get_providers,
} from '@/lib/api/server';
import { ENGINE_TYPE, EngineParamDesc, EngineDesc, IFER_TYPE, CHAT_MODE } from '@/lib/protocol';
import {
    useSentioAsrStore,
    useSentioTtsStore,
    useSentioAgentStore,
    useChatRecordStore,
    useSentioChatModeStore
} from "@/lib/store/sentio";
import { InfoTip } from "@/components/tips/info";
import {ParamsLoading, ParamsList} from "./params";

const EngineSelector = memo(({
    engine,
    engineList,
    onEngineChange
}: {
    engine: string,
    engineList: { [key: string]: EngineDesc },
    onEngineChange: (e: string | null) => void
}) => {
    const t = useTranslations('Products.sentio.settings');
    const contentRender = () => {
        return (
            <div className="flex flex-col gap-1">
                <p className="font-bold">{engineList[engine]?.desc}</p>
                {engineList[engine]?.meta.official && <Link href={engineList[engine].meta.official} isExternal className="text-xs hover:underline">{t('engine.goOfficial')}</Link>}
                {engineList[engine]?.meta.configuration && <Link href={engineList[engine].meta.configuration} isExternal className="text-xs hover:underline">{t('engine.howToConfig')}</Link>}
                {engineList[engine]?.meta.tips && <p className="text-xs text-yellow-500">{`Tips: ${engineList[engine].meta.tips}`}</p>}
            </div>
        )
    }
    return (
        <div className="flex flex-row gap-2">
            <Autocomplete
                className="max-w-xs"
                color="warning"
                aria-label='engineSelect'
                key="engineSelect"
                name="engineSelect"
                selectedKey={engine}
                onSelectionChange={(e) => onEngineChange(e as string)}
            >
                {
                    Object.values(engineList).map((engine) => (
                        <AutocompleteItem key={engine.name}>{engine.name}</AutocompleteItem>
                    ))
                }
            </Autocomplete>
            <InfoTip content={contentRender()}/>
        </div>
    )
});

const EngineSelectorLoading = () => {
    return (
        <Skeleton className="max-w-xs rounded-lg">
          <div className="h-8 max-w-xs rounded-lg bg-default-300" />
        </Skeleton>
    )
}


export const EngineTab = memo(({ engineType }: { engineType: ENGINE_TYPE }) => {
    const t = useTranslations('Products.sentio.settings');
    const { clearChatRecord } = useChatRecordStore();
    const { chatMode } = useSentioChatModeStore();
    // Call all hooks unconditionally at the top level
    const asrStore = useSentioAsrStore();
    const ttsStore = useSentioTtsStore();
    const agentStore = useSentioAgentStore();

    const { enable, engine, settings, setEnable, setInferType, setEngine, setSettings } = (() => {
        switch (engineType) {
            case ENGINE_TYPE.ASR:
                return asrStore;
            case ENGINE_TYPE.TTS:
                return ttsStore;
            case ENGINE_TYPE.AGENT:
                return agentStore;
            default:
                return agentStore;
        }
    })();

    const [ isLoadingEngineList, setIsLoadingEngineList ] = useState(true);
    const [ isLoadingEngineParams, setIsLoadingEngineParams ] = useState(true);
    const engineList = useRef<{[key: string]: EngineDesc}>({});
    const engineParams = useRef<EngineParamDesc[]>([]);

    const getEngineParams = (engineType: ENGINE_TYPE, engine: string) => {
        // 获取当前引擎配置参数
        api_get_engine_config(engineType, engine).then((params) => {
            // 获取当前store中的最新settings (避免闭包过期)
            const currentSettings = (() => {
                switch (engineType) {
                    case ENGINE_TYPE.ASR: return useSentioAsrStore.getState().settings;
                    case ENGINE_TYPE.TTS: return useSentioTtsStore.getState().settings;
                    case ENGINE_TYPE.AGENT: return useSentioAgentStore.getState().settings;
                }
            })() || {};

            // 用 defaults 打底，再用已存储的值覆盖（空值回退到默认）
            // 安全策略：api_key 等敏感字段不存入前端 localStorage
            let mergedSettings: { [key: string]: any } = {};
            for (let id in params) {
                let param = params[id];
                let storedVal = currentSettings[param.name];
                let isSecret = param.name.includes('key') || param.name.includes('token') || param.name.includes('secret');
                if (isSecret) {
                    // 敏感字段只用服务端默认值，不从前端存储读取
                    mergedSettings[param.name] = param.default;
                } else {
                    mergedSettings[param.name] = (param.name in currentSettings && storedVal !== '' && storedVal !== null && storedVal !== undefined)
                        ? storedVal
                        : param.default;
                }
            }
            // 总是更新 settings (保留用户之前填的值)
            setSettings(mergedSettings);

            // 更新 param 的 default 为当前值 (让 UI 显示已存储的值)
            for (let id in params) {
                let param = params[id];
                param.default = mergedSettings[param.name];
            }
            engineParams.current = params;

            // 获取TTS支持的语音列表(支持获取语音列表的引擎)
            if (engineType == ENGINE_TYPE.TTS && 'voice' in mergedSettings) {
                console.log('set voice', settings)
                api_tts_get_voice(engine, settings).then((voices) => {
                    // 填充声音列表
                    for (var id in params) {
                        let param = params[id];
                        if (param.name == 'voice') {
                            param.choices = voices.map((voice) => voice.name);
                            break;
                        }
                    }
                    // 更新语音列表
                    engineParams.current = params;
                    setIsLoadingEngineParams(false);
                })
            } else {
                setIsLoadingEngineParams(false);
            }
        })
    };

    const onEngineChange = (e: string | null) => {
        // 切换引擎
        if (e == null) {
            return;
        }
        setIsLoadingEngineParams(true);
        clearChatRecord();
        engineParams.current = [];
        setEngine(e);
        setInferType(engineList.current[e].infer_type as IFER_TYPE);
        getEngineParams(engineType, e);
    };

    const handleSave = () => {
        addToast({
            title: t('engine.configSaved'),
            color: 'success',
        });
    };

    useEffect(() => {
        // 获取引擎列表
        api_get_engine_list(engineType).then((engines: EngineDesc[]) => {
            const filterEngines = engines.filter(function(engine){
                if (chatMode == CHAT_MODE.IMMSERSIVE) {
                    return true;
                } else {
                    return engine.infer_type == IFER_TYPE.NORMAL;
                }
            })
            engineList.current = filterEngines.reduce((el: { [key: string]: EngineDesc }, engine) => {
                el[engine.name] = engine;
                return el;
            }, {});
            
            setIsLoadingEngineList(false);

            const names = filterEngines.map((engine) => engine.name);
            if (names.includes(engine)) {
                // 存在存储引擎时加载
                setIsLoadingEngineParams(true);
                engineParams.current = [];
                setEngine(engine);
                setInferType(engineList.current[engine].infer_type as IFER_TYPE);
                getEngineParams(engineType, engine);
            } else {
                // 不存在时获取默认引擎
                api_get_engine_default(engineType).then((engine) => {
                    onEngineChange(engine.name);
                })
            }
        });
    }, []);

    const EnineEnable = memo(({
        show,
        onSelect
    }: {
        show: boolean,
        onSelect: (isSelected: boolean) => void
    }) => {
        return (
            show &&
            <div className="flex flex-col gap-4">
                <Switch isSelected={enable} color="primary" onValueChange={onSelect}>{t('switch')}</Switch>
                <Divider />
            </div>
        )
    });

    return (
        <Card>
            <CardBody className="p-4">
                <div className="flex flex-col gap-4">
                    <EnineEnable
                        show={engineType != ENGINE_TYPE.AGENT}
                        onSelect={(onSelected) => setEnable(onSelected)}
                    />
                    {
                        (enable || engineType === ENGINE_TYPE.AGENT) &&
                        <>
                            <div className="flex flex-col gap-1">
                                <p className="m-2 text-lg">{t('selectEngine')}</p>
                                {
                                    isLoadingEngineList? 
                                    <EngineSelectorLoading /> 
                                    : 
                                    <EngineSelector 
                                        engine={engine}
                                        engineList={engineList.current}
                                        onEngineChange={onEngineChange}
                                    />
                                }
                            </div>
                            
                            <div className="flex flex-col gap-1 w-full">
                                <p className="m-2 text-lg">{t('engineConfig')}</p>
                                <div className="flex flex-col gap-1">
                                    {
                                        isLoadingEngineParams?
                                        <ParamsLoading />
                                        :
                                        <ParamsList
                                            params={engineParams.current}
                                            settings={settings}
                                            setSettings={setSettings}
                                            showSave={engineType === ENGINE_TYPE.AGENT}
                                            onSave={engineType === ENGINE_TYPE.AGENT ? handleSave : undefined}
                                        />
                                    }
                                </div>
                            </div>
                        </>
                    }

                </div>
            </CardBody>
        </Card>
    )
});

export function ASRTab() {
    return (
        <EngineTab engineType={ENGINE_TYPE.ASR} />
    )
}

export function TTSTab() {
    return (
        <EngineTab engineType={ENGINE_TYPE.TTS} />
    )
}

export function AgentTab() {
    const t = useTranslations('Products.sentio.settings');
    const { settings, setSettings } = useSentioAgentStore();
    const [providers, setProviders] = useState<{ name: string; base_url: string; default_model: string }[]>([]);
    const [currentProvider, setCurrentProvider] = useState<string>('');
    const [loadingProvider, setLoadingProvider] = useState(true);
    const [saving, setSaving] = useState(false);
    const [apiKey, setApiKey] = useState('');

    // 加载提供商列表和已保存的配置
    useEffect(() => {
        const loadData = async () => {
            try {
                const [providersData, savedConfig] = await Promise.all([
                    api_agent_get_providers(),
                    api_agent_load_config(),
                ]);
                setProviders(providersData);

                // 恢复已保存的提供商
                const savedProvider = savedConfig.provider || 'DeepSeek';
                setCurrentProvider(savedProvider);
                if (savedConfig.api_key) setApiKey(savedConfig.api_key);
            } catch (e) {
                console.error('Failed to load providers:', e);
            } finally {
                setLoadingProvider(false);
            }
        };
        loadData();
    }, []);

    // 切换提供商
    const handleProviderChange = (providerName: string) => {
        setCurrentProvider(providerName);
        const provider = providers.find(p => p.name === providerName);
        if (provider) {
            setSettings({
                ...settings,
                base_url: provider.base_url,
                model: provider.default_model,
            });
        }
    };

    // 保存配置
    const handleSave = async () => {
        setSaving(true);
        const provider = providers.find(p => p.name === currentProvider);
        const result = await api_agent_save_config(
            apiKey,
            currentProvider,
            provider?.base_url || '',
            settings.model || provider?.default_model || '',
        );
        if (result.status === 'ok') {
            addToast({ title: '✅ ' + result.message, color: 'success' });
        } else {
            addToast({ title: '❌ ' + result.message, color: 'danger' });
        }
        setSaving(false);
    };

    if (loadingProvider) {
        return (
            <Card>
                <CardBody className="p-4">
                    <ParamsLoading />
                </CardBody>
            </Card>
        );
    }

    const currentProviderData = providers.find(p => p.name === currentProvider);

    return (
        <Card>
            <CardBody className="p-4">
                <div className="flex flex-col gap-4">
                    {/* 提供商选择 */}
                    <div className="flex flex-col gap-1">
                        <p className="m-2 text-lg">{t('agent.provider')}</p>
                        <Autocomplete
                            className="max-w-xs"
                            color="warning"
                            aria-label='providerSelect'
                            selectedKey={currentProvider}
                            onSelectionChange={(e) => handleProviderChange(e as string)}
                        >
                            {providers.map((p) => (
                                <AutocompleteItem key={p.name}>{p.name}</AutocompleteItem>
                            ))}
                        </Autocomplete>
                        {currentProviderData && (
                            <p className="text-xs text-gray-400 px-2">
                                API: {currentProviderData.base_url}
                            </p>
                        )}
                    </div>

                    {/* API Key 输入 */}
                    <div className="flex flex-col gap-1">
                        <p className="m-2 text-lg">API Key</p>
                        <Input
                            className="max-w-md"
                            label="API密钥"
                            type="password"
                            value={apiKey}
                            onValueChange={setApiKey}
                            placeholder="请输入API密钥"
                        />
                    </div>

                    {/* 保存按钮 */}
                    <div className="flex flex-col gap-3 mt-2 pt-4 border-t border-gray-700">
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
                </div>
            </CardBody>
        </Card>
    );
}