'use client'

import { useState } from "react";
import { useRouter } from "next/navigation";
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
    Bars3Icon,
    ChartBarIcon
} from "@heroicons/react/24/solid";
import { useTranslations } from 'next-intl';
import { Settings } from "./settings";


export function Items() {
    const t = useTranslations('Products.sentio.items');
    const tAdmin = useTranslations('Admin');
    const router = useRouter();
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
                    <DropdownItem
                        key="admin"
                        startContent={<ChartBarIcon className="size-6"/>}
                        onPress={() => router.push('/admin')}
                    >
                        {tAdmin('admin')}
                    </DropdownItem>
                </DropdownMenu>
            </Dropdown>
            <Settings isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)}/>
        </div>
    )
}
