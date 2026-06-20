# -*- coding: utf-8 -*-
"""
ScenicRAGService — 景区知识库 RAG 服务
核心引擎: BM25 关键词检索 (离线可用)
可选增强: BGE-small-zh-v1.5 向量检索 (需联网下载模型)
支持: 文档分块→BM25索引→混合检索→文档管理
"""

import os
import re
import hashlib
from typing import List, Dict, Optional
from dataclasses import dataclass, field

try:
    from rank_bm25 import BM25Okapi
except ImportError:
    raise ImportError(
        "rank_bm25 is required for RAG service. "
        "Install it with: pip install rank_bm25"
    )

from digitalHuman.utils import logger


# ==================== Data Models ====================

@dataclass
class Document:
    """知识库文档"""
    id: str
    content: str
    metadata: Dict = field(default_factory=dict)

@dataclass
class SearchResult:
    """检索结果"""
    content: str
    score: float
    source: str
    chunk_index: int


# ==================== RAG Service ====================

class ScenicRAGService:
    """景区知识库 RAG 服务

    检索策略 (按优先级):
    1. FAQ 精确匹配: 关键词命中 + BM25高分 → 直接返回答案
    2. BM25 关键词检索: 字符级bigram分词, 离线可用
    3. 向量检索 (可选): BGE-small-zh-v1.5, 需首次下载模型(~130MB)
    """

    EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    FAQ_WEIGHT_BOOST = 1.5  # FAQ 文档 BM25 加权系数

    def __init__(self, knowledge_dir: str = "knowledge_base", persist_dir: str = "outputs/rag_db"):
        self.knowledge_dir = knowledge_dir
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)

        self._bm25: Optional[BM25Okapi] = None
        self._documents: List[Document] = []
        self._doc_hashes: Dict[str, str] = {}
        self._embedder = None
        self._embeddings = None  # numpy array of embeddings
        self._embedding_available = False

    # ==================== 嵌入模型 (可选) ====================

    def _try_load_embedder(self) -> bool:
        """尝试加载嵌入模型，失败则标记不可用（线程硬超时 5 秒）"""
        if self._embedder is not None:
            return True
        if getattr(self, '_embedder_tried', False):
            return self._embedding_available
        self._embedder_tried = True

        import threading
        result = [None]  # [embedder_or_None]

        def _load():
            try:
                import os as _os
                _os.environ.setdefault('HF_HUB_DOWNLOAD_TIMEOUT', '3')
                _os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY', '1')
                import ssl
                ssl._create_default_https_context = ssl._create_unverified_context
                from sentence_transformers import SentenceTransformer
                result[0] = SentenceTransformer(
                    self.EMBEDDING_MODEL,
                    trust_remote_code=True,
                    cache_folder=_os.path.join(self.persist_dir, 'models'),
                )
            except Exception:
                result[0] = None

        t = threading.Thread(target=_load, daemon=True)
        t.start()
        t.join(timeout=5)  # 最多等 5 秒

        if t.is_alive():
            # 超时，放弃加载
            logger.info("[RAG] Model loading timed out, using BM25-only (works offline).")
            self._embedder = None
            self._embedding_available = False
        elif result[0] is not None:
            self._embedder = result[0]
            self._embedding_available = True
            logger.info("[RAG] Vector search enabled.")
        else:
            logger.info("[RAG] Model not available, using BM25-only (works offline).")
            self._embedder = None
            self._embedding_available = False
        return self._embedding_available

    # ==================== 文档处理 ====================

    def _chunk_text(self, text: str) -> List[str]:
        """文本分块"""
        chunks = []
        paragraphs = text.split('\n')
        current = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                if current:
                    chunks.append(current)
                    current = ""
                continue

            if len(current) + len(para) <= self.CHUNK_SIZE:
                current = (current + '\n' + para).strip()
            else:
                if current:
                    chunks.append(current)
                for i in range(0, len(para), self.CHUNK_SIZE - self.CHUNK_OVERLAP):
                    chunks.append(para[i:i + self.CHUNK_SIZE])
                current = ""

        if current:
            chunks.append(current)

        return chunks

    def _tokenize(self, text: str) -> List[str]:
        """中文分词: 字符级 + bigram"""
        chars = list(text)
        tokens = chars.copy()
        for i in range(len(chars) - 1):
            tokens.append(chars[i] + chars[i + 1])
        return [t for t in tokens if t.strip()]

    # ==================== 核心功能 ====================

    def load_documents(self, force_reload: bool = False) -> int:
        """加载知识库所有文档，建立BM25索引"""
        if not os.path.exists(self.knowledge_dir):
            logger.warning(f"[RAG] Knowledge dir not found: {self.knowledge_dir}")
            return 0

        txt_files = []
        for root, _, files in os.walk(self.knowledge_dir):
            for f in files:
                if f.endswith('.txt'):
                    txt_files.append(os.path.join(root, f))

        if not txt_files:
            logger.warning("[RAG] No txt files found in knowledge_base/")
            return 0

        all_docs = []

        for filepath in sorted(txt_files):
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            file_hash = hashlib.md5(content.encode()).hexdigest()
            if not force_reload and filepath in self._doc_hashes and self._doc_hashes[filepath] == file_hash:
                continue
            self._doc_hashes[filepath] = file_hash

            source_name = os.path.relpath(filepath, self.knowledge_dir)
            chunks = self._chunk_text(content)

            for i, chunk in enumerate(chunks):
                if len(chunk.strip()) < 10:
                    continue
                doc = Document(
                    id=f"{source_name}_{i}",
                    content=chunk,
                    metadata={"source": source_name, "chunk_index": i}
                )
                all_docs.append(doc)

        if not all_docs:
            return len(self._documents)

        # 建立 BM25 索引
        self._documents = all_docs
        self._rebuild_bm25()

        # 尝试加载向量模型 (可选)
        if self._try_load_embedder():
            try:
                texts = [doc.content for doc in self._documents]
                self._embeddings = self._embedder.encode(texts, normalize_embeddings=True, show_progress_bar=False)
                logger.info(f"[RAG] Vector embeddings computed for {len(texts)} chunks.")
            except Exception as e:
                logger.warning(f"[RAG] Embedding computation failed: {e}")

        logger.info(f"[RAG] Loaded {len(all_docs)} chunks from {len(txt_files)} files.")
        return len(all_docs)

    def _rebuild_bm25(self):
        """重建 BM25 索引"""
        tokenized = [self._tokenize(doc.content) for doc in self._documents]
        self._bm25 = BM25Okapi(tokenized)

    def search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """混合检索: BM25 + 可选向量检索"""
        if not self._documents:
            self.load_documents()
        if not self._documents:
            return []

        # 1. BM25 关键词检索
        tokenized_query = self._tokenize(query)
        bm25_scores = self._bm25.get_scores(tokenized_query)

        # FAQ 文档加权
        for i, doc in enumerate(self._documents):
            if "faq" in doc.metadata.get("source", "").lower():
                bm25_scores[i] *= self.FAQ_WEIGHT_BOOST

        # 归一化 BM25（处理负分情况：先平移到非负，再归一化）
        min_bm25 = min(bm25_scores)
        if min_bm25 < 0:
            bm25_scores = [s - min_bm25 for s in bm25_scores]
        max_bm25 = max(bm25_scores)
        if max_bm25 > 0:
            bm25_normalized = {self._documents[i].id: s / max_bm25 for i, s in enumerate(bm25_scores)}
        else:
            # 所有分数为 0（单文档或完全不匹配），给所有文档基础分
            bm25_normalized = {doc.id: 1.0 for doc in self._documents}

        # 2. 向量检索 (如果可用)
        vector_scores = {}
        if self._embedding_available and self._embeddings is not None:
            try:
                import numpy as np
                query_vec = self._embedder.encode([query], normalize_embeddings=True)[0]
                similarities = np.dot(self._embeddings, query_vec)
                for i, sim in enumerate(similarities):
                    vector_scores[self._documents[i].id] = float(sim)
            except Exception:
                pass

        # 3. 加权融合
        VECTOR_W = 0.5 if vector_scores else 0.0
        BM25_W = 1.0 - VECTOR_W

        results = []
        for doc in self._documents:
            b_score = bm25_normalized.get(doc.id, 0.0)
            v_score = vector_scores.get(doc.id, 0.0)
            combined = BM25_W * b_score + VECTOR_W * v_score

            if combined > 0:
                results.append(SearchResult(
                    content=doc.content,
                    score=round(combined, 4),
                    source=doc.metadata.get("source", "unknown"),
                    chunk_index=doc.metadata.get("chunk_index", 0),
                ))

        # 排序去重
        results.sort(key=lambda x: x.score, reverse=True)
        seen = set()
        unique = []
        for r in results:
            key = r.content[:80]
            if key not in seen:
                seen.add(key)
                unique.append(r)

        return unique[:top_k]

    def search_by_faq(self, query: str, threshold: float = 0.6) -> Optional[str]:
        """FAQ 精确匹配"""
        results = self.search(query, top_k=3)
        if not results:
            return None
        if results[0].score >= threshold and "faq" in results[0].source.lower():
            content = results[0].content
            a_match = re.search(r'A[：:]\s*(.+?)(?:\n|$)', content)
            if a_match:
                return a_match.group(1)
            # 如果分数很高，直接返回内容
            if results[0].score >= 0.85:
                return content
        return None

    def add_document(self, filepath: str, content: str) -> int:
        """添加文档"""
        os.makedirs(self.knowledge_dir, exist_ok=True)
        full_path = os.path.join(self.knowledge_dir, filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return self.load_documents(force_reload=True)

    def remove_document(self, filename: str) -> bool:
        """删除文档"""
        filepath = os.path.join(self.knowledge_dir, filename)
        if not os.path.exists(filepath):
            return False
        os.remove(filepath)
        self._documents = [d for d in self._documents if d.metadata.get("source") != filename]
        self._doc_hashes.pop(filepath, None)
        if self._documents:
            self._rebuild_bm25()
        else:
            self._bm25 = None
        logger.info(f"[RAG] Removed: {filename}")
        return True

    def get_stats(self) -> Dict:
        """统计信息"""
        if not self._documents:
            self.load_documents()
        sources = {}
        for doc in self._documents:
            src = doc.metadata.get("source", "unknown")
            sources[src] = sources.get(src, 0) + 1
        return {
            "total_documents": len(set(d.metadata.get("source") for d in self._documents)),
            "total_chunks": len(self._documents),
            "total_characters": sum(len(d.content) for d in self._documents),
            "embedding_model": self.EMBEDDING_MODEL,
            "vector_search_available": self._embedding_available,
            "sources": sources,
        }

    def get_document_content(self, filename: str) -> Optional[str]:
        """读取文档原始内容"""
        filepath = os.path.join(self.knowledge_dir, filename)
        if not os.path.exists(filepath):
            return None
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"[RAG] Failed to read document '{filename}': {e}")
            return None

    def update_document(self, filename: str, content: str) -> int:
        """更新文档内容（原子操作：删除旧文件 + 添加新内容）"""
        self.remove_document(filename)
        return self.add_document(filename, content)

    def reset(self):
        """重置"""
        self._documents = []
        self._bm25 = None
        self._embeddings = None
        self._doc_hashes = {}
        logger.info("[RAG] Knowledge base reset.")


# ==================== 全局单例 ====================

_rag_service: Optional[ScenicRAGService] = None

def get_rag_service(knowledge_dir: str = "knowledge_base") -> ScenicRAGService:
    global _rag_service
    if _rag_service is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _rag_service = ScenicRAGService(
            knowledge_dir=os.path.join(base_dir, knowledge_dir),
            persist_dir=os.path.join(base_dir, "outputs", "rag_db"),
        )
    return _rag_service
