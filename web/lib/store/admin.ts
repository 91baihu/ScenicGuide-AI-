import { create } from 'zustand';

interface AdminSidebarState {
    collapsed: boolean;
    setCollapsed: (collapsed: boolean) => void;
    toggleCollapsed: () => void;
}

export const useAdminSidebarStore = create<AdminSidebarState>()((set) => ({
    collapsed: false,
    setCollapsed: (collapsed: boolean) => set({ collapsed }),
    toggleCollapsed: () => set((state) => ({ collapsed: !state.collapsed })),
}));
