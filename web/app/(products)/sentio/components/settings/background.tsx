'use client'

import React, { useMemo, useRef, useState } from "react";
import { useTranslations } from 'next-intl';
import { Card, CardBody, Divider, Button, addToast } from "@heroui/react";
import {
    useSentioBackgroundStore,
} from "@/lib/store/sentio";
import { SCENIC_BACKGROUND_PRESETS, ScenicBackgroundPreset } from '@/lib/constants';
import { RESOURCE_TYPE } from '@/lib/protocol';
import clsx from 'clsx';


export function BackgroundTab() {
    const t = useTranslations('Products.sentio.settings.background');
    const { background, setBackground } = useSentioBackgroundStore();
    const fileRef = useRef<HTMLInputElement>(null);
    // 初始化时从 store 恢复自定义上传图片的预览信息
    const [customImage, setCustomImage] = useState<{ name: string; dataUrl: string } | null>(() => {
        if (background && background.resource_id === "custom_upload") {
            return { name: background.name, dataUrl: background.link };
        }
        return null;
    });

    const isSelected = (id: string) => {
        if (!background) return false;
        return background.resource_id === id;
    };

    const isCustomSelected = () => {
        if (!background) return false;
        return background.resource_id === "custom_upload";
    };

    const applyBackground = (id: string, name: string, link: string) => {
        setBackground({
            resource_id: id,
            type: RESOURCE_TYPE.BACKGROUND,
            name: name,
            link: link,
        });
    };

    const handleSelect = (preset: ScenicBackgroundPreset) => {
        if (isSelected(preset.id)) {
            setBackground(null);
            return;
        }
        applyBackground(preset.id, preset.name, preset.value);
    };

    const handleCustomSelect = () => {
        if (!customImage) return;
        if (isCustomSelected()) {
            setBackground(null);
            return;
        }
        applyBackground("custom_upload", customImage.name, customImage.dataUrl);
    };

    const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (!files || files.length === 0) return;
        const file = files[0];

        // 校验类型
        if (!file.type.startsWith('image/')) {
            addToast({ title: t('formatError'), color: "danger" });
            return;
        }
        // 校验大小 (限制 5MB)
        if (file.size > 5 * 1024 * 1024) {
            addToast({ title: t('sizeError'), color: "danger" });
            return;
        }

        const reader = new FileReader();
        reader.onload = () => {
            const dataUrl = reader.result as string;
            setCustomImage({ name: file.name, dataUrl });
            // 自动选中上传的图片
            applyBackground("custom_upload", file.name, dataUrl);
            addToast({ title: t('uploadSuccess'), color: "success" });
        };
        reader.readAsDataURL(file);

        // 清空 input 以便重复上传同一文件
        if (fileRef.current) fileRef.current.value = '';
    };

    const handleRemoveCustom = () => {
        setCustomImage(null);
        if (isCustomSelected()) {
            setBackground(null);
        }
    };

    // 分类
    const categories = useMemo(() => {
        const map = new Map<string, ScenicBackgroundPreset[]>();
        SCENIC_BACKGROUND_PRESETS.forEach(p => {
            if (!map.has(p.category)) map.set(p.category, []);
            map.get(p.category)!.push(p);
        });
        return map;
    }, []);

    return (
        <Card>
            <CardBody>
                <div className="flex flex-col gap-4">
                    {/* 上传自定义背景 */}
                    <div className="flex flex-col gap-3">
                        <p className="text-sm font-semibold text-gray-400">{t('customUpload')}</p>
                        <div className="flex flex-row gap-3 items-center">
                            <Button
                                color="primary"
                                variant="flat"
                                size="sm"
                                onPress={() => fileRef.current?.click()}
                            >
                                {t('selectImage')}
                            </Button>
                            <input
                                ref={fileRef}
                                type="file"
                                accept="image/*"
                                className="hidden"
                                onChange={handleUpload}
                            />
                            <p className="text-xs text-gray-500">{t('formatTip')}</p>
                        </div>

                        {/* 已上传的自定义图片 */}
                        {customImage && (
                            <div className="gap-4 grid grid-cols-3">
                                <Card
                                    shadow="sm"
                                    key="custom_upload"
                                    isPressable
                                    onPress={handleCustomSelect}
                                    className={clsx(
                                        "text-small h-fit transition-all",
                                        {
                                            'ring-2 ring-emerald-400 scale-105': isCustomSelected(),
                                        }
                                    )}
                                >
                                    <CardBody className="p-2 gap-2">
                                        <div className="relative w-full h-20 rounded-lg border border-gray-600 overflow-hidden">
                                            <img
                                                src={customImage.dataUrl}
                                                alt="Custom background"
                                                className="w-full h-full object-cover"
                                            />
                                        </div>
                                        <div className="flex flex-row items-center justify-between">
                                            <p className="text-xs truncate flex-1">{customImage.name}</p>
                                            <button
                                                onClick={(e) => { e.stopPropagation(); handleRemoveCustom(); }}
                                                className="text-red-400 hover:text-red-300 text-xs ml-1 shrink-0"
                                            >
                                                ✕
                                            </button>
                                        </div>
                                    </CardBody>
                                </Card>
                            </div>
                        )}
                    </div>

                    <Divider />

                    {/* 内置预设 */}
                    {Array.from(categories.entries()).map(([category, presets]) => (
                        <div key={category} className="flex flex-col gap-3">
                            <p className="text-sm font-semibold text-gray-400">{category}</p>
                            <div className="gap-4 grid grid-cols-3">
                                {presets.map((preset) => (
                                    <Card
                                        shadow="sm"
                                        key={preset.id}
                                        isPressable
                                        onPress={() => handleSelect(preset)}
                                        className={clsx(
                                            "text-small h-fit transition-all",
                                            {
                                                'ring-2 ring-emerald-400 scale-105': isSelected(preset.id),
                                            }
                                        )}
                                    >
                                        <CardBody className="p-2 gap-2">
                                            {/* 预览色块 */}
                                            <div
                                                className="w-full h-20 rounded-lg border border-gray-600"
                                                style={{ background: preset.value }}
                                            />
                                            <p className="text-xs text-center truncate">{preset.name}</p>
                                        </CardBody>
                                    </Card>
                                ))}
                            </div>
                        </div>
                    ))}
                    <Divider />
                    <p className="text-xs text-gray-500">{t('previewTip')}</p>
                </div>
            </CardBody>
        </Card>
    )
}
