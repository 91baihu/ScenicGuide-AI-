'use client'

import { useEffect, useState, useCallback } from 'react';
import {
    Card, CardBody, Button, Input, Textarea, Spinner,
    Modal, ModalHeader, ModalBody, ModalFooter, useDisclosure,
    Chip, addToast,
} from '@heroui/react';
import { useTranslations } from 'next-intl';
import {
    MagnifyingGlassIcon,
    PlusIcon,
    TrashIcon,
    DocumentTextIcon,
} from '@heroicons/react/24/outline';
import {
    api_rag_list_documents,
    api_rag_get_document,
    api_rag_add_document,
    api_rag_update_document,
    api_rag_delete_document,
    api_rag_search,
} from '@/lib/api/server';

interface Document {
    filename: string;
    chunks: number;
}

export default function KnowledgePage() {
    const t = useTranslations('Admin.knowledge');
    const { isOpen, onOpen, onClose } = useDisclosure();
    const {
        isOpen: isDeleteOpen,
        onOpen: onDeleteOpen,
        onClose: onDeleteClose,
    } = useDisclosure();

    const [documents, setDocuments] = useState<Document[]>([]);
    const [searchQuery, setSearchQuery] = useState('');
    const [selected, setSelected] = useState<string | null>(null);
    const [content, setContent] = useState('');
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [chunks, setChunks] = useState(0);

    // Add document form
    const [newFilename, setNewFilename] = useState('');
    const [newContent, setNewContent] = useState('');

    const loadDocuments = useCallback(async () => {
        try {
            const docs = await api_rag_list_documents();
            setDocuments((docs || []) as unknown as Document[]);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        loadDocuments();
    }, [loadDocuments]);

    const handleSelect = async (filename: string) => {
        setSelected(filename);
        const doc = await api_rag_get_document(filename) as any;
        if (doc && doc.content) {
            setContent(doc.content);
            setChunks(doc.chunks || 0);
        }
    };

    const handleSave = async () => {
        if (!selected) return;
        setSaving(true);
        try {
            const newChunks = await api_rag_update_document(selected, content);
            setChunks(newChunks);
            addToast({ title: t('saveSuccess'), color: 'success' });
            loadDocuments();
        } catch {
            addToast({ title: 'Save failed', color: 'danger' });
        } finally {
            setSaving(false);
        }
    };

    const handleAdd = async () => {
        if (!newFilename.endsWith('.txt')) {
            addToast({ title: t('filenameRequired'), color: 'warning' });
            return;
        }
        try {
            await api_rag_add_document(newFilename, newContent);
            addToast({ title: t('addSuccess'), color: 'success' });
            setNewFilename('');
            setNewContent('');
            onClose();
            loadDocuments();
        } catch {
            addToast({ title: 'Add failed', color: 'danger' });
        }
    };

    const handleDelete = async () => {
        if (!selected) return;
        try {
            await api_rag_delete_document(selected);
            addToast({ title: t('deleteSuccess'), color: 'success' });
            setSelected(null);
            setContent('');
            onDeleteClose();
            loadDocuments();
        } catch {
            addToast({ title: 'Delete failed', color: 'danger' });
        }
    };

    const filtered = documents.filter((d) =>
        d.filename.toLowerCase().includes(searchQuery.toLowerCase())
    );

    if (loading) {
        return (
            <div className="flex items-center justify-center h-[60vh]">
                <Spinner size="lg" color="primary" />
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <h1 className="text-2xl font-bold text-white">{t('title')}</h1>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Document List */}
                <Card className="scenic-card border border-white/5">
                    <CardBody className="p-4 space-y-3">
                        <div className="flex gap-2">
                            <Input
                                placeholder={t('searchPlaceholder')}
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                startContent={<MagnifyingGlassIcon className="size-4 text-gray-400" />}
                                size="sm"
                                classNames={{ input: 'text-sm' }}
                            />
                            <Button
                                isIconOnly
                                size="sm"
                                color="primary"
                                onPress={onOpen}
                            >
                                <PlusIcon className="size-4" />
                            </Button>
                        </div>

                        <div className="space-y-1 max-h-[500px] overflow-y-auto no-scrollbar">
                            {filtered.map((doc) => (
                                <button
                                    key={doc.filename}
                                    onClick={() => handleSelect(doc.filename)}
                                    className={`w-full flex items-center gap-3 p-3 rounded-lg transition-all text-left ${
                                        selected === doc.filename
                                            ? 'bg-emerald-500/10 border border-emerald-500/20 text-emerald-400'
                                            : 'hover:bg-white/5 text-gray-300'
                                    }`}
                                >
                                    <DocumentTextIcon className="size-4 shrink-0" />
                                    <div className="flex-1 min-w-0">
                                        <p className="text-sm truncate">{doc.filename}</p>
                                        <p className="text-xs text-gray-500">{doc.chunks} {t('chunks')}</p>
                                    </div>
                                </button>
                            ))}
                            {filtered.length === 0 && (
                                <p className="text-center text-gray-500 text-sm py-8">暂无文档</p>
                            )}
                        </div>
                    </CardBody>
                </Card>

                {/* Editor */}
                <div className="lg:col-span-2 space-y-4">
                    {selected ? (
                        <>
                            <div className="flex items-center justify-between">
                                <div className="flex items-center gap-2">
                                    <h2 className="text-lg font-semibold text-white">{selected}</h2>
                                    <Chip size="sm" variant="flat" color="primary">{chunks} {t('chunks')}</Chip>
                                </div>
                                <div className="flex gap-2">
                                    <Button
                                        size="sm"
                                        color="danger"
                                        variant="light"
                                        startContent={<TrashIcon className="size-4" />}
                                        onPress={onDeleteOpen}
                                    >
                                        {t('deleteDocument')}
                                    </Button>
                                    <Button
                                        size="sm"
                                        color="primary"
                                        isLoading={saving}
                                        onPress={handleSave}
                                    >
                                        {t('save')}
                                    </Button>
                                </div>
                            </div>
                            <Textarea
                                value={content}
                                onChange={(e) => setContent(e.target.value)}
                                minRows={20}
                                classNames={{
                                    input: 'text-sm font-mono leading-relaxed',
                                    base: 'scenic-card',
                                }}
                            />
                        </>
                    ) : (
                        <Card className="scenic-card border border-white/5">
                            <CardBody className="flex items-center justify-center h-[400px]">
                                <div className="text-center">
                                    <DocumentTextIcon className="size-12 text-gray-600 mx-auto mb-3" />
                                    <p className="text-gray-500">选择文档以编辑</p>
                                </div>
                            </CardBody>
                        </Card>
                    )}
                </div>
            </div>

            {/* Add Document Modal */}
            <Modal isOpen={isOpen} onClose={onClose} size="2xl" backdrop="blur">
                <ModalHeader>
                    <span className="text-white">{t('addDocument')}</span>
                </ModalHeader>
                <ModalBody>
                    <Input
                        label={t('filename')}
                        placeholder="example.txt"
                        value={newFilename}
                        onChange={(e) => setNewFilename(e.target.value)}
                        isRequired
                    />
                    <Textarea
                        label={t('content')}
                        value={newContent}
                        onChange={(e) => setNewContent(e.target.value)}
                        minRows={10}
                        isRequired
                    />
                </ModalBody>
                <ModalFooter>
                    <Button variant="light" onPress={onClose}>取消</Button>
                    <Button color="primary" onPress={handleAdd}>确认添加</Button>
                </ModalFooter>
            </Modal>

            {/* Delete Confirmation Modal */}
            <Modal isOpen={isDeleteOpen} onClose={onDeleteClose} size="sm" backdrop="blur">
                <ModalHeader>
                    <span className="text-white">{t('deleteDocument')}</span>
                </ModalHeader>
                <ModalBody>
                    <p className="text-gray-300">{t('confirmDelete')}</p>
                    <p className="text-sm text-gray-500">{selected}</p>
                </ModalBody>
                <ModalFooter>
                    <Button variant="light" onPress={onDeleteClose}>取消</Button>
                    <Button color="danger" onPress={handleDelete}>确认删除</Button>
                </ModalFooter>
            </Modal>
        </div>
    );
}
