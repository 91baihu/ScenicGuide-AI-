'use client'

import { useState } from "react";
import {
    Dropdown,
    DropdownMenu,
    DropdownItem,
    DropdownTrigger,
    Button,
    Tooltip
} from "@heroui/react";
import {
    Cog8ToothIcon,
    ChevronDownIcon,
    Bars3Icon
} from "@heroicons/react/24/solid";
import { useTranslations } from 'next-intl';
import { Settings } from "./settings";


export function Items() {
    const t = useTranslations('Products.sentio.items');
    const [isOpen, setIsOpen] = useState(false);
    const [isSettingsOpen, setIsSettingsOpen] = useState(false);

    return (
        <div className="flex flex-row gap-1 items-center">
            {/* Settings button - directly visible */}
            <Tooltip content={t('setting')}>
                <Button
                    isIconOnly
                    variant="light"
                    onPress={() => setIsSettingsOpen(true)}
                >
                    <Cog8ToothIcon className="size-6" />
                </Button>
            </Tooltip>

            {/* More menu */}
            <Dropdown
                placement="bottom-start"
                onOpenChange={(open) => setIsOpen(open)}
            >
                <DropdownTrigger>
                    <Button
                        isIconOnly
                        variant="light"
                    >
                        {isOpen ? <ChevronDownIcon className="size-6"/> : <Bars3Icon className="size-6"/>}
                    </Button>
                </DropdownTrigger>
                <DropdownMenu
                    aria-label="Items Actions"
                    variant="flat"
                >
                    <DropdownItem
                        key="setting"
                        startContent={<Cog8ToothIcon className="size-6"/>}
                        onPress={() => setIsSettingsOpen(true)}
                    >
                        {t('setting')}
                    </DropdownItem>
                </DropdownMenu>
            </Dropdown>
            <Settings isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)}/>
        </div>
    )
}
