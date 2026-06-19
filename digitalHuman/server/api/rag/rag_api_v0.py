# -*- coding: utf-8 -*-
"""
RAG 知识库管理 API
"""

from typing import List, Optional
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from digitalHuman.server.reponse import Response
from digitalHuman.protocol import BaseResponse

router = APIRouter(prefix="/rag/v0")


# ========================= 请求模型 ===========================

class RAGSearchRequest(BaseModel):
    query: str
    top_k: int = 5

class RAGDocumentRequest(BaseModel):
    filename: str
    content: str


# ========================= 响应模型 ===========================

class RAGSearchResult(BaseModel):
    content: str
    score: float
    source: str
    chunk_index: int

class RAGSearchResp(BaseResponse):
    data: List[RAGSearchResult] = []

class RAGStatsResp(BaseResponse):
    data: dict = {}

class RAGDocumentListResp(BaseResponse):
    data: List[dict] = []

class RAGDocumentAddResp(BaseResponse):
    data: int = 0

class RAGDocumentDeleteResp(BaseResponse):
    data: bool = False

class RAGDocumentContentResp(BaseResponse):
    data: dict = {}

class RAGDocumentUpdateRequest(BaseModel):
    content: str

class RAGDocumentUpdateResp(BaseResponse):
    data: int = 0


# ========================= 工具函数 ===========================

def _get_rag():
    from services.scenic_rag import get_rag_service
    return get_rag_service()


# ========================= 接口实现 ===========================

@router.get("/stats", response_model=RAGStatsResp, summary="获取知识库统计信息")
def api_rag_stats():
    """获取知识库统计信息"""
    response = Response()
    try:
        rag = _get_rag()
        response.data = rag.get_stats()
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGStatsResp), status_code=200)


@router.get("/documents", response_model=RAGDocumentListResp, summary="列出所有文档")
def api_rag_list_documents():
    """列出知识库中所有文档"""
    response = Response()
    try:
        rag = _get_rag()
        stats = rag.get_stats()
        documents = []
        for source, chunk_count in stats.get("sources", {}).items():
            documents.append({
                "filename": source,
                "chunks": chunk_count,
            })
        response.data = documents
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGDocumentListResp), status_code=200)


@router.post("/search", response_model=RAGSearchResp, summary="搜索知识库")
def api_rag_search(req: RAGSearchRequest):
    """搜索知识库"""
    response = Response()
    try:
        rag = _get_rag()
        results = rag.search(req.query, top_k=req.top_k)
        response.data = [
            {
                "content": r.content,
                "score": r.score,
                "source": r.source,
                "chunk_index": r.chunk_index,
            }
            for r in results
        ]
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGSearchResp), status_code=200)


@router.post("/documents", response_model=RAGDocumentAddResp, summary="添加文档")
def api_rag_add_document(req: RAGDocumentRequest):
    """添加文档到知识库"""
    response = Response()
    try:
        rag = _get_rag()
        count = rag.add_document(req.filename, req.content)
        response.data = count
        response.ok(f"Document '{req.filename}' added, total {count} chunks")
    except Exception as e:
        response.data = 0
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGDocumentAddResp), status_code=200)


@router.delete("/documents/{filename}", response_model=RAGDocumentDeleteResp, summary="删除文档")
def api_rag_delete_document(filename: str):
    """从知识库删除文档"""
    response = Response()
    try:
        rag = _get_rag()
        success = rag.remove_document(filename)
        response.data = success
        if success:
            response.ok(f"Document '{filename}' removed")
        else:
            response.error(f"Document '{filename}' not found")
    except Exception as e:
        response.data = False
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGDocumentDeleteResp), status_code=200)


@router.get("/documents/{filename}", response_model=RAGDocumentContentResp, summary="获取文档内容")
def api_rag_get_document(filename: str):
    """获取单个文档的原始内容"""
    response = Response()
    try:
        rag = _get_rag()
        content = rag.get_document_content(filename)
        if content is None:
            response.data = {}
            response.error(f"Document '{filename}' not found")
        else:
            stats = rag.get_stats()
            chunk_count = stats.get("sources", {}).get(filename, 0)
            response.data = {
                "filename": filename,
                "content": content,
                "chunks": chunk_count,
            }
            response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGDocumentContentResp), status_code=200)


@router.put("/documents/{filename}", response_model=RAGDocumentUpdateResp, summary="更新文档内容")
def api_rag_update_document(filename: str, req: RAGDocumentUpdateRequest):
    """更新知识库中的文档内容"""
    response = Response()
    try:
        rag = _get_rag()
        count = rag.update_document(filename, req.content)
        response.data = count
        response.ok(f"Document '{filename}' updated, total {count} chunks")
    except Exception as e:
        response.data = 0
        response.error(str(e))
    return JSONResponse(content=response.validate(RAGDocumentUpdateResp), status_code=200)
