'use client'

import { useEffect } from 'react';

/**
 * Global error handler for unhandled promise rejections.
 * Catches Live2D model loading, video/image, and API errors
 * instead of crashing the page with [object Event].
 */
export function ErrorBoundary({ children }: { children: React.ReactNode }) {
    useEffect(() => {
        const handler = (event: PromiseRejectionEvent) => {
            // Suppress [object Event] type errors from Live2D, video, image loading
            const reason = event.reason;
            if (reason instanceof Event) {
                console.warn('[Global] Caught event rejection:', reason.type || 'unknown');
                event.preventDefault(); // Stop Next.js error overlay
                return;
            }
            // Suppress network/loading errors
            if (reason instanceof Error) {
                const msg = reason.message || '';
                if (msg.includes('Failed to fetch') ||
                    msg.includes('NetworkError') ||
                    msg.includes('load failed') ||
                    msg.includes('aborted')) {
                    console.warn('[Global] Caught network error:', msg);
                    event.preventDefault();
                    return;
                }
            }
        };

        window.addEventListener('unhandledrejection', handler);
        return () => window.removeEventListener('unhandledrejection', handler);
    }, []);

    return <>{children}</>;
}
