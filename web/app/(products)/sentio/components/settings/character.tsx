'use client'

import React, { useMemo } from "react";
import { useTranslations } from 'next-intl';
import { Card, CardBody, Spinner } from "@heroui/react";
import {
    useSentioCharacterStore,
} from "@/lib/store/sentio";
import { useLive2D } from "../../hooks/live2d";
import * as CONSTANTS from '@/lib/constants';
import { RESOURCE_TYPE } from '@/lib/protocol';
import { getSrcPath } from '@/lib/path';
import clsx from 'clsx';

interface CharacterItem {
    name: string;
    link: string;
    resource_id: string;
}

export function CharacterTab() {
    const t = useTranslations('Products.sentio.settings.character');
    const { character, setCharacter } = useSentioCharacterStore();
    const { setLive2dCharacter, ready } = useLive2D();

    const characters: CharacterItem[] = useMemo(() => {
        return CONSTANTS.SENTIO_CHARACTER_FREE_MODELS.map((model) => ({
            name: model,
            link: getSrcPath(`${CONSTANTS.SENTIO_CHARACTER_FREE_PATH}/${model}/${model}.png`),
            resource_id: `FREE_${model}`,
        }));
    }, []);

    const isSelected = (item: CharacterItem) => {
        return character?.resource_id === item.resource_id;
    };

    const handleSelect = (item: CharacterItem) => {
        if (isSelected(item)) return;
        const resource = {
            resource_id: item.resource_id,
            name: item.name,
            type: RESOURCE_TYPE.CHARACTER,
            link: item.link,
        };
        setCharacter(resource);
        setLive2dCharacter(resource);
    };

    return (
        <Card>
            <CardBody>
                <div className="flex flex-col gap-4">
                    <p className="text-sm text-gray-400">{t('tip')}</p>
                    <div className="gap-4 grid grid-cols-3">
                        {characters.map((item) => (
                            <Card
                                shadow="sm"
                                key={item.resource_id}
                                isPressable
                                onPress={() => handleSelect(item)}
                                className={clsx(
                                    "text-small h-fit transition-all",
                                    {
                                        'ring-2 ring-primary-500 scale-105': isSelected(item),
                                    }
                                )}
                            >
                                <CardBody className="p-2 gap-2 items-center">
                                    <div className="relative w-full h-32 rounded-lg overflow-hidden bg-default-100">
                                        <img
                                            src={item.link}
                                            alt={item.name}
                                            className="w-full h-full object-contain"
                                        />
                                        {isSelected(item) && !ready && (
                                            <div className="absolute inset-0 flex items-center justify-center bg-black/30">
                                                <Spinner size="sm" color="white" />
                                            </div>
                                        )}
                                    </div>
                                    <p className={clsx(
                                        "text-xs text-center truncate w-full",
                                        { 'text-primary-500 font-semibold': isSelected(item) }
                                    )}>
                                        {item.name}
                                    </p>
                                </CardBody>
                            </Card>
                        ))}
                    </div>
                </div>
            </CardBody>
        </Card>
    )
}
