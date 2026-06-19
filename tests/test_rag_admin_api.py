# -*- coding: utf-8 -*-
"""
RAG Admin API 端点测试（GET 文档内容、PUT 更新文档）
"""

import pytest


class TestRAGDocumentContent:
    """测试 GET /rag/v0/documents/{filename}"""

    @pytest.mark.asyncio
    async def test_get_document_content(self, test_client, sample_knowledge):
        """测试获取文档内容"""
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/rag/v0/documents/景点介绍.txt")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["filename"] == "景点介绍.txt"
        assert "content" in data["data"]
        assert "chunks" in data["data"]
        assert len(data["data"]["content"]) > 0

    @pytest.mark.asyncio
    async def test_get_nonexistent_document(self, test_client, sample_knowledge):
        """测试获取不存在的文档"""
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/rag/v0/documents/nonexistent.txt")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == -1  # 错误


class TestRAGDocumentUpdate:
    """测试 PUT /rag/v0/documents/{filename}"""

    @pytest.mark.asyncio
    async def test_update_document(self, test_client, sample_knowledge):
        """测试更新文档内容"""
        from httpx import AsyncClient, ASGITransport
        new_content = "这是更新后的内容，包含足够长的文本来通过RAG索引的最小长度要求。灵山大佛是世界最高露天青铜佛像。"
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.put(
                "/adh/rag/v0/documents/景点介绍.txt",
                json={"content": new_content},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert isinstance(data["data"], int)
        assert data["data"] > 0  # 返回分块数

    @pytest.mark.asyncio
    async def test_update_preserves_filename(self, test_client, sample_knowledge):
        """测试更新后文件名不变"""
        from httpx import AsyncClient, ASGITransport
        new_content = "更新后的内容需要足够长，灵山梵宫内部汇集了多种传统工艺。"
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            await client.put("/adh/rag/v0/documents/景点介绍.txt", json={"content": new_content})
            # 验证更新后仍能获取
            resp = await client.get("/adh/rag/v0/documents/景点介绍.txt")
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["filename"] == "景点介绍.txt"
