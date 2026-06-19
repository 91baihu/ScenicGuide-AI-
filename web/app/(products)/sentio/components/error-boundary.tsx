'use client'

import React, { Component, ErrorInfo, ReactNode } from 'react'
import { useTranslations } from 'next-intl'

interface Props {
    children: ReactNode
    fallback?: ReactNode
}

interface State {
    hasError: boolean
    error: Error | null
}

class ErrorBoundaryInner extends Component<Props & { t: (key: string) => string }, State> {
    constructor(props: Props & { t: (key: string) => string }) {
        super(props)
        this.state = { hasError: false, error: null }
    }

    static getDerivedStateFromError(error: Error): State {
        return { hasError: true, error }
    }

    componentDidCatch(error: Error, errorInfo: ErrorInfo) {
        console.error('[ErrorBoundary] Caught error:', error, errorInfo)
    }

    handleReset = () => {
        this.setState({ hasError: false, error: null })
    }

    handleReload = () => {
        window.location.reload()
    }

    render() {
        if (this.state.hasError) {
            if (this.props.fallback) {
                return this.props.fallback
            }

            const { t } = this.props

            return (
                <div className="flex flex-col items-center justify-center w-full h-full min-h-[300px] p-8">
                    <div className="bg-content1 rounded-2xl shadow-lg p-8 max-w-md w-full text-center">
                        <div className="text-5xl mb-4">😵</div>
                        <h2 className="text-xl font-bold text-foreground mb-2">
                            {t('title')}
                        </h2>
                        <p className="text-default-500 text-sm mb-6">
                            {t('description')}
                        </p>
                        {this.state.error && (
                            <p className="text-default-400 text-xs mb-4 bg-content2 rounded-lg p-3 text-left overflow-hidden">
                                {this.state.error.message}
                            </p>
                        )}
                        <div className="flex gap-3 justify-center">
                            <button
                                onClick={this.handleReset}
                                className="px-4 py-2 bg-default-100 text-foreground rounded-lg hover:bg-default-200 transition-colors text-sm"
                            >
                                {t('retry')}
                            </button>
                            <button
                                onClick={this.handleReload}
                                className="px-4 py-2 bg-primary text-white rounded-lg hover:opacity-90 transition-opacity text-sm"
                            >
                                {t('reload')}
                            </button>
                        </div>
                    </div>
                </div>
            )
        }

        return this.props.children
    }
}

export function ErrorBoundary({ children, fallback }: Props) {
    const t = useTranslations('Products.sentio.errorBoundary')
    return <ErrorBoundaryInner t={t} fallback={fallback}>{children}</ErrorBoundaryInner>
}
