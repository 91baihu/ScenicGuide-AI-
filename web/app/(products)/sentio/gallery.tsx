'use client'

import { useState, useMemo, useRef, useEffect, memo } from 'react';
import { useTranslations } from 'next-intl';
import {
    Button,
    Modal,
    ModalContent,
    ModalHeader,
    ModalBody,
    ModalFooter,
    useDisclosure,
    Image,
    Tabs,
    Tab,
    Card,
    CardBody,
    CardFooter,
    Divider,
    Switch,
    Select,
    SelectItem,
    useDraggable,
    addToast,
    Textarea,
    Spinner
} from "@heroui/react";
import { useSentioBackgroundStore, useSentioCharacterStore, useSentioAgentStore } from '@/lib/store/sentio';
import {
    BACKGROUND_TYPE,
    ResourceModel,
    CHARACTER_TYPE,
    RESOURCE_TYPE
} from '@/lib/protocol';
import * as CONSTANTS from '@/lib/constants';
import { getSrcPath } from '@/lib/path';
import { useLive2D } from './hooks/live2d';
import clsx from 'clsx';


interface ResourceModelExtend extends ResourceModel {
    sub_type: BACKGROUND_TYPE | CHARACTER_TYPE
}

function ImagesList({
    current,
    descs,
    enable,
    showType,
    choiceFunc
}: {
    current: ResourceModel | null,
    descs: ResourceModelExtend[],
    enable: boolean,
    showType: BACKGROUND_TYPE | CHARACTER_TYPE,
    choiceFunc: (index: number | null) => void,
}) {
    const allTypes = [BACKGROUND_TYPE.ALL, CHARACTER_TYPE.ALL];
    return (
        <div className="gap-6 grid grid-cols-2 sm:grid-cols-4 max-h-96">
            {enable && descs.map((item, index) => (
                (item.sub_type == showType || allTypes.includes(showType)) && <Card
                    shadow="md"
                    key={index}
                    isPressable
                    onPress={() => choiceFunc(index)}
                    className={clsx(
                        "text-small justify-between h-fit",
                        {
                            'text-blue-600 border-2 border-indigo-600': !!current && item.resource_id == current.resource_id,
                        }
                    )}
                >
                    <CardBody className="overflow-visible p-0">
                        {
                            item.link.endsWith('.mp4') ?
                            <video 
                                className='w-full object-cover h-[120px]' 
                                autoPlay 
                                muted 
                                loop
                                poster={getSrcPath('image/loading.png')}
                                src={item.link}
                                style={{ pointerEvents: 'none' }}
                            />
                            :
                            <Image
                                shadow="sm"
                                radius="lg"
                                width="100%"
                                alt={item.name}
                                className="w-full object-cover h-[120px]"
                                src={item.link}
                                isZoomed={true}
                                style={{ objectFit: "cover" }}
                            />
                        }
                        
                    </CardBody>
                    <CardFooter className="text-small justify-between">
                        <b>{item.name}</b>
                    </CardFooter>
                </Card>
            ))}
        </div>
    )
}

function BackgroundsTab() {
    const t = useTranslations('Products.sentio.gallery.backgrounds');
    const { background, setBackground } = useSentioBackgroundStore();
    const [enable, setEnable] = useState<boolean>(background != null);
    const [bgType, setBgType] = useState<string>(t('all'));
    // bgType映射关系
    const bgTypeMap = {
        [t('all')]: BACKGROUND_TYPE.ALL,
        [t('static')]: BACKGROUND_TYPE.STATIC,
        [t('dynamic')]: BACKGROUND_TYPE.DYNAMIC,
    };
    const getBackgrounds = (type: BACKGROUND_TYPE): ResourceModelExtend[] => {
        var backgrounds: ResourceModelExtend[] = [];
        // 静态图 / 动态图 处理
        const images = type == BACKGROUND_TYPE.STATIC ? CONSTANTS.SENTIO_BACKGROUND_STATIC_IMAGES : CONSTANTS.SENTIO_BACKGROUND_DYNAMIC_IMAGES;
        const imagePath = type == BACKGROUND_TYPE.STATIC ? CONSTANTS.SENTIO_BACKGROUND_STATIC_PATH : CONSTANTS.SENTIO_BACKGROUND_DYNAMIC_PATH;

        for (const image of images) {
            // 文件名字
            const name = image.split('.')[0];
            backgrounds.push({
                resource_id: `${type}_${image}`,
                type: RESOURCE_TYPE.BACKGROUND,
                sub_type: type,
                name: name,
                link: getSrcPath(`${imagePath}/${image}`),
            });
        }
        return backgrounds;
    }

    const staticBackgrounds = useMemo(() => getBackgrounds(BACKGROUND_TYPE.STATIC), []);
    const dynamicBackgrounds = useMemo(() => getBackgrounds(BACKGROUND_TYPE.DYNAMIC), []);
    const backgrounds = [...staticBackgrounds, ...dynamicBackgrounds];
    // 背景选择触发函数
    const choiceBackground = (index: number | null) => {
        if (index != null) {
            setBackground(backgrounds[index]);
        } else {
            setBackground(null);
        }
    }

    const onEnableChange = (isSelected: boolean) => {
        setEnable(isSelected);
        if (!isSelected) {
            choiceBackground(null);
        }
    }

    return (
        <Card>
            <CardBody>
                <div className='flex flex-col gap-4 max-h-96 overflow-y-auto'>
                    <Switch defaultSelected={background != null} color="primary" onValueChange={onEnableChange}>{t('enable')}</Switch>
                    <Divider />
                    {
                        enable && <div className='flex flex-row items-center gap-2'>
                            <Select
                                className="max-w-md"
                                name="bgTypeSelect"
                                label={t('select')}
                                key={t('select')}
                                defaultSelectedKeys={[bgType as string]}
                                onSelectionChange={(e) => setBgType(e.currentKey as string)}
                            >
                                {
                                    Object.keys(bgTypeMap).map((key) => (
                                        <SelectItem key={key}>{key}</SelectItem>
                                    ))
                                }
                            </Select>
                        </div>
                    }
                    <ImagesList
                        current={background}
                        descs={backgrounds}
                        enable={enable}
                        showType={bgTypeMap[bgType]}
                        choiceFunc={choiceBackground}
                    />                    
                </div>
            </CardBody>
        </Card>
    )
}

function CharactersTab() {
    const t = useTranslations('Products.sentio.gallery.characters');
    const { character, setCharacter } = useSentioCharacterStore();
    const [characterType, setCharacterType] = useState<string>(t('all'));
    const { setLive2dCharacter } = useLive2D();
    // 映射关系
    const characterTypeMap = {
        [t('all')]: CHARACTER_TYPE.ALL,
        [t('ip')]: CHARACTER_TYPE.IP,
        [t('free')]: CHARACTER_TYPE.FREE,
    };
    const getCharacters = (type: CHARACTER_TYPE): ResourceModelExtend[] => {
        var characters: ResourceModelExtend[] = [];
        // 静态图 / 动态图 处理
        const models = type == CHARACTER_TYPE.FREE ? CONSTANTS.SENTIO_CHARACTER_FREE_MODELS : CONSTANTS.SENTIO_CHARACTER_IP_MODELS;
        const modelPath = type == CHARACTER_TYPE.FREE ? CONSTANTS.SENTIO_CHARACTER_FREE_PATH : CONSTANTS.SENTIO_CHARACTER_IP_PATH;
        for (const model of models) {
            characters.push({
                resource_id: `${type}_${model}`,
                name: model,
                sub_type: type,
                link: getSrcPath(`${modelPath}/${model}/${model}.png`),
                type: RESOURCE_TYPE.CHARACTER
            });
        }
        return characters;
    }

    const freeCharacters = useMemo(() => getCharacters(CHARACTER_TYPE.FREE), [])
    const ipCharacters = useMemo(() => getCharacters(CHARACTER_TYPE.IP), []);
    const characters = [...freeCharacters, ...ipCharacters];

    const choiceCharacter = (index: number | null) => {
        if (index != null) {
            if (character.name == characters[index].name && character.resource_id == characters[index].resource_id) return;
            setCharacter(characters[index]);
            setLive2dCharacter(characters[index]);
        } else {
            setCharacter(null);
        }
    }


    return (
        <Card>
            <CardBody>
                <div className='flex flex-col gap-4 max-h-96 overflow-y-auto'>
                    <div className='flex flex-row items-center gap-2'>
                        <Select
                            className="max-w-md"
                            name="characterTypeSelect"
                            label={t('select')}
                            key={t('select')}
                            defaultSelectedKeys={[characterType as string]}
                            onSelectionChange={(e) => setCharacterType(e.currentKey as string)}
                        >
                            {
                                Object.keys(characterTypeMap).map((key) => (
                                    <SelectItem key={key}>{key}</SelectItem>
                                ))
                            }
                        </Select>
                    </div>

                    <ImagesList
                        current={character}
                        descs={characters}
                        enable={true}
                        showType={characterTypeMap[characterType]}
                        choiceFunc={choiceCharacter}
                    />
                </div>
            </CardBody>
        </Card>
    )
}

function CustomImagesTab() {
    const t = useTranslations('Products.sentio.galleryEdit');
    const [images, setImages] = useState<{ name: string; dataUrl: string; analysis: string }[]>([]);
    const [analyzing, setAnalyzing] = useState<string | null>(null);
    const [analysisResult, setAnalysisResult] = useState('');
    const fileRef = useRef<HTMLInputElement>(null);
    const { settings: agentSettings } = useSentioAgentStore();

    const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (!files) return;
        for (const file of Array.from(files)) {
            const reader = new FileReader();
            reader.onload = () => {
                setImages(prev => [...prev, { name: file.name, dataUrl: reader.result as string, analysis: '' }]);
            };
            reader.readAsDataURL(file);
        }
        if (fileRef.current) fileRef.current.value = '';
    };

    const handleAnalyze = async (imageName: string, dataUrl: string) => {
        setAnalyzing(imageName);
        setAnalysisResult('');
        try {
            const base64 = dataUrl.split(',')[1];
            const apiKey = agentSettings.api_key || '';
            if (!apiKey) {
                setAnalysisResult(t('needApiKey'));
                setAnalyzing(null);
                return;
            }
            const r = await fetch('http://localhost:8880/api/multimodal/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    image_base64: base64,
                    question: t('recognizePrompt'),
                    model: agentSettings.model || 'deepseek-v4-flash',
                    base_url: agentSettings.base_url || 'https://api.deepseek.com',
                    api_key: apiKey,
                }),
            });
            const text = await r.text();
            let content = '';
            for (const line of text.split('\n')) {
                if (line.startsWith('data:')) {
                    const d = line.replace('data: ', '');
                    if (d !== 'Done') content += d;
                }
            }
            setAnalysisResult(content);
            setImages(prev => prev.map(img => img.name === imageName ? { ...img, analysis: content } : img));
        } catch (e: any) {
            setAnalysisResult(t('recognizeFailed') + e.message);
        }
        setAnalyzing(null);
    };

    const handleRemove = (name: string) => {
        setImages(prev => prev.filter(img => img.name !== name));
    };

    return (
        <Card>
            <CardBody>
                <div className="flex flex-col gap-4 max-h-96 overflow-y-auto">
                    <div className="flex gap-2">
                        <Button color="primary" onPress={() => fileRef.current?.click()}>
                            {t('importImage')}
                        </Button>
                        <input ref={fileRef} type="file" accept="image/*" multiple className="hidden" onChange={handleUpload} />
                        <p className="text-gray-400 text-sm self-center">{t('importTip')}</p>
                    </div>

                    {images.length > 0 && (
                        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                            {images.map(img => (
                                <Card key={img.name} className="relative">
                                    <CardBody className="p-2">
                                        <img src={img.dataUrl} alt={img.name} className="w-full h-32 object-cover rounded-lg" />
                                        <p className="text-xs mt-1 truncate">{img.name}</p>
                                        <div className="flex gap-1 mt-1">
                                            <Button size="sm" color="secondary" variant="flat"
                                                isDisabled={analyzing === img.name}
                                                onPress={() => handleAnalyze(img.name, img.dataUrl)}>
                                                {analyzing === img.name ? <Spinner size="sm" /> : t('recognize')}
                                            </Button>
                                            <Button size="sm" color="danger" variant="light" onPress={() => handleRemove(img.name)}>
                                                {t('delete')}
                                            </Button>
                                        </div>
                                        {img.analysis && (
                                            <p className="text-xs text-gray-300 mt-2 max-h-20 overflow-y-auto">{img.analysis}</p>
                                        )}
                                    </CardBody>
                                </Card>
                            ))}
                        </div>
                    )}

                    {analysisResult && (
                        <div className="bg-gray-800 rounded-xl p-4">
                            <p className="font-bold text-sm mb-1">{t('recognizeResult')}</p>
                            <p className="text-sm text-gray-300 whitespace-pre-wrap">{analysisResult}</p>
                        </div>
                    )}
                </div>
            </CardBody>
        </Card>
    );
}

function GalleryTabs() {
    const t = useTranslations('Products.sentio.gallery');
    const tEdit = useTranslations('Products.sentio.galleryEdit');
    return (
        <Tabs aria-label="Gallery">
            <Tab key='characters' title={t('characters.title')}>
                <CharactersTab />
            </Tab>
            <Tab key='backgrounds' title={t('backgrounds.title')}>
                <BackgroundsTab />
            </Tab>
            <Tab key='images' title={tEdit('imageTab')}>
                <CustomImagesTab />
            </Tab>
        </Tabs>
    )
}

export function Gallery({ isOpen: open, onClose }: { isOpen: boolean, onClose: () => void }) {
    const t_common = useTranslations('Common');
    const t = useTranslations('Products.sentio.gallery');
    const { isOpen, onOpen, onOpenChange } = useDisclosure({ isOpen: open, onClose });
    const targetRef = useRef(null);
    const { moveProps } = useDraggable({ targetRef, isDisabled: !isOpen });
    return (
        <Modal
            ref={targetRef}
            isOpen={open}
            onOpenChange={onOpenChange}
            size="5xl"
            placement="center"
            scrollBehavior="outside"
        >
            <ModalContent>
                <ModalHeader {...moveProps} className="flex flex-col gap-1">{t('title')}</ModalHeader>
                <ModalBody>
                    <GalleryTabs />
                </ModalBody>
                <ModalFooter>
                    <Button color="danger" variant="light" onPress={onClose}>
                        {t_common('close')}
                    </Button>
                </ModalFooter>
            </ModalContent>
        </Modal>
    )
}